#!/usr/bin/env python3
"""Fetch the 56 English Toddler article pages listed in .cache/toddler_urls_en.json.

Compliance guards (user-approved "plan B"):
  - Only the exact article pages from the sitemap; no /Search/, /Lists/, /_layouts/
    or any other User-Agent:* disallowed path is touched.
  - Plain browser UA, no bot identity claimed (matches User-Agent: * group).
  - 1.5s delay between requests - low frequency, small scale, non-commercial.
  - Output is LOCAL RESEARCH ONLY: English originals for verification, never
    published, never imported into live cards. Cards use fact restatement + link.

Usage:
    python scripts/fetch_batch_toddler.py
"""
import json
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / ".cache"
sys.path.insert(0, str(ROOT / "scripts"))
from fetch_article import parse  # reuse parse/clean_body, do NOT reuse its fetch()

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/124.0 Safari/537.36"
DELAY = 1.5
# Map the sitemap folder name to a readable module name (root "Pages" -> development)
MODULE_MAP = {"Pages": "development", "fitness": "fitness",
              "nutrition": "nutrition", "toilet-training": "toilet-training"}

urls = json.loads((CACHE / "toddler_urls_en.json").read_text(encoding="utf-8"))


def slugify(name):
    s = name[:-5] if name.lower().endswith(".aspx") else name
    return re.sub(r"[^A-Za-z0-9]+", "-", s).strip("-").lower()


def fetch(url, slug):
    path = CACHE / ("toddler_" + slug + ".html")
    if not path.exists():
        subprocess.run(
            ["curl", "-sL", "--max-time", "40", "-A", UA, url, "-o", str(path)],
            check=True,
        )
    return path.read_text(encoding="utf-8", errors="ignore")


fail = []
total = 0
for folder, arts in urls.items():
    module = MODULE_MAP.get(folder, folder)
    for url in arts:
        # guard: refuse any disallowed path
        low = url.lower()
        if any(p in low for p in ["/search/", "/lists/", "/_layouts/", "/_catalogs/",
                                  "/pages/forms/", "/documents/forms/"]):
            fail.append((module, url, "DISALLOWED PATH SKIPPED"))
            continue
        slug = slugify(url.rsplit("/", 1)[-1])
        total += 1
        try:
            data = parse(fetch(url, slug))
            data = {
                "id": f"aap-toddler-{slug}",
                "stage": "toddler",
                "module": module,
                "url": url,
                **data,
                "source_note": "",
                "rights": "B",
                "verification": "raw_only",
                "items": [],
                "_note": "本地原始素材，仅供核对。不发布，不导入卡片数据。",
            }
            out = ROOT / "raw" / "aap" / "toddler" / module / (slug + ".raw.json")
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n",
                           encoding="utf-8")
            print(f"OK {module}/{slug}  body_en={len(data['body_en'])}")
        except Exception as e:
            fail.append((module, slug, str(e)[-200:]))
        time.sleep(DELAY)

print(f"\nattempted {total}, failed {len(fail)}")
for m, s, e in fail:
    print("FAIL", m, s, "|", e.replace("\n", " ")[:160])
