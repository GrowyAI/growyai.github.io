#!/usr/bin/env python3
"""Summarize collected raw AAP items: counts by domain, kind, and age band."""
import collections
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BANDS = [
    ("0–1月", 0, 1),
    ("1–3月", 1, 3),
    ("3–6月", 3, 6),
    ("6–12月", 6, 12),
    ("12–18月", 12, 18),
    ("18–24月", 18, 24),
]


def lo_hi(i):
    a, b = i["age_months"]
    return a, b



def main():
    files = sorted((ROOT / "raw" / "aap").rglob("*.raw.json"))
    items = []
    for f in files:
        d = json.loads(f.read_text(encoding="utf-8"))
        for it in d["items"]:
            it = dict(it)
            it["_article"] = f.stem
            items.append(it)

    print(f"articles: {len(files)}   items: {len(items)}")
    print("\n== by domain ==")
    for k, v in collections.Counter(i["domain"] for i in items).most_common():
        print(f"  {k:10s} {v:4d}  {v/len(items)*100:5.1f}%")
    print("\n== by kind ==")
    for k, v in collections.Counter(i["kind"] for i in items).most_common():
        print(f"  {k:10s} {v:4d}  {v/len(items)*100:5.1f}%")
    print("\n== by age band (item overlaps bands) ==")
    for label, lo, hi in BANDS:
        n = sum(1 for i in items if lo_hi(i)[0] < hi and lo_hi(i)[1] > lo)
        print(f"  {label:10s} {n:4d}")
    print("\n== by stage / module ==")
    for k, v in collections.Counter(
        (i["_article"].split("-")[0], i["_article"]) for i in items
    ).most_common():
        print(f"  {k[1]:24s} {v:4d}")

    uniq = {i["en"].strip().lower() for i in items}
    print(f"\nunique en sentences: {len(uniq)} (duplicates across articles: {len(items)-len(uniq)})")


if __name__ == "__main__":
    main()
