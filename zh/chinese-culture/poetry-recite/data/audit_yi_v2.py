# -*- coding: utf-8 -*-
"""『一』变调草稿 v2：用单字读音取后字声调（避免词组读音噪声）。
变调只看后字声调：4声→yí，1/2/3声→yì，词尾/句尾/数字罗列→本调yī。
多音字后字声调不同的，单独标出供人工核对。
"""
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
    m = re.search(r"[áíóúǘéàìòùǜèāīōūǖēǎǐǒǔǚě]", py)
    if not m:
        return None
    ch = m.group()
    if ch in "àìòùǜè":
        return 4
    if ch in "áíóúǘ":
        return 2
    if ch in "ǎǐǒǔǚ":
        return 3
    return 1

# 多音字后字：不同读音声调可能不同，需人工核对
POLY_DIFF = {
    "为": "wéi(2)/wèi(4)", "石": "shí(2)/dàn(4)", "重": "chóng(2)/zhòng(4)",
    "少": "shǎo(3)/shào(4)", "数": "shǔ(3)/shù(4)", "地": "dì(4)/de(轻)",
    "的": "dí(2)/dì(4)/de(轻)", "得": "dé(2)/děi(3)/de(轻)",
    "了": "liǎo(3)/le(轻)", "着": "zhāo(1)/zháo(2)/zhe(轻)",
    "长": "cháng(2)/zhǎng(3)", "好": "hǎo(3)/hào(4)",
    "相": "xiāng(1)/xiàng(4)", "将": "jiāng(1)/jiàng(4)",
    "发": "fā(1)/fà(4)", "当": "dāng(1)/dàng(4)", "和": "hé(2)/hè(4)/hú(2)",
}
PUNC = set("。，、；：？！\"'“”‘’（）《》—…· 　")

cards = json.load(open("data/audit_by_char.json", encoding="utf-8"))
c = next(x for x in cards if x["ch"] == "一")
rows = []
for r in c["rows"]:
    txt = findline(r["id"], r["li"])
    nxt = txt[r["i"] + 1] if r["i"] + 1 < len(txt) else ""
    if not nxt or nxt in PUNC:
        should, nxtpy, t, flag = "yī", "", None, "词尾/标点"
    else:
        nxtpy = pinyin(nxt, style=Style.TONE)[0][0]
        t = tone(nxtpy)
        if t == 4:
            should = "yí"
        else:
            should = "yì"
        flag = "多音后字:" + POLY_DIFF[nxt] if nxt in POLY_DIFF else ""
    rows.append({
        "id": r["id"], "li": r["li"], "i": r["i"], "old": r["py"],
        "should": should, "nxt": nxt, "nxtpy": nxtpy, "tone": t,
        "flag": flag, "ctx": txt[max(0, r["i"] - 8):r["i"] + 9],
    })

from collections import Counter
print("应收读音:", dict(Counter(x["should"] for x in rows)))
print("当前→应:", dict(Counter((x["old"], x["should"]) for x in rows)))
mult = [x for x in rows if x["flag"].startswith("多音")]
print("\n多音后字需人工核对 %d 处:" % len(mult))
for x in mult:
    print(" %s li%d i%d 后[%s=%s] 规则%s | %s" %
          (x["id"], x["li"], x["i"], x["nxt"], x["nxtpy"], x["should"], x["ctx"]))
print("\n词尾/标点 %d 处:" % len([x for x in rows if x["flag"] == "词尾/标点"]))
for x in rows:
    if x["flag"] == "词尾/标点":
        print(" %s li%d i%d 当前%s | %s" % (x["id"], x["li"], x["i"], x["old"], x["ctx"]))
json.dump(rows, open("data/AUDIT_一_rows_v2.json", "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print("\n已写 data/AUDIT_一_rows_v2.json")
