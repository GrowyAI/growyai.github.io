#!/usr/bin/env python3
"""把 Preschool / School stage1 数据打包成浏览器可直接读取的 mvp/data.js。

只做数据搬运，不筛选、不翻译、不改写。file:// 友好（不用 fetch）。
用法：python scripts/build_mvp_data.py
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC_ROOT = ROOT / "raw/en"
STAGES = (("Preschool", "preschool"), ("School", "school"))
OUT = ROOT / "mvp/data.js"


def title_from_slug(slug):
    return re.sub(r"[-_]+", " ", slug).strip().title()


def main():
    items = []
    stage_meta = {}
    totals = dict(dup_count=0, merged_count=0, topic_merged_count=0, refine_merged_count=0, dropped_count=0)

    for stage, folder in STAGES:
        src = SRC_ROOT / folder
        got = []
        counts = dict(dup_count=0, merged_count=0, topic_merged_count=0, refine_merged_count=0, dropped_count=0)
        for p in sorted(src.glob("**/*.raw.json")):
            d = json.loads(p.read_text(encoding="utf-8"))
            for it in d["items"]:
                if it.get("dup_of"):
                    counts["dup_count"] += 1
                    continue
                if it.get("merged_into"):
                    counts["merged_count"] += 1
                    continue
                if it.get("topic_merged_into"):
                    counts["topic_merged_count"] += 1
                    continue
                if it.get("round4_merged_into"):
                    counts["refine_merged_count"] = counts.get("refine_merged_count", 0) + 1
                    continue
                if it.get("drop_reason"):
                    counts["dropped_count"] += 1
                    continue
                got.append({
                    "id": f"{stage}/{d['module']}/{d['slug']}/{it['n']}",
                    "stage": stage,
                    "module": d["module"],
                    "slug": d["slug"],
                    "article": title_from_slug(d["slug"]),
                    "url": d["url"],
                    "n": it["n"],
                    "domain": it["domain"],
                    "kind": it["kind"],
                    "value": it["value"],
                    "age_label": it.get("age_label", ""),
                    "age_years": it.get("age_years", []),
                    "age_source": it.get("age_source", ""),
                    "zh": it["zh"].replace("\n\n", "\n"),
                    "zh_round1": it.get("zh_round1", it["zh"]),
                    "en": it["en"],
                    "en_source": it.get("en_source", ""),
                    "en_patch": it.get("en_patch", ""),
                    "en_parts": it.get("en_parts", []),
                })
        items.extend(got)
        for k, v in counts.items():
            totals[k] += v
        stage_meta[stage] = {
            "stage": stage,
            "article_count": len({i["slug"] for i in got}),
            "item_count": len(got),
            "dup_count": counts["dup_count"],
            "merged_count": counts["merged_count"],
            "topic_merged_count": counts["topic_merged_count"],
            "refine_merged_count": counts["refine_merged_count"],
            "dropped_count": counts["dropped_count"],
            "core_count": sum(1 for i in got if i["value"] == "核心"),
            "aux_count": sum(1 for i in got if i["value"] == "辅助"),
        }

    payload = {
        "meta": {
            "stages": [stage for stage, _ in STAGES],
            "stage_meta": stage_meta,
            "article_count": sum(m["article_count"] for m in stage_meta.values()),
            "item_count": len(items),
            **totals,
            "core_count": sum(1 for i in items if i["value"] == "核心"),
            "aux_count": sum(1 for i in items if i["value"] == "辅助"),
            "note": "来源：AAP HealthyChildren。事实转述 + 原文链接；英文节选为正文精确子串。",
        },
        "items": items,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(
        "window.MVP_DATA = " + json.dumps(payload, ensure_ascii=False, separators=(",", ":")) + ";\n",
        encoding="utf-8",
    )
    for stage in payload["meta"]["stages"]:
        m = stage_meta[stage]
        print(f"{stage}: {m['item_count']} items / {m['article_count']} articles")
    print(f"OK {len(items)} items -> {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
