# -*- coding: utf-8 -*-
"""把维基文库缓存的公有领域课文转成与 poems.json 同构的 poems_primary_prose.json。
当前只纳入原文完整、无需猜补缺字的篇目；其余候选保留在 raw_primary_prose.json 待人工校对。
"""
import json
import re
import unicodedata
import zhconv
from pypinyin import pinyin, Style

CJK = re.compile(r"[\u3400-\u9fff]")

# 六三制统编版 2026 年级册次
PICK = {
    "落花生": {"stage": "五年级上", "grade": 5, "term": "上",
             "author": "许地山", "dynasty": "近现代", "source": "课文",
             "url": "https://zh.wikisource.org/wiki/落花生",
             "start": 2, "end": 13},
}


def to_pinyin_array(text):
    out = [None] * len(text)
    chars = [c for c in text if CJK.match(c)]
    if not chars:
        return out
    vals = [p[0] for p in pinyin("".join(chars), style=Style.TONE, heteronym=False)]
    it = iter(vals)
    for i, c in enumerate(text):
        if CJK.match(c):
            out[i] = next(it)
    return out


def main():
    cache = json.load(open("_ws_cache.json", encoding="utf-8"))
    poems = []
    for title, cfg in PICK.items():
        raw = cache[title][cfg["start"]:cfg["end"]]
        lines = []
        for ln in raw:
            s = zhconv.convert(ln, "zh-cn")
            s = re.sub(r"\s+", " ", s).strip()
            if s:
                lines.append({"text": s, "pinyin": to_pinyin_array(s)})
        slug = re.sub(r"[^a-zA-Z0-9]", "", unicodedata.normalize("NFKD", title))
        poems.append({
            "id": f"p{cfg['grade']}{cfg['term']}_{slug or 0}",
            "title": title,
            "dynasty": cfg["dynasty"],
            "author": cfg["author"],
            "stage": cfg["stage"],
            "grade": cfg["grade"],
            "term": cfg["term"],
            "source": cfg["source"],
            "url": cfg["url"],
            "lines": lines,
            "polyphones": [],
            "notes": {},
            "vernacular": "",
        })
    with open("poems_primary_prose.json", "w", encoding="utf-8") as f:
        json.dump(poems, f, ensure_ascii=False, indent=1)
    print("wrote poems_primary_prose.json", len(poems),
          "lines", sum(len(x["lines"]) for x in poems),
          "chars", sum(sum(len(l["text"]) for l in x["lines"]) for x in poems))


if __name__ == "__main__":
    main()
