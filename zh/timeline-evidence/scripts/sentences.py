#!/usr/bin/env python3
"""Number the sentences in a fetched article for compact annotation.

Usage:
    python scripts/sentences.py <stage> <slug>

Prints one numbered sentence per line. Annotation items may use {"n": 12}
instead of {"en": "..."} and annotate.py will resolve the exact source text.

Footer boilerplate is stripped at the "Article Body / Last Updated" marker.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ABBREV = r"(?:Dr|Mr|Mrs|Ms|Prof|St|Jr|Sr|e\.g|i\.e|etc|vs|No|Inc|Capt|Lt|Col|Gen|U\.S|U\.K|a\.m|p\.m| Fig|Ch)"


def sentences(body):
    # cut footer BEFORE collapsing whitespace (markers sit on their own lines)
    m = re.search(r"\n\s*(?:Article Body|Last Updated|Source)\s*\n", body)
    if m:
        body = body[: m.start()]
    body = re.sub(r"\s+", " ", body).strip()
    # protect abbreviations and decimals while splitting
    P1, P2, P3 = chr(1), chr(2), chr(3)
    protected = re.sub(r"\b(" + ABBREV + r")\.", lambda m: m.group(1) + P1, body)
    protected = re.sub(r"(\d)\.(\d)", lambda m: m.group(1) + P2 + m.group(2), protected)
    protected = re.sub(r"\.(?=\s+[A-Z\"'])", P3, protected)
    protected = re.sub(r"(?<=[!?])(?=\s+[A-Z\"'])", P3, protected)
    out = []
    for chunk in protected.split(P3):
        s = chunk.replace(P1, ".").replace(P2, ".").strip()
        if s:
            out.append(s)
    return out


def main():
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(2)
    stage, slug = sys.argv[1:3]
    matches = list((ROOT / "raw" / "aap" / stage).rglob(slug + ".raw.json"))
    if len(matches) != 1:
        print(f"found {len(matches)} files")
        sys.exit(1)
    d = json.loads(matches[0].read_text(encoding="utf-8"))
    print(f"# {d['title_en']}  |  {d['url']}")
    for i, s in enumerate(sentences(d["body_en"]), 1):
        print(f"{i:3d} | {s}")


if __name__ == "__main__":
    main()
