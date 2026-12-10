# -*- coding: utf-8 -*-
"""第 801–900 字逐字穷举校对（100 字 / 正文 193 处 + header 52 处）。

正文应改 10 处（9 字）：弹1、房1、晕1、杓1、矜1、缥1、缴1、谩2、翟1。
header 应改 0 处（14 字 / 52 处全部维持）。
依据见 AUDIT_CHAR_801-900_REVIEW.md。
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
"弹": {
 ("h选中_51",1,12):("tán","「李凭中国弹箜篌」弹=弹奏乐器，读 tán（百度教育题库「李凭中国弹箜篌的弹正确读音：tán，读 dàn 时表示弹丸、子弹」；古文源《李凭箜篌引》全文注音 tán；统编选必中《李凭箜篌引》教案「张高秋」张=弹奏）；现标 dàn 只用于弹丸义，不合此处"),
},
"房": {
 ("j9下_125",0,6):("páng","「骊山四顾，阿房一炬」阿房=ē páng，秦宫殿名，房通「旁」读 páng（统编九下《山坡羊·骊山怀古》教案「阿(ē)房(páng)一炬」「阿房(ē páng)」；古文源全文注音 ē páng；作业帮引《咬文嚼字》郝铭鉴、川师大宋子然「房是通假字，通旁，读 páng」）；现标 fáng 与 601–700 已改的「阿」ē 口径不一致，一并改"),
},
"晕": {
 ("pP_燕子",3,40):("yùn","「那小圆晕便一圈一圈地荡漾开去」晕=环状波纹/光圈，读 yùn（薛法根《燕子》课堂实录明确纠正「小圆晕(yùn)，念第四声」「月晕和小圆晕一样都念 yùn」；百度百科「圆晕 yuán yùn，环状波纹，出自《燕子》」；统编《燕子》课件「yùn【圆晕】」）；现标 yūn 只用于晕倒/晕头转向"),
},
"杓": {
 ("j7下_23",1,77):("sháo","「徐以杓酌油沥之」杓通「勺」，勺子，读 sháo（统编七下《卖油翁》注释「杓(sháo)：同『勺』」；香港教育局《賣油翁》注「杓：通『勺』，普[sháo]」；武汉教育云、安陆教育「杓(sháo)：同勺，勺子」）；现标 biāo 只用于北斗柄星名（如「玉衡杓建」），不合此处"),
},
"矜": {
 ("j8下_75",0,51):("guān","「矜、寡、孤、独、废疾者皆有所养」矜通「鳏」，老而无妻，读 guān（统编八下《大道之行也》教材注「矜(guān)、寡、孤、独」，通假字「矜同鳏」；内蒙古智慧教育平台示范教案「矜(ɡuān)」；武汉教育云「矜通鳏，音 guān」）；现标 jīn 只用于自矜/矜持"),
},
"缥": {
 ("j8上_43",1,2):("piǎo","「水皆缥碧，千丈见底」缥=淡青色丝帛，此处形容水色青白，读 piǎo（统编八上《与朱元思书》示范教案「缥(piǎo)碧」；香港教育局《與宋元思書》注「縹：淡青色，漢[piǎo]」；《说文》「缥，帛青白色也」）；现标 piāo 只用于「缥缈」，此处非缥缈义"),
},
"缴": {
 ("h选中_47",5,149):("zhuó","「武能网纺缴，檠弓弩」缴=系在箭上的丝绳，读 zhuó（统编选必中《苏武传》教案「缴 zhuó：系在箭上的丝绳」；学习强国《苏武传》注「纺缴(zhuó酌)：纺出箭尾所系的丝绳」；课件「武能网纺缴(zhuó)」）；现标 jiǎo 只用于缴纳/缴获"),
},
"谩": {
 ("j8上_58",1,10):("màn","「学诗谩有惊人句」谩通「漫」，空、徒然，读 màn（统编八上《渔家傲》课件「谩(màn)，同『漫』，空、徒然」「谩读 màn」；香港教育局《漁家傲》注「謾：徒用、空負，[màn]」；古汉语词典「谩 màn 通漫，空、徒」）；现标 mán 只用于欺骗/诋毁义"),
 ("h必下_33",1,27):("màn","「千古凭高对此，谩嗟荣辱」谩嗟=màn jiē，空叹，读 màn（统编必修下《桂枝香·金陵怀古》课件「谩(màn)嗟(jiē)荣辱」；百度百科「谩嗟 màn jiē，謾通漫，空叹」，明确引统编课件注音）；现标 mán 不合"),
},
"翟": {
 ("h选中_48",1,201):("zhái","「陈轸、召滑、楼缓、翟景、苏厉、乐毅之徒」翟景=战国魏国谋士，姓翟读 zhái（统编选必中《过秦论》教学设计「翟景之『翟』读 zhái，凡姓皆如此读；墨翟之『翟』读 dí（名）」；武汉教育云《过秦论》「翟景读 zhái，凡姓读此」）；同篇「墨翟」读 dí 维持，姓/名分流"),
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
