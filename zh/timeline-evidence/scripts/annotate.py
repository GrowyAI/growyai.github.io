#!/usr/bin/env python3
"""Merge hand-annotated items into a fetched raw skeleton.

Usage:
    python scripts/annotate.py <slug> <annotation.json>

Annotation JSON shape:
{
  "source_note": "...",            # optional, overrides
  "verification": "full_text",     # optional, overrides
  "verified_by": "...",            # optional
  "items": [ {"age_months":[0,1], "domain":"运动", "en":"...", "zh":"...", "kind":"里程碑"}, ... ]
}

The script keeps body_en / title / url from the skeleton and writes the
annotated file back to the same path. Raw files stay LOCAL RESEARCH ONLY.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main():
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(2)
    slug, ann_path = sys.argv[1], sys.argv[2]

    # locate skeleton
    matches = list((ROOT / "raw" / "aap").rglob(slug + ".raw.json"))
    if len(matches) != 1:
        print(f"ERROR: found {len(matches)} skeletons for {slug}")
        sys.exit(1)
    path = matches[0]
    raw = json.loads(path.read_text(encoding="utf-8"))
    ann = json.loads(Path(ann_path).read_text(encoding="utf-8"))

    for key in ("source_note", "verification", "verified_by", "_note"):
        if key in ann:
            raw[key] = ann[key]

    from sentences import sentences

    numbered = sentences(raw["body_en"])
    for it in ann["items"]:
        if "n" in it:
            n = it.pop("n")
            if not (1 <= n <= len(numbered)):
                print(f"ERROR sentence number {n} out of 1..{len(numbered)}")
                sys.exit(1)
            it["en"] = numbered[n - 1]
        if not all(k in it for k in ("age_months", "domain", "en", "zh", "kind")):
            print("ERROR item missing field:", it)
            sys.exit(1)
        if not (isinstance(it["age_months"], list) and len(it["age_months"]) == 2):
            print("ERROR bad age_months:", it)
            sys.exit(1)

    raw["items"] = ann["items"]
    path.write_text(json.dumps(raw, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"OK {path.relative_to(ROOT)}  items={len(raw['items'])}")


if __name__ == "__main__":
    main()
