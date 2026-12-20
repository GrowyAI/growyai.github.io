#!/usr/bin/env python3
"""人工判定重复条目：在 raw 上标记 dup_of / dup_reason，不删除原文。

脚本只做落盘与校验，不做筛选/切句/翻译判断。重复清单由人工通读后给出。
用法：python scripts/mark_school_dupes.py
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "raw/en/school"

# (重复篇 slug, n) -> (保留篇 slug, n, 人工判定理由)
DUPES = {
    # 完全同文：入学前接种疫苗要求（保留 back-to-school 篇，checklist 为清单摘要）
    ("checklist-for-the-first-day-of-school", 2): (
        "back-to-school-back-to-the-doctor", 6,
        "完全同文：50 州要求入学前接种疫苗",
    ),
    # 同义：群体免疫、人人接种疾病难传播
    ("checklist-for-the-first-day-of-school", 3): (
        "back-to-school-tips", 6,
        "同义：人人都接种疫苗疾病难传播；保留 back-to-school-tips/6",
    ),
    # 同义：乳房两侧大小不一正常（两篇措辞几乎相同）
    ("concerns-girls-have-about-puberty", 2): (
        "physical-development-girls-what-to-expect", 2,
        "同义：一侧乳房稍大正常、很少对称；保留发育篇 n=2",
    ),
    # 同义：家里不放枪、枪弹分开上锁、问朋友家（6 岁篇是 8 岁篇的子集）
    ("safety-for-your-child-6-years", 5): (
        "safety-for-your-child-8-years", 6,
        "同义：家里不放枪、枪弹分开上锁、问照看处；8 岁篇 n=6 更完整（含误伤风险）",
    ),
}

def main():
    paths = sorted(SRC.glob("**/*.raw.json"))
    docs = {p: json.loads(p.read_text(encoding="utf-8")) for p in paths}
    index = {}
    for p, d in docs.items():
        for it in d["items"]:
            key = (d["slug"], it["n"])
            if key in index:
                raise SystemExit(f"duplicate key {key}")
            index[key] = (p, it)

    for (slug, n), (kslug, kn, reason) in DUPES.items():
        if (slug, n) not in index:
            raise SystemExit(f"missing dup item {slug}/{n}")
        if (kslug, kn) not in index:
            raise SystemExit(f"missing keep item {kslug}/{kn}")
        if (slug, n) == (kslug, kn):
            raise SystemExit(f"self duplicate {slug}/{n}")
        _, it = index[(slug, n)]
        mark = f"{kslug}/{kn}"
        if it.get("dup_of") and it["dup_of"] != mark:
            raise SystemExit(f"conflicting dup_of for {slug}/{n}: {it['dup_of']}")
        it["dup_of"] = mark
        it["dup_reason"] = reason

    changed = set()
    for (slug, n) in DUPES:
        changed.add(index[(slug, n)][0])
    for p in sorted(changed):
        d = docs[p]
        p.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"marked {p.relative_to(ROOT)} ({sum(1 for it in d['items'] if it.get('dup_of'))})")
    print(f"OK {len(DUPES)} dup entries marked / {len(changed)} files changed")


if __name__ == "__main__":
    main()
