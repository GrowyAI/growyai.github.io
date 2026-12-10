# -*- coding: utf-8 -*-
"""第 501–600 字逐字穷举校对（100 字 / 正文 442 处 + header 43 处）。

正文应改 21 处：氓2、溅2、的1、笼3、藉2、载2、遗2、斗1、朴1、泊2、啊2、场1。
header 应改 1 处：标题《氓》máng→méng。
依据见 AUDIT_CHAR_501-600_REVIEW.md。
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
"氓": {
 ("h选中_48",3,22):("méng","「氓隶之人」氓=庶民、平民，读 méng（汉典「氓隶：充当隶役的平民」；统编《氓》课件明确「氓(méng)隶之人」，今义流氓才读 máng）"),
 ("h选下_54",0,0):("méng","《诗经·卫风·氓》／「氓之蚩蚩」氓=男子、平民，读 méng（教育部教育云字典「古代称庶民为氓」；统编选必下课件「氓:méng」，流氓义才读 máng）"),
},
"溅": {
 ("j7下_22",2,51):("jiān","「黄河流水鸣溅溅」溅溅=水流声，读 jiān jiān（统编《木兰诗》书下注释「溅(jiān)溅，水流声」；武汉教育云全文注音 jiān jiān）"),
 ("j7下_22",2,52):("jiān","同上，「鸣溅溅」第二字同读 jiān（普通动词「飞溅」才读 jiàn）"),
},
"的": {
 ("j9下_117",1,2):("dì","「马作的卢飞快」的卢=刘备坐骑名，读 dì lú（人民日报客户端《名师讲堂》：统编教材 2019 年第 2 次印刷起改注 dì；《大辞海》亦标 dì lú）"),
},
"笼": {
 ("g2上_19",1,5):("lǒng","「天似穹庐，笼盖四野」笼=笼罩、遮盖，读 lǒng（统编《敕勒歌》教学设计「笼读 lǒng 表示笼罩」；武汉教育云拼音版 lǒng gài）"),
 ("j7下_36",0,1):("lǒng","「烟笼寒水月笼沙」笼=笼罩，读 lǒng（汉典/百度百科明列此例在 lǒng 义项；现标 lóng 为竹笼名词义）"),
 ("j7下_36",0,5):("lǒng","同上，第二处「月笼沙」亦为笼罩义，读 lǒng"),
},
"藉": {
 ("j9上_97",2,87):("jiè","「藉第令毋斩」藉=假使、即使，读 jiè（《中学古汉语常用字典》「藉弟令 jiè dì lìng，即使」；汉典「藉 jiè 假设、假使」明引此句）"),
 ("h必下_25",2,135):("jiè","「藉寇兵而赍盗粮」藉=借给，读 jiè（教育部重编国语辞典「藉寇兵」jiè；中学古汉语字典「借给，借予」明引《谏逐客书》此句）"),
},
"载": {
 ("j8上_45",1,11):("zǎi","「白云千载空悠悠」载=年，读 zǎi（汉典「千载 qiān zǎi」；载表年/记录读 zǎi，装载/又读 zài）"),
 ("h选中_53",3,9):("zǎi","「千载谁堪伯仲间」同上，载=年，读 zǎi（汉典千载 qiān zǎi 并引陆游此句）"),
},
"遗": {
 ("j8上_59",1,8):("wèi","「将以遗所思」遗=赠送，读 wèi（统编八上《庭中有奇树》课件「遗读作 wèi，赠送」）"),
 ("h必上_16",1,3):("wèi","「采之欲遗谁」遗=赠予，读 wèi（统编《涉江采芙蓉》教材注释「遗(wèi)：赠」；古诗文网同）"),
},
"斗": {
 ("j9上_92",0,4):("dǒu","「金樽清酒斗十千」斗=酒器/量词，读 dǒu（汉典「斗 dǒu 盛酒器」明引李白此句；北京晚报「本义念 dǒu，指舀酒的勺子」）"),
},
"朴": {
 ("j7下_29",2,11):("pǔ","「衣冠简朴古风存」朴=朴实、不加修饰，读 pǔ（人民日报客户端：朴 piáo 仅朝鲜族姓氏；统编《游山西村》注音 jiǎn pǔ）"),
},
"泊": {
 ("g2下_25",1,9):("bó","「门泊东吴万里船」泊=停船靠岸，读 bó（诗词乐《绝句》拼音版 mén bó；泊表湖泊才读 pō）"),
 ("g6上_98",0,2):("bó","「移舟泊烟渚」泊=停船靠岸，读 bó（统编六上导学案「泊(bó)：停泊，多音字泊(pō)湖泊」；拼音版 yí zhōu bó yān zhǔ）"),
},
"啊": {
 ("jP_我的叔叔于勒",33,22):("à","「啊！啊！原来如此」叹词表示醒悟，读 à（汉典「啊 à 表示醒悟：啊，原来是他」；中国侨网「啊，原来是这么回事」读 à）"),
 ("jP_我的叔叔于勒",33,24):("à","同上，连续两个「啊！」均为醒悟叹词，读 à；句末助词才读轻声 a"),
},
"场": {
 ("g6上_109",2,3):("cháng","「开轩面场圃」场=打谷场，读 cháng（统编《过故人庄》注释「场(cháng)：打谷场」；汉典「场圃 cháng pǔ」并引此句）"),
},
}

# header：(id, field, i) -> (new, why)
HFIX = {
"氓": {
 ("h选下_54","title",0):("méng","《氓》为《诗经·卫风》篇名，氓=平民/男子，读 méng（教育部教育云字典、统编选必下课件「氓:méng」）；流氓义 máng 不适用"),
},
}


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
