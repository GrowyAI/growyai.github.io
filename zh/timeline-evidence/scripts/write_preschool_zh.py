"""把人工翻译的 zh 写回 Preschool stage1 数据；只落盘+校验，不做翻译。

用法：python scripts/write_preschool_zh.py <module> <slug>
中间稿：.cache/preschool_zh/<module>/<slug>.json  -> [{"n": 1, "zh": "..."}, ...]
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
module, slug = sys.argv[1], sys.argv[2]
target = ROOT / "raw/en/preschool" / module / f"{slug}.raw.json"
draft = ROOT / ".cache/preschool_zh" / module / f"{slug}.json"

data = json.loads(target.read_text(encoding="utf-8"))
trans = json.loads(draft.read_text(encoding="utf-8"))

items = {it["n"]: it for it in data["items"]}
seen = set()
for rec in trans:
    n = rec["n"]
    if n not in items:
        raise SystemExit(f"FAIL n={n} not in article")
    if n in seen:
        raise SystemExit(f"FAIL duplicate n={n}")
    seen.add(n)
    zh = rec.get("zh", "").strip()
    if not zh:
        raise SystemExit(f"FAIL empty zh at n={n}")
    items[n]["zh"] = zh

missing = set(items) - seen
if missing:
    raise SystemExit(f"FAIL missing translations: {sorted(missing)}")

body = re.sub(r"\s+", " ", data["body_en"].replace("\u00ad", "").replace("\u200b", "")).strip()
for it in data["items"]:
    key = re.sub(r"\s+", " ", it.get("en_source", it["en"]).replace("\u00ad", "").replace("\u200b", "")).strip()
    if key not in body:
        raise SystemExit(f"FAIL en not substring at n={it['n']}")

target.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(f"OK {module}/{slug}: {len(trans)} items, all en unchanged and substring-valid")
