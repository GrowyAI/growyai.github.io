#!/usr/bin/env python3
"""School post-processing：人工判定后合并「单独读不懂」的相邻条目。

规则（与 Preschool 同口径）：
- 只处理人工列出的 MERGES / DROPS；脚本不做语义判断、不切句、不翻译。
- target 为组内最早条目，sources 合并进 target；原文条目不删除，只加 merged_into / merged_from。
- target.en 取覆盖全组的正文连续子串；target.zh 按正文顺序拼接原 zh（用 \\n），必要时用 zh_override 改写。
- 第一轮译文 zh_round1 不动；原 zh 备份到 zh_pre_merge。DROP 条目只加 drop_reason。
用法：python scripts/merge_school_items.py [--dry-run]
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "raw/en/school"

# (slug, target_n) -> [source_n, ...]  人工判定：单独读不懂、需并入相邻条目
MERGES = {
    ("how-to-understand-your-childs-temperament", 16): [17],        # "这样你就能"接前句
    ("making-healthy-food-choices", 6): [7],                        # "所以只宜适量食用"接红肉句
    ("making-healthy-food-choices", 14): [15],                      # "所以吃低盐"接盐句
    ("masturbation", 11): [12],                                     # "那会造成"接前句
    ("physical-development-girls-what-to-expect", 12): [13],        # "这是体内雌激素"接分泌物句
    ("why-school-recess-matters-for-kids-of-all-ages-aap-policy-explained", 3): [1, 2],  # "这些政策和做法"指代前两句
    ("why-school-recess-matters-for-kids-of-all-ages-aap-policy-explained", 4): [5],     # "它让大脑"接前句
    ("children-and-books-in-a-digital-world", 14): [13],            # "这个问题没有明确答案"孤立，并入互动研究句
    ("back-to-school-tips", 24): [25],                              # "他们"接营养早餐句
    ("how-to-reinforce-your-childs-learning", 4): [5],              # "这让孩子有机会"接前句
}
DROPS = {}  # 本段暂无需纯删除的引导句


def loc(it):
    return (it.get("en_source") or it["en"]).replace("\u00ad", "").replace("\u200b", "")


def load():
    docs, index = {}, {}
    for p in sorted(SRC.glob("**/*.raw.json")):
        d = json.loads(p.read_text(encoding="utf-8"))
        docs[d["slug"]] = (p, d)
        for it in d["items"]:
            index[(d["slug"], it["n"])] = it
    return docs, index


def main():
    dry = "--dry-run" in sys.argv
    docs, index = load()
    issues = []
    for (slug, tn), src_ns in MERGES.items():
        if slug not in docs:
            issues.append(f"missing article {slug}")
            continue
        body = docs[slug][1]["body_en"].replace("\u00ad", "").replace("\u200b", "")
        if (slug, tn) not in index:
            issues.append(f"missing target {slug}/{tn}")
            continue
        target = index[(slug, tn)]
        members = [target]
        for n in src_ns:
            if (slug, n) not in index:
                issues.append(f"missing source {slug}/{n}")
                continue
            members.append(index[(slug, n)])
        starts = [body.find(loc(it)) for it in members]
        if any(s < 0 for s in starts):
            issues.append(f"locator not in body {slug}/{tn}: {starts}")
            continue
        first = min(starts)
        last = max(body.find(loc(it)) + len(loc(it)) for it in members)
        span = body[first:last]
        for it in members:
            if loc(it) not in span:
                issues.append(f"span misses {slug}/{it['n']}")
        if dry:
            print(f"MERGE {slug}/{tn} <- {src_ns} span={len(span)}")
    for (slug, n) in DROPS:
        if (slug, n) not in index:
            issues.append(f"missing drop {slug}/{n}")
    print("issues:", len(issues))
    for x in issues:
        print("  ", x)
    if dry or issues:
        return

    changed = set()
    for (slug, tn), src_ns in MERGES.items():
        body = docs[slug][1]["body_en"].replace("\u00ad", "").replace("\u200b", "")
        target = index[(slug, tn)]
        if target.get("merged_from"):
            continue  # 幂等
        members = [target] + [index[(slug, n)] for n in src_ns]
        members.sort(key=lambda it: body.find(loc(it)))
        starts = [body.find(loc(it)) for it in members]
        last = max(body.find(loc(it)) + len(loc(it)) for it in members)
        span = body[min(starts):last]
        target["en"] = span
        target["en_source"] = ""
        target["en_patch"] = "post-processing 合并相邻语义单元，en 为正文连续子串"
        target["zh_pre_merge"] = [it["zh"] for it in members]
        target["zh"] = "\n".join(it["zh"] for it in members)
        target["merged_from"] = [f"{slug}/{it['n']}" for it in members[1:]]
        if any(it.get("value") == "核心" for it in members):
            target["value"] = "核心"
        for it in members[1:]:
            it["merged_into"] = f"{slug}/{tn}"
        changed.add(slug)
    for (slug, n), reason in DROPS.items():
        it = index[(slug, n)]
        if not it.get("drop_reason"):
            it["drop_reason"] = reason
            changed.add(slug)
    for slug in sorted(changed):
        p, d = docs[slug]
        p.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print("written", p.relative_to(ROOT))
    n_items = sum(1 + len(v) for v in MERGES.values())
    print(f"OK {len(MERGES)} groups / {n_items} items")


if __name__ == "__main__":
    main()
