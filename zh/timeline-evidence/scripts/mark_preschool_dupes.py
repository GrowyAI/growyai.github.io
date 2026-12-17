#!/usr/bin/env python3
"""人工判定重复条目：在 raw 上标记 dup_of / dup_reason，不删除原文。

脚本只做落盘与校验，不做筛选/切句/翻译判断。重复清单由人工通读后给出。
用法：python scripts/mark_preschool_dupes.py
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "raw/en/preschool"

# (重复篇 slug, n) -> (保留篇 slug, n, 人工判定理由)
DUPES = {
    ("developmental-milestones-4-to-5-year-olds", 9): (
        "developmental-milestones-3-to-4-year-olds", 11,
        "完全同文：里程碑说明句",
    ),
    ("developmental-milestones-4-to-5-year-olds", 10): (
        "developmental-milestones-3-to-4-year-olds", 12,
        "同义：发展道路不同，不必慌张",
    ),
    ("developmental-milestones-4-to-5-year-olds", 8): (
        "developmental-milestones-3-to-4-year-olds", 10,
        "同义：每个孩子发展节奏不同，难以预测时间",
    ),
    ("safety-for-your-child-5-years", 8): (
        "safety-for-your-child-5-years", 10,
        "同义：骑车必须戴头盔；保留更直接的 n=10",
    ),
    ("growing-independence-tips-for-parents-of-young-children", 15): (
        "growing-independence-tips-for-parents-of-young-children", 3,
        "同义：规律让孩子知道接下来会发生什么；保留含「有规律、有责任」的 n=3",
    ),
    ("feeding-and-nutrition-your-4-to-5-year-old", 36): (
        "feeding-and-nutrition-your-4-to-5-year-old", 17,
        "同义：吃饭时关电视；保留含全家同桌的 n=17",
    ),
    ("feeding-and-nutrition-your-4-to-5-year-old", 8): (
        "feeding-and-nutrition-your-4-to-5-year-old", 34,
        "同义：孩子自己决定盛多少；保留含小号餐具建议的 n=34",
    ),
    ("keeping-preschoolers-active", 9): (
        "keeping-preschoolers-active", 10,
        "仅标题式短句「目标：每天活动 3 小时」，n=10 已完整表达",
    ),
    ("is-your-child-ready-to-read", 12): (
        "is-your-child-ready-to-read", 14,
        "同义：学习热情比早早认字更重要；保留更贴合本主题的 n=14",
    ),
    ("emotional-development-in-preschoolers", 49): (
        "talking-to-your-young-child-about-sex", 39,
        "同义：玩弄生殖器是正常好奇，不该责骂；保留覆盖更完整的 n=39",
    ),
    ("emotional-development-in-preschoolers", 44): (
        "talking-to-your-young-child-about-sex", 39,
        "同义：对两性/身体好奇、问宝宝从哪来；n=39 已覆盖",
    ),
    ("sexual-behaviors-young-children", 27): (
        "talking-to-your-young-child-about-sex", 29,
        "同义：教身体部位正确名称；保留附理由的 n=29",
    ),
    ("sexual-behaviors-young-children", 29): (
        "talking-to-your-young-child-about-sex", 29,
        "同义：私密部位/泳衣遮住/未经允许不可看碰；n=29 覆盖更全",
    ),
    ("talking-to-your-young-child-about-sex", 20): (
        "talking-to-your-young-child-about-sex", 29,
        "同义短句：身体部位用正确名称；n=29 更完整",
    ),
    ("talking-to-your-young-child-about-sex", 43): (
        "emotional-development-in-preschoolers", 54,
        "同义：给探索划清界限；保留含具体例子的 n=54",
    ),
    ("nightmares-and-night-terrors", 8): (
        "nightmares-and-night-terrors", 9,
        "概括句：做噩梦后要安慰；n=9 已给出具体做法",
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
