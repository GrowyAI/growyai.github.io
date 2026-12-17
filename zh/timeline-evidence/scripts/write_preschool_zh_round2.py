"""第二轮中文润色写回：把润色稿写入 Preschool stage1 数据的 zh；
原第一轮译文保留到 zh_round1 字段。只落盘+校验，不改 en、不筛选、不翻译判断。

用法：python scripts/write_preschool_zh_round2.py <module> <slug>
润色稿：.cache/preschool_zh_round2/<module>/<slug>.json -> [{"n": 1, "zh": "..."}, ...]
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
module, slug = sys.argv[1], sys.argv[2]
target = ROOT / "raw/en/preschool" / module / f"{slug}.raw.json"
draft = ROOT / ".cache/preschool_zh_round2" / module / f"{slug}.json"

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
    it = items[n]
    # preserve round-1 translation once, idempotent across reruns
    if "zh_round1" not in it:
        it["zh_round1"] = it.get("zh", "")
    it["zh"] = zh

missing = set(items) - seen
if missing:
    raise SystemExit(f"FAIL missing translations: {sorted(missing)}")

body = re.sub(r"\s+", " ", data["body_en"].replace("\u00ad", "").replace("\u200b", "")).strip()
for it in data["items"]:
    key = re.sub(r"\s+", " ", it.get("en_source", it["en"]).replace("\u00ad", "").replace("\u200b", "")).strip()
    if key not in body:
        raise SystemExit(f"FAIL en not substring at n={it['n']}")

target.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(f"OK {module}/{slug}: {len(trans)} items, en unchanged, zh_round1 preserved")
