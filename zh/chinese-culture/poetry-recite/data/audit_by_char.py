# -*- coding: utf-8 -*-
"""按字分组生成穷举校对工作表。

每个多音字一张卡：列出该字全部出现位置、当前标注、可选读音、上下文。
供逐字语义判定，不抽样。输出 data/audit_by_char.json。
"""
import json
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
C = json.loads((HERE / "pinyin_candidates.json").read_text(encoding="utf-8"))

by_char = defaultdict(list)
for x in C:
    by_char[x["ch"]].append({
        "corpus": x["corpus"], "id": x["id"], "title": x["title"],
        "li": x["li"], "i": x["i"], "py": x["py"],
        "alts": x["alts"], "ctx": x["ctx"],
    })

cards = []
for ch, rows in sorted(by_char.items(), key=lambda kv: (-len(kv[1]), kv[0])):
    # 读音分布
    dist = {}
    for r in rows:
        dist[r["py"]] = dist.get(r["py"], 0) + 1
    cards.append({
        "ch": ch, "n": len(rows),
        "readings": sorted(dist.items(), key=lambda kv: -kv[1]),
        "rows": rows,
    })

out = HERE / "audit_by_char.json"
out.write_text(json.dumps(cards, ensure_ascii=False, indent=1), encoding="utf-8")
print("字数", len(cards), "总处", sum(c["n"] for c in cards))
print("前30字:", [(c["ch"], c["n"]) for c in cards[:30]])
print("已写", out)
