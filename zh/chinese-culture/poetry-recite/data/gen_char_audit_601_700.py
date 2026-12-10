# -*- coding: utf-8 -*-
"""第 601–700 字逐字穷举校对（100 字 / 正文 345 处 + header 47 处）。

正文应改 19 处：邪4、蕃3、俟1、宁2、挑2、达1、龟2、冯1、阿1、偻2。
header 应改 0 处（26 字 / 47 处全部维持）。
依据见 AUDIT_CHAR_601-700_REVIEW.md。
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
"邪": {
 ("j7下_21",0,43):("yé","「孤岂欲卿治经为博士邪」邪通「耶」，句末表反问语气，读 yé（统编《孙权劝学》通假字表「邪(yé)通耶」；人人文库统编七下通假清单「邪通耶，读yé」）"),
 ("j8下_72",0,154):("yé","「其正色邪」邪通「耶」，表疑问语气，读 yé（统编《北冥有鱼》「其正色邪？其远而无所至极邪」，两句邪均通耶）"),
 ("j8下_72",0,163):("yé","「其远而无所至极邪」同上，邪通「耶」表疑问，读 yé"),
 ("j8下_76",2,46):("yé","「其真无马邪」邪通「耶」，表反问「吗」，读 yé（统编《马说》注释「邪(yé)通耶，表疑问」；搜狗/百度通假字表、武汉教育云注音 yé）"),
},
"蕃": {
 ("h选下_65",1,58):("fán","「早实以蕃」蕃=多，读 fán（统编选必下《种树郭橐驼传》注释「早实以蕃 fán：结果实早且多，蕃，多」；百度百科同）"),
 ("h选下_65",2,125):("fán","「非有能早而蕃之也」蕃为形容词使动「使……多」，仍读 fán（教案注释「早而蕃 fán，使动，使结实早而且多」）"),
 ("h选下_65",3,136):("fán","「又何以蕃吾生而安吾性耶」蕃为使动「使……繁衍」，读 fán（教案「蕃、安，这里都是形容词的使动用法」，音 fán）"),
},
"俟": {
 ("h必上_15",0,5):("qí","占位将被下方正确项替换",),  # 占位，下面覆盖
},
"宁": {
 ("j8下_81",0,16):("nìng","「纵我不往，子宁不嗣音」宁=岂、难道，读 nìng（统编八下《子衿》注释「宁(nìng)：岂，难道」；21世纪教育网统编课件同）"),
 ("j8下_81",1,16):("nìng","「纵我不往，子宁不来」同上，宁=岂、难道，读 nìng"),
},
"挑": {
 ("g3上_32",1,4):("tiǎo","「知有儿童挑促织」挑=用细长的东西拨弄，读 tiǎo（统编三上《夜书所见》课件「挑 tiǎo，用细长的东西拨弄」，多音字辨析明确此处 tiǎo）"),
 ("j8下_81",2,0):("tāo","「挑兮达兮」挑达=独自徘徊貌，挑读 tāo（统编八下《子衿》注释「挑(tāo)兮达(tà)兮」；统编教材答疑明确注 tāo，据《汉语大词典》）"),
},
"达": {
 ("j8下_81",2,2):("tà","「挑兮达兮」挑达=独自徘徊貌，达读 tà（统编八下《子衿》注释「挑(tāo)兮达(tà)兮，即挑达，独自徘徊的样子」；统编课件「nìng sì tāo tà」）"),
},
"龟": {
 ("h选上_40",0,89):("jūn","「宋人有善为不龟手之药者」龟通「皲」，皮肤受冻开裂，读 jūn（统编选必上《五石之瓠》注释「龟(jūn)：通作皲，皮肤受冻开裂」；香港教育局《逍遥游》「龜：通皸，普 jūn」）"),
 ("h选上_40",0,190):("jūn","「能不龟手一也」同上，龟通「皲」读 jūn"),
},
"冯": {
 ("h必上_13",0,97):("píng","「浩浩乎如冯虚御风」冯通「凭」，乘，读 píng（统编必修上《赤壁赋》注释「冯(píng)虚御风，冯通凭，乘」；越秀区图书馆、武汉教育云同）"),
},
"阿": {
 ("j9下_125",0,5):("ē","「阿房一炬」阿房宫之「阿」读 ē（统编九下《山坡羊·骊山怀古》课件「阿(ē)房(páng)一炬」，人教版历史课本注 ē páng gōng；阿房宫赋标题亦标 ē）"),
},
"偻": {
 ("h必上_14",2,114):("lǚ","「绛皓驳色，而皆若偻」偻=弯腰驼背貌，读 lǚ（统编必修上《登泰山记》「皆若偻(lǚ)」，古文之家据《辞源》《古代汉语词典》《王力古汉语字典》定 lǚ；lóu 仅用于「佝偻病」「偻㑩」）"),
 ("h选下_65",0,11):("lǚ","「病偻，隆然伏行」偻=脊背弯曲（伛偻病），读 lǚ（人教版《中国古代诗歌散文欣赏》《种树郭橐驼传》注「偻 lǚ，脊背弯曲」；360百科「只有 lǚ 和 lóu 两音，驼背义读 lǚ」）"),
},
}

# 修正占位：俟 实际应为 sì
FIX["俟"] = {
 ("h必上_15",0,5):("sì","「静女其姝，俟我于城隅」俟=等待，读 sì（统编必修上《静女》注释「俟(sì)：等待」；学习强国、21世纪教育网课件同；qí 仅用于复姓「万俟」）"),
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
        for (pid, li, i), (new, why) in rows.items():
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
