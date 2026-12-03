# -*- coding: utf-8 -*-
"""把从统编版整册 PDF 文字层校出的课文并入初中「经典课文」数据。

前置：extract_prose_from_pdf.py 已用首末句锚点裁掉预习/助读系统；
本脚本只生成拼音字段和长文标记，不改正文一个字。
"""
import json
import re
import unicodedata

import extract_prose_from_pdf as X
from build_prose_from_repo import norm, pinyin_array
from key_pinyin import build_key_chars
from senior_pinyin_rules import to_pinyin_array

OUT = "poems_junior_prose.json"


def main():
    items = json.load(open(OUT, encoding="utf-8"))
    existing = {norm(x["title"]) for x in items}
    ids = {x["id"] for x in items}
    key_chars = build_key_chars()
    folder = {"08b": "08b-八年级下册", "09a": "09a-九年级上册"}
    added = []
    for title, (pdf, _s, _e, author, stage, _head, _tail) in X.LESSONS.items():
        if norm(title) in existing:
            continue
        paras = X.extract(title)
        if not paras:
            continue
        ident = "jP_" + re.sub(r"[^\w\u3400-\u9fff]", "", title)[:24]
        while ident in ids:
            ident += "_"
        ids.add(ident)
        item = {
            "id": ident,
            "title": title,
            "dynasty": "",
            "author": author,
            "stage": stage,
            "source": "课文",
            "url": "https://github.com/hantang/yuwen/tree/docs/" + folder[pdf] + "/pdf",
            "titlePinyin": to_pinyin_array(title, "title"),
            "dynastyPinyin": [],
            "authorPinyin": to_pinyin_array(author, "author"),
            "lines": [{"text": t, "pinyin": pinyin_array(t)} for t in paras],
            "polyphones": [], "notes": {}, "vernacular": "",
        }
        char_count = sum(len(t) for t in paras)
        if char_count > 200:
            item["textMode"] = "long"
            item["pinyinMode"] = "key"
            for line in item["lines"]:
                line["pinyin"] = [v if c in key_chars else None
                                  for c, v in zip(line["text"], line["pinyin"])]
        items.append(item)
        added.append((title, len(paras), char_count))
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(items, f, ensure_ascii=False, indent=1)
    print("共", len(items), "篇；新增", len(added))
    for t, n, c in added:
        print("  ", t, n, "段", c, "字")


if __name__ == "__main__":
    main()
