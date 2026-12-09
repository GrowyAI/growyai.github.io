"""按词组语境读音计算『一』的变调，供人工复核。变调≠多音，需用户确认口径。"""
import json
import glob
import re
from pypinyin import pinyin, Style

def findline(cid, li):
    for fn in glob.glob("data/poems*.json"):
        d = json.load(open(fn, encoding="utf-8"))
        items = d["poems"] if isinstance(d, dict) and "poems" in d else d
        for p in items:
            if p.get("id") == cid:
                L = p["lines"][li]
                return L["text"] if isinstance(L, dict) else L
    return None

def tone(py):
    m = re.search(r"[áíóúǘàìòùǜāīōūǖǎǐǒǔǚ]", py)
    if not m:
        return 1
    ch = m.group()
    if ch in "àìòùǜ":
        return 4
    if ch in "áíóúǘ":
        return 2
    if ch in "ǎǐǒǔǚ":
        return 3
    return 1

cards = json.load(open("data/audit_by_char.json", encoding="utf-8"))
c = next(x for x in cards if x["ch"] == "一")
rows = []
for r in c["rows"]:
    txt = findline(r["id"], r["li"])
    pil = pinyin(txt, style=Style.TONE)
    nxt = txt[r["i"] + 1] if r["i"] + 1 < len(txt) else ""
    nxtpy = pil[r["i"] + 1][0] if r["i"] + 1 < len(pil) else None
    t = tone(nxtpy) if nxtpy else None
    if t == 4:
        should = "yí"
    elif t in (1, 2, 3):
        should = "yì"
    else:
        should = "yī"
    rows.append({
        "id": r["id"], "li": r["li"], "i": r["i"],
        "old": r["py"], "should": should,
        "nxt": nxt, "nxtpy": nxtpy, "tone": t,
        "ctx": txt[max(0, r["i"] - 6):r["i"] + 8],
    })

from collections import Counter
print("词组语境规则应有读音分布:", dict(Counter(x["should"] for x in rows)))
print("当前→应有:", dict(Counter((x["old"], x["should"]) for x in rows)))
print()
changed = [x for x in rows if x["old"] != x["should"]]
print("规则应改处数:", len(changed))
for x in changed:
    print("%s|li%d i%d|%s→%s|后[%s]=%s(%s)|%s" % (
        x["id"], x["li"], x["i"], x["old"], x["should"],
        x["nxt"], x["nxtpy"], x["tone"], x["ctx"]))
json.dump(rows, open("data/AUDIT_一_rows.json", "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print("\n已写 data/AUDIT_一_rows.json")
