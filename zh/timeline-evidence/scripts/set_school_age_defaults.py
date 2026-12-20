#!/usr/bin/env python3
"""按文章主题人工给定 School 默认年龄区间（脚本只落盘，不做语义判断）。

- 区间由人工逐篇读文章主题后写在 RANGES 里；脚本只把它展开为整岁列表。
- 覆盖全部条目（含已标记重复/合并的条目），保证原始素材口径一致。
- age_label 保留原文表述，age_years 用于页面整岁筛选。
用法：python scripts/set_school_age_defaults.py [--dry-run]
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "raw/en/school"

# slug -> (起始岁, 结束岁，含端点)
# 依据：文章主题 + 标题/正文中的年龄表述；K≈5-6，G1≈6-7，School/Teen 分界≈12。
RANGES = {
    # development
    "helping-your-child-develop-a-healthy-sense-of-self-esteem": (6, 12),
    "how-to-understand-your-childs-temperament": (6, 12),
    "safety-for-your-child-10-years": (10, 10),
    "safety-for-your-child-6-years": (6, 6),
    "safety-for-your-child-8-years": (8, 8),
    "shyness-in-children": (6, 12),
    "signs-of-low-self-esteem": (6, 18),
    # fitness
    "hand-eye-coordination-in-school-age-children": (6, 9),
    "promoting-physical-activity-as-a-way-of-life": (6, 12),
    "sports-goals-and-applications-gradeschoolers": (6, 12),
    "sports-performance-and-ability-in-school-age-children": (6, 9),
    # nutrition
    "making-healthy-food-choices": (6, 12),
    "monitoring-what-your-child-eats": (6, 12),
    # puberty
    "common-sexual-concerns": (10, 18),
    "concerns-boys-have-about-puberty": (9, 18),
    "concerns-girls-have-about-puberty": (8, 18),
    "masturbation": (6, 18),
    "physical-development-boys-what-to-expect": (9, 18),
    "physical-development-girls-what-to-expect": (8, 18),
    "physical-development-of-school-age-children": (6, 12),
    "physical-development-whats-normal-whats-not": (8, 18),
    "talking-to-your-child-about-sex": (12, 18),
    # school
    "10-tips-to-help-your-child-fall-in-love-with-reading": (6, 12),
    "7-myths-facts-bilingual-children-learning-language": (5, 12),
    "back-to-school-back-to-the-doctor": (6, 12),
    "back-to-school-tips": (6, 12),
    "checklist-for-the-first-day-of-school": (5, 12),
    "children-and-books-in-a-digital-world": (6, 12),
    "choosing-a-school": (5, 12),
    "dealing-with-problems-at-school": (6, 12),
    "help-your-child-enjoy-reading-aloud-tips-for-parents": (5, 12),
    "how-to-reinforce-your-childs-learning": (6, 12),
    "prevent-the-summer-slide-fun-ways-to-keep-kids-reading-and-learning-over-school-break": (6, 12),
    "problems-with-peers": (6, 12),
    "repeating-a-grade": (5, 12),
    "school-bus-basics": (6, 12),
    "school-discipline": (6, 12),
    "ten-tips-for-your-childs-success-in-school": (6, 12),
    "the-parent-teacher-conference": (6, 12),
    "when-to-keep-your-child-home-from-school": (6, 12),
    "why-school-recess-matters-for-kids-of-all-ages-aap-policy-explained": (5, 18),
}


def main():
    dry = "--dry-run" in sys.argv
    paths = sorted(SRC.glob("**/*.raw.json"))
    by_slug = {}
    for p in paths:
        d = json.loads(p.read_text(encoding="utf-8"))
        by_slug[d["slug"]] = (p, d)

    issues = []
    for slug in RANGES:
        if slug not in by_slug:
            issues.append(f"missing article {slug}")
    for slug in by_slug:
        if slug not in RANGES:
            issues.append(f"no range for {slug}")
    print("issues:", len(issues))
    for x in issues[:40]:
        print("  ", x)
    if dry or issues:
        return

    changed = 0
    for slug, (lo, hi) in RANGES.items():
        p, d = by_slug[slug]
        ages = list(range(lo, hi + 1))
        dirty = False
        for it in d["items"]:
            if it.get("age_years") != ages or it.get("age_source") != "article-default":
                it["age_years"] = ages
                it["age_source"] = "article-default"
                dirty = True
        if dirty:
            p.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            changed += 1
    print(f"OK {changed}/{len(paths)} files updated")


if __name__ == "__main__":
    main()
