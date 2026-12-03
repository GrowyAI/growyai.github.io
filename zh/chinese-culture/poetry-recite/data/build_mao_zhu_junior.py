# -*- coding: utf-8 -*-
"""补入毛泽东《纪念白求恩》、朱德《回忆我的母亲》（统编版七上第四单元第13/14课）。

文本来源：hantang/yuwen docs 分支 07a-七年级上册/text/第四单元/*.md（统编版课文
text 层，非 raw 原作）。作者逝世 1976，按用户 2026-12-03 明确确认纳入（见
build_prose_from_repo.py 的 FORCE_INCLUDE_TITLES），正文与拼音均复用主脚本同一套
parse_md / pinyin_array / to_pinyin_array / 重点拼音规则，幂等：标题已在库则跳过。
"""
import json
import re
import zipfile

from build_prose_from_repo import norm, parse_md, pinyin_array
from key_pinyin import build_key_chars
from senior_pinyin_rules import to_pinyin_array

ZIP = "C:/Users/kelly/AppData/Local/Temp/yuwen-docs.zip"
OUT = "poems_junior_prose.json"
LESSONS = [
    ("纪念白求恩", "毛泽东", "七年级上册",
     "yuwen-docs/07a-七年级上册/text/第四单元/纪念白求恩.md"),
    ("回忆我的母亲", "朱德", "七年级上册",
     "yuwen-docs/07a-七年级上册/text/第四单元/回忆我的母亲.md"),
]


def main():
    items = json.load(open(OUT, encoding="utf-8"))
    existing = {norm(x["title"]) for x in items}
    ids = {x["id"] for x in items}
    key_chars = build_key_chars()
    z = zipfile.ZipFile(ZIP)
    added = []
    for title, author, stage, path in LESSONS:
        if norm(title) in existing:
            print("跳过（已存在）", title)
            continue
        raw = z.read(path).decode("utf-8")
        _, _, lines = parse_md(raw)
        lines = [x for x in lines if x]  # parse_md 已滤掉题注日期块
        ident = "jP_" + re.sub(r"[^\w\u3400-\u9fff]", "", title)[:24]
        while ident in ids:
            ident += "_"
        ids.add(ident)
        item = {
            "id": ident, "title": title, "dynasty": "", "author": author,
            "stage": stage, "source": "课文",
            "url": "https://github.com/hantang/yuwen/tree/docs/07a-七年级上册/text",
            "titlePinyin": to_pinyin_array(title, "title"),
            "dynastyPinyin": [],
            "authorPinyin": to_pinyin_array(author, "author"),
            "lines": [{"text": t, "pinyin": pinyin_array(t)} for t in lines],
            "polyphones": [], "notes": {}, "vernacular": "",
        }
        count = sum(len(t) for t in lines)
        if count > 200:
            item["textMode"] = "long"
            item["pinyinMode"] = "key"
            for line in item["lines"]:
                line["pinyin"] = [v if c in key_chars else None
                                  for c, v in zip(line["text"], line["pinyin"])]
        items.append(item)
        added.append((title, len(lines), count))

    if added:
        with open(OUT, "w", encoding="utf-8") as f:
            json.dump(items, f, ensure_ascii=False, indent=1)
    print("共", len(items), "篇；新增", added)


if __name__ == "__main__":
    main()
