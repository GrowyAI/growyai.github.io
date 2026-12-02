# -*- coding: utf-8 -*-
"""生成小学现代文课文 poems_primary_prose.json。

2026-12-02 起准本改为统编版五年级上册《落花生》，不再用维基文库的
1922 年原版：原文里的「底／他／爹爹／夜阑」是民国用语，不是 OCR
错字，但和孩子手里的课本差异很大。文本取自国家数字教育资源公共服务
体系提供的统编版语文五年级上册 PDF，并与教习网、无忧考网等通行课文
转录交叉比对。

重点拼音按课文生字表 + 多音字 + 易读错字人工挑选，共 34 处；
《落花生》已设 pinyinMode:"key"，不会被 key_pinyin.py 二次过滤。
"""
import json
import re
import unicodedata
from pathlib import Path

from pypinyin import pinyin, Style

HERE = Path(__file__).resolve().parent
CJK = re.compile(r"[\u3400-\u9fff]")

# 统编版语文五年级上册《落花生》，15 个自然段。
TEXT = [
    "我们家的后园有半亩空地。母亲说：“让它荒着怪可惜的，你们那么爱吃花生，就开辟出来种花生吧。”我们姐弟几个都很高兴，买种，翻地，播种，浇水，没过几个月，居然收获了。",
    "母亲说：“今晚我们过一个收获节，请你们的父亲也来尝尝我们的新花生，好不好？”母亲把花生做成了好几样食品，还吩咐就在后园的茅亭里过这个节。",
    "那晚的天色不大好。可是父亲也来了，实在很难得。",
    "父亲说：“你们爱吃花生吗？”",
    "我们争着回答：“爱！”",
    "“谁能把花生的好处说出来？”",
    "姐姐说：“花生的味道很美。”",
    "哥哥说：“花生可以榨油。”",
    "我说：“花生的价钱便宜，谁都可以买来吃，都喜欢吃。这就是它的好处。”",
    "父亲说：“花生的好处很多，有一样最可贵。它的果实埋在地里，不像桃子、石榴、苹果那样，把鲜红嫩绿的果实高高地挂在枝上，使人一见就生爱慕之心。你们看它矮矮地长在地上，等到成熟了，也不能立刻分辨出来它有没有果实，必须挖起来才知道。”",
    "我们都说是，母亲也点点头。",
    "父亲接下去说：“所以你们要像花生，它虽然不好看，可是很有用。”",
    "我说：“那么，人要做有用的人，不要做只讲体面，而对别人没有好处的人。”",
    "父亲说：“对。这是我对你们的希望。”",
    "我们谈到深夜才散。花生做的食品都吃完了，父亲的话却深深地印在我的心上。",
]

SOURCE_URL = (
    "https://v2.ykt.cbern.com.cn/65/document/"
    "a72b8b2f5e724f2d9dc044cdd9e7d4a2/pdf.pdf"
)

# 课文生字表 + 多音字 + 易读错字。
PROSE_KEY = set("亩播浇吩咐亭榨榴慕矮谈空辟便种难散埋辨居获尝茅然深印")


def to_pinyin_array(text):
    """返回与 text 等长的数组：汉字为带调拼音，非汉字为 None。"""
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


def apply_polyphones(lines, rules):
    """按锚点短语覆盖拼音，返回被覆盖记录。"""
    applied = []
    for rule in rules:
        anchor = rule["anchor"]
        target = rule["target"]
        for line in lines:
            pos = line["text"].find(anchor)
            if pos < 0:
                continue
            tpos = pos + anchor.find(target)
            if 0 <= tpos < len(line["pinyin"]) and line["text"][tpos] == target:
                line["pinyin"][tpos] = rule["pinyin"]
                applied.append({
                    "anchor": anchor,
                    "pinyin": rule["pinyin"],
                    "why": rule.get("why", ""),
                })
                break
    return applied


def main():
    lines = []
    for text in TEXT:
        pys = to_pinyin_array(text)
        lines.append({
            "text": text,
            "pinyin": [
                py if ch in PROSE_KEY else None
                for ch, py in zip(text, pys)
            ],
        })

    rules = json.loads((HERE / "polyphones.json").read_text(encoding="utf-8"))
    applied = apply_polyphones(lines, [r for r in rules if r.get("title") == "落花生"])

    title = "落花生"
    slug = re.sub(r"[^a-zA-Z0-9]", "", unicodedata.normalize("NFKD", title))
    poem = {
        "id": "p5上_0",
        "title": title,
        "dynasty": "近现代",
        "author": "许地山",
        "stage": "五年级上",
        "grade": 5,
        "term": "上",
        "source": "课文",
        "url": SOURCE_URL,
        "lines": lines,
        "polyphones": applied,
        "notes": {},
        "vernacular": "",
        "textMode": "long",
        "pinyinMode": "key",
    }
    out = HERE / "poems_primary_prose.json"
    out.write_text(
        json.dumps([poem], ensure_ascii=False, indent=1) + "\n",
        encoding="utf-8",
    )
    print("wrote", out.name, "lines", len(lines),
          "chars", sum(len(l["text"]) for l in lines),
          "key pinyin", sum(1 for l in lines for p in l["pinyin"] if p),
          "polyphones", len(applied))


if __name__ == "__main__":
    main()
