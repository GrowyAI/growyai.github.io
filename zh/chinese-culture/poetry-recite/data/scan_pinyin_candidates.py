# -*- coding: utf-8 -*-
"""扫描六语料里已标注拼音的多音字候选，供人工逐块校对。

只读：不修改任何语料或音频。输出 data/pinyin_candidates.json。
"""
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

from pypinyin import pinyin, Style

HERE = Path(__file__).resolve().parent
FILES = [
    ("poems.json", "小学必背"),
    ("poems_primary_prose.json", "小学经典"),
    ("poems_junior.json", "初中必背"),
    ("poems_junior_prose.json", "初中经典"),
    ("poems_senior.json", "高中必背"),
    ("poems_senior_prose.json", "高中经典"),
]

_CACHE = {}


def readings(ch):
    if ch not in _CACHE:
        try:
            rs = pinyin(ch, style=Style.TONE, heteronym=True)[0]
            _CACHE[ch] = list(dict.fromkeys(rs))
        except Exception:
            _CACHE[ch] = []
    return _CACHE[ch]


def main():
    hidden = set(json.loads((HERE / "hidden_ids.json").read_text(encoding="utf-8")))
    out = []
    for fn, corpus in FILES:
        items = json.loads((HERE / fn).read_text(encoding="utf-8"))
        if isinstance(items, dict):
            items = items.get("poems", items.get("items", []))
        for p in items:
            if p["id"] in hidden:
                continue
            for li, line in enumerate(p.get("lines") or []):
                text = line.get("text") or ""
                pys = line.get("pinyin") or []
                for i, py in enumerate(pys):
                    if not py or i >= len(text):
                        continue
                    ch = text[i]
                    rs = readings(ch)
                    if len(rs) < 2:
                        continue
                    out.append({
                        "corpus": corpus,
                        "id": p["id"],
                        "title": p["title"],
                        "li": li,
                        "i": i,
                        "ch": ch,
                        "py": py,
                        "alts": rs,
                        "ctx": text[max(0, i - 8):min(len(text), i + 9)],
                    })

    path = HERE / "pinyin_candidates.json"
    path.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")

    by_corpus = Counter(x["corpus"] for x in out)
    by_char = Counter(x["ch"] for x in out)
    print("候选总数", len(out))
    for fn, corpus in FILES:
        print(" ", corpus, by_corpus[corpus])
    print("最常见多音字 top30:", by_char.most_common(30))
    print("已写", path)


if __name__ == "__main__":
    main()
