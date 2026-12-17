#!/usr/bin/env python3
"""把人工抄写的 items 落盘为 raw/en/teen v2 文件，并做机械校验。

只做落盘 + 校验，不做任何筛选/截取。items 由人读原文后人工写成 JSON：
  .cache/teen_items/<module>/<slug>.json
格式：数组，每项 {age_label, age_years, domain, en, kind, value}
      （可选 en_source + en_patch，此时校验 en_source 为正文子串）

用法：python scripts/write_teen_item.py <module> <slug>
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
module, slug = sys.argv[1], sys.argv[2]
src = ROOT / "raw" / "aap" / "teen" / module / (slug + ".raw.json")
items_file = ROOT / ".cache" / "teen_items" / module / (slug + ".json")
out = ROOT / "raw" / "en" / "teen" / module / (slug + ".raw.json")

d = json.loads(src.read_text(encoding="utf-8"))
raw_body = d["body_en"]
body = re.sub(r"\s+", " ", raw_body.replace("\u00ad", "").replace("\u200b", "")).strip()
items = json.loads(items_file.read_text(encoding="utf-8"))

# 撇号/引号编码对齐：原文用弯撇号时，把 items 里的直撇号统一转弯（反之亦然）。
# 只做编码对齐，不改写措辞、不增删内容。
if "\u2019" in raw_body and "\u0027" not in raw_body:
    for it in items:
        it["en"] = it["en"].replace("\u0027", "\u2019")
        if "en_source" in it:
            it["en_source"] = it["en_source"].replace("\u0027", "\u2019")

def norm(s):
    return re.sub(r"\s+", " ", s.replace("\u00ad", "").replace("\u200b", "")).strip()

errs = []
for i, it in enumerate(items, 1):
    key = it.get("en_source", it["en"])
    if norm(key) not in body:
        errs.append(f"item {i}: en not in body: {key[:80]}")
    if it.get("n") != i:
        errs.append(f"item {i}: n={it.get('n')} expected {i}")
    for f in ["age_label", "age_years", "domain", "en", "kind", "value"]:
        if f not in it:
            errs.append(f"item {i}: missing {f}")
    if it.get("zh", "") != "":
        errs.append(f"item {i}: zh must be empty in stage1")

if errs:
    print("FAIL")
    for e in errs:
        print(" ", e)
    sys.exit(1)

out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps({
    "slug": slug,
    "url": d["url"],
    "module": module,
    "body_en": d["body_en"],
    "verification": "stage1_en_only",
    "verified_by": "人工逐句读原文后抄写完整语义单元（stage1，仅英文）",
    "items": items,
}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(f"OK {module}/{slug} {len(items)} items")
