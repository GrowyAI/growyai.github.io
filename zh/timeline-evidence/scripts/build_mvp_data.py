#!/usr/bin/env python3
"""把 Preschool stage1 数据打包成浏览器可直接读取的 mvp/data.js。

只做数据搬运，不筛选、不翻译、不改写。file:// 友好（不用 fetch）。
用法：python scripts/build_mvp_data.py
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "raw/en/preschool"
OUT = ROOT / "mvp/data.js"


def title_from_slug(slug):
    return re.sub(r"[-_]+", " ", slug).strip().title()


def main():
    items = []
    dup_count = 0
    merged_count = 0
    topic_merged_count = 0
    dropped_count = 0
    for p in sorted(SRC.glob("**/*.raw.json")):
        d = json.loads(p.read_text(encoding="utf-8"))
        for it in d["items"]:
            if it.get("dup_of"):
                dup_count += 1
                continue
            if it.get("merged_into"):
                merged_count += 1
                continue
            if it.get("topic_merged_into"):
                topic_merged_count += 1
                continue
            if it.get("drop_reason"):
                dropped_count += 1
                continue
            items.append({
                "id": f"{d['module']}/{d['slug']}/{it['n']}",
                "stage": "Preschool",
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
                "zh": it["zh"].replace("\n\n", "\n"),
                "zh_round1": it.get("zh_round1", it["zh"]),
                "en": it["en"],
                "en_source": it.get("en_source", ""),
                "en_patch": it.get("en_patch", ""),
                "en_parts": it.get("en_parts", []),
            })

    payload = {
        "meta": {
            "stage": "Preschool",
            "article_count": len({i["slug"] for i in items}),
            "item_count": len(items),
            "dup_count": dup_count,
            "merged_count": merged_count,
            "topic_merged_count": topic_merged_count,
            "dropped_count": dropped_count,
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
    print(f"OK {len(items)} items ({dup_count} dup / {merged_count} merged / {topic_merged_count} topic-merged / {dropped_count} dropped skipped) / {payload['meta']['article_count']} articles -> {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
