# -*- coding: utf-8 -*-
"""补入朱自清《匆匆》（统编版六年级下第8课）。

文本来源：教材 PDF 为扫描件无文字层，改用多来源交叉核对定稿。
核对口径见 data/README.md「小学候选版权核对」。关键异文按众数 + 权威源
（1922 原版、人民日报客户端、新华网、百度百科、内蒙古智慧教育平台、
超星标注人教版、部编版百度文库）一致取「罢 / 去来 / 在默默里 / 遮挽着 /
飞去了 / 掩着面 / 做些什么 / 的回去罢」。幂等：标题已在库则跳过。
"""
import json
import re

from build_prose_from_repo import norm, pinyin_array
from key_pinyin import build_key_chars
from senior_pinyin_rules import to_pinyin_array

OUT = "poems_primary_prose.json"
TITLE = "匆匆"
AUTHOR = "朱自清"
STAGE = "六年级下"
URL = "https://baike.baidu.com/item/%E5%8C%86%E5%8C%86/1577840"  # 交叉核对主参考

PARAS = [
    "燕子去了，有再来的时候；杨柳枯了，有再青的时候；桃花谢了，有再开的时候。但是，聪明的，你告诉我，我们的日子为什么一去不复返呢？——是有人偷了他们罢：那是谁？又藏在何处呢？是他们自己逃走了罢：现在又到了哪里呢？",
    "我不知道他们给了我多少日子，但我的手确乎是渐渐空虚了。在默默里算着，八千多日子已经从我手中溜去，像针尖上一滴水滴在大海里，我的日子滴在时间的流里，没有声音，也没有影子。我不禁头涔涔而泪潸潸了。",
    "去的尽管去了，来的尽管来着，去来的中间，又怎样地匆匆呢？早上我起来的时候，小屋里射进两三方斜斜的太阳。太阳他有脚啊，轻轻悄悄地挪移了；我也茫茫然跟着旋转。于是——洗手的时候，日子从水盆里过去；吃饭的时候，日子从饭碗里过去；默默时，便从凝然的双眼前过去。我觉察他去的匆匆了，伸出手遮挽时，他又从遮挽着的手边过去，天黑时，我躺在床上，他便伶伶俐俐地从我身上跨过，从我脚边飞去了。等我睁开眼和太阳再见，这算又溜走了一日。我掩着面叹息。但是新来的日子的影儿又开始在叹息里闪过了。",
    "在逃去如飞的日子里，在千门万户的世界里的我能做些什么呢？只有徘徊罢了，只有匆匆罢了；在八千多日的匆匆里，除徘徊外，又剩些什么呢？过去的日子如轻烟，被微风吹散了，如薄雾，被初阳蒸融了；我留着些什么痕迹呢？我何曾留着像游丝样的痕迹呢？我赤裸裸来到这世界，转眼间也将赤裸裸的回去罢？但不能平的，为什么偏要白白走这一遭啊？",
    "你聪明的，告诉我，我们的日子为什么一去不复返呢？",
]


def main():
    items = json.load(open(OUT, encoding="utf-8"))
    if any(norm(x["title"]) == norm(TITLE) for x in items):
        print("跳过（已存在）", TITLE)
        return
    ids = {x["id"] for x in items}
    key_chars = build_key_chars()
    ident = "pP_" + re.sub(r"[^\w\u3400-\u9fff]", "", TITLE)[:24]
    while ident in ids:
        ident += "_"
    item = {
        "id": ident,
        "title": TITLE,
        "dynasty": "",
        "author": AUTHOR,
        "stage": STAGE,
        "source": "课文",
        "url": URL,
        "titlePinyin": to_pinyin_array(TITLE, "title"),
        "dynastyPinyin": [],
        "authorPinyin": to_pinyin_array(AUTHOR, "author"),
        "lines": [{"text": t, "pinyin": pinyin_array(t)} for t in PARAS],
        "polyphones": [], "notes": {}, "vernacular": "",
    }
    count = sum(len(t) for t in PARAS)
    if count > 200:
        item["textMode"] = "long"
        item["pinyinMode"] = "key"
        for line in item["lines"]:
            line["pinyin"] = [v if c in key_chars else None
                              for c, v in zip(line["text"], line["pinyin"])]
    items.append(item)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(items, f, ensure_ascii=False, indent=1)
    print("共", len(items), "篇；新增", TITLE, len(PARAS), "段", count, "字")


if __name__ == "__main__":
    main()
