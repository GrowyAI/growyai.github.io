# -*- coding: utf-8 -*-
"""第 301–400 字逐字穷举校对（100 字 / 正文 831 处 + header 131 处）。

正文应改：薄9、转1、傍1、著2、累2、抢2、分1、卜8 = 26 处。
header 应改：传3（苏武传/伶官传序/郭橐驼传 chuán→zhuàn）。
存疑项均联网核实，依据见 AUDIT_CHAR_301-400_REVIEW.md。
header 决策写 AUDIT_HEADER_<字>_decisions.json，由 apply_header_decisions.py 应用。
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
for c, fn in FILES.items():
    for p in json.loads((HERE / fn).read_text(encoding="utf-8")):
        CORPUS_OF[p["id"]] = c

# 正文：(id, li, i) -> (new, why)
FIX = {
"薄": {
 ("j9上_100",2,14):("bó","「锦衾薄」薄=厚度小（书面语），读 bó；统编九下《白雪歌》教案/课件明标「锦衾(qīn)薄(bó)」"),
 ("j9上_105",2,6):("bó","「汉文有道恩犹薄」薄=恩情淡薄（书面抽象义），读 bó；báo 用于口语具体厚度（薄饼），不合"),
 ("h必上_1",0,5):("bó","「薄言采之」薄言=发语词，读 bó yán（统编必修上《芣苢》教案明标 bó，多个课件一致）"),
 ("h必上_1",0,15):("bó","「薄言有之」同上，薄言 bó yán"),
 ("h必上_1",1,5):("bó","「薄言掇之」同上"),
 ("h必上_1",1,15):("bó","「薄言捋之」同上"),
 ("h必上_1",2,5):("bó","「薄言袺之」同上"),
 ("h必上_1",2,15):("bó","「薄言襭之」同上"),
 ("h选下_70",0,4):("bó","「世味年来薄似纱」薄=淡薄，读 bó（统编选必下《临安春雨初霁》课件明标「薄似纱 bó」）"),
},
"转": {
 ("j8上_43",2,53):("zhuàn","「蝉则千转不穷」转通「啭」，鸟鸣，读 zhuàn（统编八上《与朱元思书》教材注释「千转(zhuàn)：转同啭，鸟鸣，这里指蝉鸣」）"),
},
"傍": {
 ("h选下_56",32,10):("páng","「合葬华山傍」傍通「旁」，旁边，读 páng（古汉语常用字字典/汉典「傍 páng 通旁」明例即此句；课件标华山傍(páng)）"),
},
"著": {
 ("h选下_56",9,12):("zhuó","「著我绣夹裙」著=穿（通「着」），读 zhuó（安徽师大《文言文教学中的读音问题》明列；教育部异体字字典「著 zhuó 穿、戴」引此句）"),
 ("h选下_56",9,43):("zhuó","「耳著明月珰」著=戴（通「着」），读 zhuó（同上论文「耳著(zhuó)：耳朵上戴着」）"),
},
"累": {
 ("h选上_39",3,50):("lěi","「起于累土」累=堆积，读 lěi（汉典/教育百科「九层之台起于累(lěi)土」；现标 lèi 为疲劳义，不合）"),
 ("h选中_46",7,159):("lěi","「累世而不见者」累世=历代、连续多代，读 lěi（汉典「累世 lěi shì」；现标 lèi 不合）"),
},
"抢": {
 ("j9下_113",2,91):("qiāng","「以头抢地尔」抢=碰撞、撞，读 qiāng（统编九下《唐雎不辱使命》注释；汉典「以头抢地」列 qiāng；安徽师大论文明列）"),
 ("h必下_27",5,41):("qiāng","「抢呼欲绝」抢=撞（头撞地口呼天），读 qiāng（成语词典明标 qiāng hū yù jué；安徽师大论文引《促织》此句）"),
},
"分": {
 ("j8下_75",0,69):("fèn","「男有分」分=职分、职业，读 fèn（统编八下《大道之行也》教材注释「男有分(fèn)」，多版教案一致）"),
},
"卜": {
 ("j9上_97",1,222):("bǔ","「乃行卜」卜=占卜，读 bǔ（汉典/字典「卜 bǔ 占卜」；bo 仅用于「萝卜」）"),
 ("j9上_97",1,224):("bǔ","「卜者知其指意」卜者=占卜的人，读 bǔ zhě"),
 ("j9上_97",1,246):("bǔ","「足下卜之鬼乎」卜=占卜、推测，读 bǔ"),
 ("h必下_24",6,203):("bǔ","「卜儿哭上科」卜儿=元曲中老妇角色，读 bǔ ér（百度百科/教育部国语辞典/萌典均标 bǔ ér；bo 仅萝卜）"),
 ("h必下_24",6,284):("bǔ","「卜儿云」同上，卜儿 bǔ ér"),
 ("h必下_24",8,51):("bǔ","「卜儿哭科」同上"),
 ("h必下_27",2,12):("bǔ","「能以神卜」卜=占卜，读 bǔ"),
 ("h选下_54",1,31):("bǔ","「尔卜尔筮」卜=占卜，读 bǔ（《氓》「尔卜尔筮」；汉典明例）"),
},
}

# header：(id, field, i) -> (new, why)
HFIX = {
"传": {
 ("h选中_47","title",2):("zhuàn","《苏武传》传=传记（史书列传体裁），读 zhuàn；同批《屈原列传》《阿Q正传》标题均已标 zhuàn，此处 chuán 不一致"),
 ("h选中_49","title",5):("zhuàn","《五代史伶官传序》传=伶官传记，读 zhuàn（汉典「传记 zhuàn」；篇名即《新五代史·伶官传》之序）"),
 ("h选下_65","title",5):("zhuàn","《种树郭橐驼传》传=传记文体的名篇，读 zhuàn（柳宗元传记；汉典「传 zhuàn 记载某人生平的文字」）"),
},
}


def ctx_of(pid, li, i):
    p = next(x for x in CORPUS_ITEMS if x["id"] == pid)
    t = p["lines"][li]["text"]
    return t[max(0, i - 8):min(len(t), i + 9)]


CORPUS_ITEMS = []
for fn in FILES.values():
    CORPUS_ITEMS.extend(json.loads((HERE / fn).read_text(encoding="utf-8")))
BY_ID = {p["id"]: p for p in CORPUS_ITEMS}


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

    for ch, rows in HFIX.items():
        dec = []
        for (pid, fld, i), (new, why) in rows.items():
            p = BY_ID[pid]
            txt = p[fld]
            old = p[fld + "Pinyin"][i]
            assert txt[i] == ch, (pid, fld, i, ch, txt[i])
            assert old != new, (pid, fld, i, "old==new")
            dec.append({"corpus": CORPUS_OF[pid], "id": pid, "field": fld,
                        "i": i, "ch": ch, "old": old, "new": new,
                        "ctx": txt, "why": why})
        path = HERE / ("AUDIT_HEADER_%s_decisions.json" % ch)
        path.write_text(json.dumps(dec, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print("header", ch, len(dec), "处 ->", path.name)
        total += len(dec)
    print("应改合计", total)


if __name__ == "__main__":
    main()
