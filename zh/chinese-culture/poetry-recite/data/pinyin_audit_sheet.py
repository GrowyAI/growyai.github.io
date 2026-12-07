# -*- coding: utf-8 -*-
"""生成拼音人工校对工作表（只读）。

按语料输出两类高风险项：
A. 同字多读音（同语料内同一字标了不同音）—— 最强错误信号
B. 标注音 ≠ pypinyin 词组默认音 —— 可能是人工修正，也可能是错

用法: python data/pinyin_audit_sheet.py 小学经典
"""
import json
import sys
from collections import defaultdict
from pathlib import Path

from pypinyin import pinyin, Style

HERE = Path(__file__).resolve().parent
FILES = {
    "小学必背": "poems.json",
    "小学经典": "poems_primary_prose.json",
    "初中必背": "poems_junior.json",
    "初中经典": "poems_junior_prose.json",
    "高中必背": "poems_senior.json",
    "高中经典": "poems_senior_prose.json",
}
PUNCT = "，。！？；：、,.!?;:“”‘’（）()《》——…\n "


def load(corpus):
    arr = json.loads((HERE / FILES[corpus]).read_text(encoding="utf-8"))
    if isinstance(arr, dict):
        arr = arr.get("poems", arr.get("items", []))
    return arr


def main():
    corpus = sys.argv[1]
    arr = load(corpus)
    rows_mixed = []
    rows_diff = []
    readings = defaultdict(set)
    data = []
    for p in arr:
        for li, line in enumerate(p.get("lines") or []):
            text = line.get("text") or ""
            pys = line.get("pinyin") or []
            std = [x[0] for x in pinyin(text, style=Style.TONE)]
            for i, py in enumerate(pys):
                if not py or i >= len(text):
                    continue
                ch = text[i]
                if ch in PUNCT:
                    continue
                het = pinyin(ch, style=Style.TONE, heteronym=True)[0]
                rec = dict(id=p["id"], title=p["title"], li=li, i=i, ch=ch,
                           py=py, default=std[i] if i < len(std) else "?",
                           het=het, ctx=text[max(0, i - 8):i + 9])
                data.append(rec)
                readings[ch].add(py)
    for r in data:
        if len(readings[r["ch"]]) > 1:
            rows_mixed.append(r)
        if r["py"] != r["default"]:
            rows_diff.append(r)

    print("### %s  已标注多音字位置 %d" % (corpus, len(data)))
    print("### A. 同字多读音 %d 处 / %d 字" % (
        len(rows_mixed), len(set(r["ch"] for r in rows_mixed))))
    bych = defaultdict(list)
    for r in rows_mixed:
        bych[r["ch"]].append(r)
    for ch in sorted(bych, key=lambda c: -len(bych[c])):
        print("-- %s (%s) --" % (ch, "/".join(sorted(readings[ch]))))
        for r in bych[ch]:
            print("   %-6s | 默认%-6s | %s" % (r["py"], r["default"], r["ctx"]))
    print("### B. 标注≠默认 %d 处" % len(rows_diff))
    for r in rows_diff:
        print("   %-3s %-6s->%-6s 异读%s | %s" % (
            r["ch"], r["py"], r["default"], "/".join(r["het"]), r["ctx"]))


if __name__ == "__main__":
    main()
