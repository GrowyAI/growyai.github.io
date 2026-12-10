# -*- coding: utf-8 -*-
"""把标题/朝代/作者候选按字分组，生成穷举校对工作表。

与正文的 audit_by_char.json 分开存放，避免正文 1–300 字台账顺序被打乱。
输出 data/audit_by_char_header.json。
"""
import json
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
C = json.loads((HERE / "header_candidates.json").read_text(encoding="utf-8"))

by_char = defaultdict(list)
for x in C:
    by_char[x["ch"]].append({
        "corpus": x["corpus"], "id": x["id"], "title": x["title"],
        "field": x["field"], "i": x["i"], "ch": x["ch"],
        "py": x["py"], "alts": x["alts"], "text": x["text"],
    })

cards = []
for ch, rows in sorted(by_char.items(), key=lambda kv: (-len(kv[1]), kv[0])):
    dist = {}
    for r in rows:
        dist[r["py"]] = dist.get(r["py"], 0) + 1
    cards.append({
        "ch": ch, "n": len(rows),
        "readings": sorted(dist.items(), key=lambda kv: -kv[1]),
        "rows": rows,
    })

out = HERE / "audit_by_char_header.json"
out.write_text(json.dumps(cards, ensure_ascii=False, indent=1), encoding="utf-8")
print("header 字数", len(cards), "总处", sum(c["n"] for c in cards))
print("前30字:", [(c["ch"], c["n"]) for c in cards[:30]])
print("已写", out)
