#!/usr/bin/env python3
"""Fetch all Baby submodule articles listed in .cache/sub_urls.json."""
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
urls = json.loads((ROOT / ".cache" / "sub_urls.json").read_text(encoding="utf-8"))


def slugify(name):
    s = name[:-5] if name.lower().endswith(".aspx") else name
    s = re.sub(r"[^A-Za-z0-9]+", "-", s).strip("-").lower()
    return s


fail = []
total = 0
for module, arts in urls.items():
    for url in arts:
        name = url.rsplit("/", 1)[-1]
        slug = slugify(name)
        total += 1
        r = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "fetch_article.py"),
             url, "baby", module, slug],
            capture_output=True, text=True,
        )
        if r.returncode != 0 or "OK" not in (r.stdout + r.stderr):
            fail.append((module, slug, (r.stdout + r.stderr)[-200:]))
print(f"attempted {total}, failed {len(fail)}")
for m, s, e in fail:
    print("FAIL", m, s, "|", e.replace("\n", " ")[:160])
