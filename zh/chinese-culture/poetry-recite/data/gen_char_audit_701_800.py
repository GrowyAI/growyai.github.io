# -*- coding: utf-8 -*-
"""第 701–800 字逐字穷举校对（100 字 / 正文 258 处 + header 42 处）。

正文应改 11 处（7 字）：盛1、肚2、佛1、劲2、勒2、嗛2、媵1。
连带修正《阿房宫赋》「妃嫔媵嫱」整体错位 3 处（妃/嫔/嫱，非本批字）。
header 应改 2 处：勒2（敕勒歌、我的叔叔于勒）。
依据见 AUDIT_CHAR_701-800_REVIEW.md。

FIX 值三元组 (new, why, actual_ch) 时，actual_ch 为该位置真实字，
用于「媵」文件内连带修正错位片段（妃/嫔/嫱）。两元组时 actual_ch = key。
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

# 正文：(id, li, i) -> (new, why[, actual_ch])
FIX = {
"盛": {
 ("g4下_68",0,23):("chéng","「夏月则练囊盛数十萤火以照书」盛=把东西放进容器，读 chéng（人教社《小学语文》教学文章明确「盛(chéng)为把东西放在容器里义，盛(shèng)为兴盛繁盛义」；统编四下《囊萤夜读》课件「盛 chéng」）"),
},
"肚": {
 ("hP_阿Q正传节选",48,194):("dù","「一见他，一定在肚子里暗暗的咒骂」肚=腹部，读 dù（汉典「肚 dù：腹部、人的肠胃部分，如肚子；dǔ 仅指供食用的动物胃，如猪肚」；此处为腹部义）"),
 ("hP_阿Q正传节选",51,15):("dù","「阿Q历来本只在肚子里骂」同上，肚=腹部，读 dù"),
},
"佛": {
 ("h必上_9",1,38):("bì","「可堪回首，佛狸祠下」佛狸=bì lí，北魏太武帝拓跋焘小名，读 bì（统编必修下《永遇乐·京口北固亭怀古》教材注「佛(bì)狸祠」；内蒙古智慧教育平台、百度百科「佛狸祠[bì lí cí]」、胡三省注「佛读如弼」）"),
},
"劲": {
 ("g6下_115",1,6):("jìng","「千磨万击还坚劲」坚劲=坚定强劲，劲读 jìng（安徽师大《文言文教学中的读音问题》「郑燮《竹石》千磨万击还坚劲，教材注 jìng」；武汉教育云「坚劲的劲读 jìng」）"),
 ("j8上_61",1,10):("jìng","「风声一何盛，松枝一何劲」劲=坚强有力，读 jìng（统编八上《赠从弟·其二》课件「劲 jìng，坚强有力」，与「盛 shèng」同押 ng 韵）"),
},
"勒": {
 ("g2上_19",0,1):("lè","「敕勒川，阴山下」敕勒=chì lè，古代北方民族名，勒读 lè（统编二上《敕勒歌》备课「勒读 lè」；汉典「敕勒 chì lè」；北朝民歌）"),
 ("j9下_115",1,11):("lè","「燕然未勒归无计」勒=刻石记功，读 lè（范仲淹《渔家傲·秋思》「勒」为勒石记功义，读 lè；lēi 仅用于「勒紧」）"),
},
"嗛": {
 ("j7上_10",1,157):("xián","「变作一只大海鹤，钻上云霄来嗛」嗛=鸟以喙啄物，读 xián（统编七上《小圣施威降大圣》课文全解注「嗛(xián)：鸟以喙啄物」；汉典「嗛 xián 同衔，用嘴含/叼」）；现标 qiǎn 仅用于「猴鼠颊囊」义，不合此处"),
 ("j7上_10",1,432):("xián","「二郎因嗛他不着」同上，嗛=鸟以喙啄，读 xián"),
},
"媵": {
 ("h必下_30",1,0):("fēi","「妃嫔媵嫱」妃=fēi，君王配偶，读 fēi（统编必修下《阿房宫赋》注「妃、嫔(pín)、媵(yìng)、嫱(qiáng)」；原文四字拼音整体错位一位，妃位误标 pín，连带修正）","妃"),
 ("h必下_30",1,1):("pín","「妃嫔媵嫱」嫔=pín，宫廷女官，读 pín（统编必修下《阿房宫赋》注「嫔(pín)」；错位修正：嫔位误标 yìng）","嫔"),
 ("h必下_30",1,2):("yìng","「妃嫔媵嫱」媵=yìng，陪嫁侍女，读 yìng（统编必修下《阿房宫赋》注「媵(yìng)嫱(qiáng)」；香港教育局《阿房宫赋》「媵 漢[yìng]」；错位修正：媵位误标 qiáng）",),
 ("h必下_30",1,3):("qiáng","「妃嫔媵嫱」嫱=qiáng，宫廷女官，读 qiáng（统编必修下《阿房宫赋》注「嫱(qiáng)」；错位修正：嫱位原为空）","嫱"),
},
}

# header：(id, field, i) -> (new, why)
HFIX = {
"勒": {
 ("g2上_19","title",1):("lè","《敕勒歌》标题「敕勒」chì lè，民族名，勒读 lè（统编二上《敕勒歌》备课「敕读 chì，勒读 lè，都是第四声」）"),
 ("jP_我的叔叔于勒","title",5):("lè","《我的叔叔于勒》人名「于勒」音译，勒读 lè（统编九上《我的叔叔于勒》同步练习注音「于勒(lè)」；汉语言文学网「于勒 yú lè」）"),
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
        for (pid, li, i), spec in rows.items():
            new, why = spec[0], spec[1]
            actual_ch = spec[2] if len(spec) == 3 else ch
            p = BY_ID[pid]
            line = p["lines"][li]
            assert line["text"][i] == actual_ch, (pid, li, i, actual_ch, line["text"][i])
            old = line["pinyin"][i]
            assert old != new, (pid, li, i, "old==new")
            dec.append({"corpus": CORPUS_OF[pid], "id": pid, "li": li, "i": i,
                        "ch": actual_ch, "old": old, "new": new,
                        "ctx": ctx_of(pid, li, i), "why": why})
        path = HERE / ("AUDIT_CHAR_%s_decisions.json" % ch)
        path.write_text(json.dumps(dec, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print("正文", ch, len(dec), "处 ->", path.name)
        total += len(dec)
    print("正文应改合计", total, "（含连带错位修正 3 处）")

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
