# -*- coding: utf-8 -*-
"""从 hantang/yuwen docs 分支的统编版小学课文补入符合版权门槛的篇目。

只收作者在 1975 年底前去世（或公有领域古籍/寓言）的篇目；
选篇逐篇核对 frontmatter 的作者字段，正文沿用 build_prose_from_repo.parse_md。
《落花生》由 build_primary_prose.py 单独维护，本脚本不会覆盖它。
"""
import json
import re
import zipfile
from pathlib import Path

from build_prose_from_repo import norm, parse_md, pinyin_array
from key_pinyin import build_key_chars
from senior_pinyin_rules import to_pinyin_array

ZIP = Path(r"C:\Users\kelly\AppData\Local\Temp\yuwen-docs.zip")
OUT = "poems_primary_prose.json"

# 篇名 -> (frontmatter 作者关键字, 规范作者, 逝世年上限判定用说明)
PICKS = {
    "两件宝": ("陶行知", "陶行知"),
    "乌鸦喝水": ("伊索寓言", "《伊索寓言》"),
    "花的学校": ("泰戈尔", "泰戈尔 / 郑振铎 译"),
    "在天晴了的时候": ("戴望舒", "戴望舒"),
    "母鸡": ("老舍", "老舍"),
    "猫": ("老舍", "老舍"),
    "白鹅": ("丰子恺", "丰子恺"),
}
STAGE = {"01": "一年级上", "03": "三年级上", "04": "四年级下"}


def main():
    items = json.load(open(OUT, encoding="utf-8"))
    existing = {norm(x["title"]) for x in items}
    ids = {x["id"] for x in items}
    key_chars = build_key_chars()
    added = []
    with zipfile.ZipFile(ZIP) as z:
        for name in z.namelist():
            if "/text/" not in name or not name.endswith(".md") or name.endswith("/index.md"):
                continue
            m = re.match(r"yuwen-docs/(0[1-6][abx])-", name)
            if not m:
                continue
            raw = z.read(name).decode("utf-8")
            ftitle = re.search(r'^title:[ ]*"([^"]*)"', raw, re.M)
            fauthor = re.search(r'^author:[ ]*"([^"]*)"', raw, re.M)
            if not ftitle or not fauthor:
                continue
            title = ftitle.group(1).lstrip("※*").strip()
            if title not in PICKS or norm(title) in existing:
                continue
            keyword, author = PICKS[title]
            if keyword not in fauthor.group(1):
                print("跳过（作者不符）", title, fauthor.group(1))
                continue
            _, _, paras = parse_md(raw)
            if sum(len(p) for p in paras) < 30:
                continue
            volume = m.group(1)
            ident = "pP_" + re.sub(r"[^\w\u3400-\u9fff]", "", title)[:24]
            while ident in ids:
                ident += "_"
            ids.add(ident)
            item = {
                "id": ident,
                "title": title,
                "dynasty": "",
                "author": author,
                "stage": STAGE[volume[:2]],
                "source": "课文",
                "url": "https://github.com/hantang/yuwen/tree/docs/" + volume + "/text",
                "titlePinyin": to_pinyin_array(title, "title"),
                "dynastyPinyin": [],
                "authorPinyin": to_pinyin_array(author, "author"),
                "lines": [{"text": t, "pinyin": pinyin_array(t)} for t in paras],
                "polyphones": [], "notes": {}, "vernacular": "",
            }
            count = sum(len(t) for t in paras)
            if count > 200:
                item["textMode"] = "long"
                item["pinyinMode"] = "key"
                for line in item["lines"]:
                    line["pinyin"] = [v if c in key_chars else None
                                      for c, v in zip(line["text"], line["pinyin"])]
            items.append(item)
            added.append((title, len(paras), count))
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(items, f, ensure_ascii=False, indent=1)
    print("共", len(items), "篇；新增", len(added))
    for t, n, c in added:
        print("  ", t, n, "段", c, "字")


if __name__ == "__main__":
    main()
