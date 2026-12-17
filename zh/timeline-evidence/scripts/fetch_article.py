#!/usr/bin/env python3
"""Fetch one HealthyChildren.org article and save structured raw material.

Raw material is LOCAL RESEARCH ONLY. It stores English original sentences
for verification. It is NOT published and NOT imported into the live cards.

Usage:
    python scripts/fetch_article.py <url> <stage> <module> <slug>

Output:
    raw/aap/<stage>/<module>/<slug>.raw.json   (title/url/date/source + body_en)
"""
import html
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / ".cache"


def fetch(url):
    CACHE.mkdir(exist_ok=True)
    path = CACHE / ("article_" + re.sub(r"\W+", "_", url)[-120:] + ".html")
    if not path.exists():
        subprocess.run(
            ["curl", "-sL", "--max-time", "40", url, "-o", str(path)],
            check=True,
        )
    return path.read_text(encoding="utf-8", errors="ignore")


def clean_body(fragment):
    s = re.sub(r"<script.*?</script>|<style.*?</style>", "", fragment, flags=re.S)
    s = re.sub(r"</(p|li|h[1-6]|tr)>", "\n", s, flags=re.I)
    s = re.sub(r"<br\s*/?>", "\n", s, flags=re.I)
    s = re.sub(r"<[^>]+>", "", s)
    s = html.unescape(s)
    s = re.sub(r"[ \t]+", " ", s)
    s = re.sub(r"\n\s*\n+", "\n", s)
    return s.strip()


def parse(page):
    title = re.search(r'<h1 class="page-title">(.*?)</h1>', page, re.S)
    date = re.search(r'og:article:published_time" content="([^"]+)', page)
    # Main article body lives in the RichHtmlField div.
    body = re.search(
        r'class="ms-rtestate-field"[^>]*>(.*?)</div>\s*</div>', page, re.S
    )
    return {
        "title_en": html.unescape(title.group(1)).strip() if title else "",
        "updated": date.group(1)[:10] if date else "",
        "body_en": clean_body(body.group(1)) if body else "",
    }


def main():
    if len(sys.argv) != 5:
        print(__doc__)
        sys.exit(2)
    url, stage, module, slug = sys.argv[1:5]
    data = parse(fetch(url))
    data = {
        "id": f"aap-{stage}-{slug}",
        "stage": stage,
        "module": module,
        "url": url,
        **data,
        "source_note": "",
        "rights": "B",
        "verification": "raw_only",
        "items": [],
        "_note": "本地原始素材，仅供核对。不发布，不导入卡片数据。",
    }
    out = ROOT / "raw" / "aap" / stage / module / (slug + ".raw.json")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(f"OK {out.relative_to(ROOT)}  body_en={len(data['body_en'])} chars")


if __name__ == "__main__":
    main()
