# -*- coding: utf-8 -*-
"""第 901–1200 字逐字穷举校对（正文剩余 174 字 / 174 处 + header 21 字 / 34 处）。

正文应改 9 处（9 字）：兑1、適1、校1、昳1、荫1、捋1、砉1、担1、琢1。
header 应改 0 处（21 字 / 34 处全部维持）。
依据见 AUDIT_CHAR_901-1200_REVIEW.md。
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
FILES = {
    "小学必背": "poems.json", "小学经典": "poems_primary_prose.json",
    "初中必背": "poems_junior.json", "初中经典": "poems_junior_prose.json",
    "高中必背": "poems_senior.json", "高中经典": "poems_senior_prose.json",
}
CORPUS_OF = {}
CORPUS_ITEMS = []
for c, fn in FILES.items():
    items = json.loads((HERE / fn).read_text(encoding="utf-8"))
    CORPUS_ITEMS.extend(items)
    for p in items:
        CORPUS_OF[p["id"]] = c
BY_ID = {p["id"]: p for p in CORPUS_ITEMS}

# 正文：(id, li, i) -> (new, why)
FIX = {
"兑": {
 ("j8下_74",0,75):("yuè","「《兑命》曰『学学半』」兑通「说(yuè)」，指殷商贤相傅说，《兑命》即《尚书·说命》（古诗文网《虽有嘉肴》文言知识「(兑)命通『说(yuè)』，指殷商贤相傅说」；安徽基础教育资源平台《虽有嘉肴》教学设计「兑命(yuè)」；古文岛多处同）；现标 duì 不合通假"),
},
"適": {
 ("j9上_97",1,10):("zhé","「发闾左適戍渔阳」適通「谪」，发配、流放，读 zhé（古诗文网《陈涉世家》通假字「適(zhé)通『谪』，被发配、被流放」；21世纪教育网统编九上讲义「发闾左適戍渔阳，適(zhé)通谪」；多课件同）；现标 shì 不合通假"),
},
"校": {
 ("g6上_106",0,85):("jiào","「则校可知矣」校通「较」，比较、衡量，读 jiào（统编六下《文言文二则·曹冲称象》导学案「校(jiào)——则校可知，同『较』，比较，不要读成 xiào」；学科网/21世纪教育网文言文注释「校(jiào)：同『较』，比较」；苏州实验小学古文诵读注「校(jiào)」）；现标 xiào 只用于学校/校核义，不合此处"),
},
"昳": {
 ("j9上_96",0,11):("yì","「而形貌昳丽」昳丽=光艳美丽，昳读 yì（学习强国《邹忌讽齐王纳谏》「昳(yì逸)丽：漂亮，气度不凡」；香港教育局文言文注「昳：漢[yì]」；统编九下教案「昳丽(yì)」；古文岛「昳(yì)丽：光艳美丽」）；现标 dié 仅用于「日昳」（午后日偏西）等，不合此处"),
},
"荫": {
 ("h必上_4",5,2):("yìn","「榆柳荫后檐，桃李罗堂前」荫=遮蔽（动词），读 yìn（武汉教育云《归园田居》课本梳理「荫(yìn)：荫蔽」；汉典「荫 yìn 动 遮蔽，《归园田居》『榆柳荫后檐』」；《国语辞典》「荫 yìn 动 遮蔽」）；现标 yīn 只用于树荫（名词）义，此处作动词"),
},
"捋": {
 ("h必上_1",1,17):("luō","「采采芣苢，薄言捋之」捋=顺着茎滑动成把地采取，读 luō（统编必修上《芣苢》课件「捋(luō)：从茎上成把地取下」；武汉教育云《芣苢》「捋(luō)：顺着茎滑动成把地采取」；多份统编课件注音 luō）；现标 lǚ 只用于「捋胡子」等，不合采集义"),
},
"砉": {
 ("h必下_21",0,29):("xū","「砉然向然，奏刀騞然」砉=皮骨相离的象声词，读 xū（统编选择性必修下《庖丁解牛》教材注「砉(xū)然：象声词，皮骨相离的声音」；武汉教育云、百度百科《养生主》注「砉(xū)：象声词」）；现标 huō 是下一字「騞(huō)然」的读音，二字拟声需分流"),
},
"担": {
 ("j7下_23",0,30):("dàn","「有卖油翁释担而立」担=挑在肩上的担子（名词），读 dàn（统编七下《卖油翁》课件课文注音「释担(dàn)」；香港教育局《賣油翁》注「釋擔：放下挑在擔上的東西，擔：扁擔」；汉典「担 dàn 名，《归田录》『有卖油翁释担而立』」）；现标 dān 只用于动词「用肩挑/承担」义"),
},
"琢": {
 ("g1下_9",6,2):("zhuó","「玉不琢，不成器」琢=雕刻加工玉石，读 zhuó（汉典/新华字典「琢 zhuó：雕刻玉石，玉不琢不成器」；zuó 仅用于「琢磨」思索义且『磨』读轻声）；现标 zuó 不合雕刻义"),
},
}

# header：(id, field, i) -> (new, why)
HFIX = {}


def ctx_of(pid, li, i):
    p = BY_ID[pid]
    t = p["lines"][li]["text"]
    return t[max(0, i - 8):min(len(t), i + 9)]


def hctx_of(pid, fld, i):
    return BY_ID[pid].get(fld) or ""


def main():
    total = 0
    for ch, rows in FIX.items():
        dec = []
        for (pid, li, i), spec in rows.items():
            new, why = spec[0], spec[1]
            p = BY_ID[pid]
            line = p["lines"][li]
            assert line["text"][i] == ch, (pid, li, i, ch, line["text"][i])
            old = line["pinyin"][i]
            assert old != new, (pid, li, i, "old==new")
            dec.append({"corpus": CORPUS_OF[pid], "id": pid, "li": li, "i": i,
                        "ch": ch, "old": old, "new": new,
                        "ctx": ctx_of(pid, li, i), "why": why})
        path = HERE / ("AUDIT_CHAR_%s_decisions.json" % ch)
        path.write_text(json.dumps(dec, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print("正文", ch, len(dec), "处 ->", path.name)
        total += len(dec)
    print("正文应改合计", total)

    htotal = 0
    for ch, rows in HFIX.items():
        dec = []
        for (pid, fld, i), (new, why) in rows.items():
            p = BY_ID[pid]
            text = p.get(fld) or ""
            pys = p.get({"title": "titlePinyin", "dynasty": "dynastyPinyin",
                         "author": "authorPinyin"}[fld]) or []
            assert text[i] == ch, (pid, fld, i, ch, text[i])
            old = pys[i]
            assert old != new, (pid, fld, i, "old==new")
            dec.append({"corpus": CORPUS_OF[pid], "id": pid, "field": fld,
                        "i": i, "ch": ch, "old": old, "new": new,
                        "ctx": hctx_of(pid, fld, i), "why": why})
        path = HERE / ("AUDIT_HEADER_%s_decisions.json" % ch)
        path.write_text(json.dumps(dec, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print("header", ch, len(dec), "处 ->", path.name)
        htotal += len(dec)
    print("header 应改合计", htotal)


if __name__ == "__main__":
    main()
