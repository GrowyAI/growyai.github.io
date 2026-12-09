# -*- coding: utf-8 -*-
"""第16-20字（将/相/发/当/几）逐字穷举校对：生成 decisions.json + 审校稿。

判定为人工逐条语义判定。脚本只负责：
1. 从当前语料读取每条 old 拼音并校验与预期一致；
2. 生成 AUDIT_CHAR_<字>_decisions.json（供 apply_char_decisions.py 幂等应用）；
3. 生成 AUDIT_CHAR_16-20_REVIEW.md 审校稿。
"""
import json
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
FILES = {
    "小学必背": "poems.json", "小学经典": "poems_primary_prose.json",
    "初中必背": "poems_junior.json", "初中经典": "poems_junior_prose.json",
    "高中必背": "poems_senior.json", "高中经典": "poems_senior_prose.json",
}

# (id, li, i) -> (new, why)
FIX = {
"将": {
 ("j7上_4",0,81):("jiàng","「左将军王凝之」官名，读 jiàng"),
 ("j7上_10",0,115):("jiàng","「二将军」称谓，读 jiàng"),
 ("j7上_10",3,16):("jiàng","「二将军」称谓，读 jiàng"),
 ("j7下_22",3,24):("jiàng","「将军百战死」将领，读 jiàng"),
 ("j8上_53",0,20):("jiàng","「为将军」将领，读 jiàng"),
 ("j8上_53",0,33):("jiàng","「为将军」将领，读 jiàng"),
 ("j8上_53",0,47):("jiàng","「为将军」将领，读 jiàng"),
 ("j8上_53",1,17):("jiàng","「将以下骑送迎」将领，统编教材注 jiàng（联网核实）"),
 ("j8上_53",1,76):("jiàng","「将军令」将领，读 jiàng"),
 ("j8上_53",1,84):("jiàng","「闻将军令」将领，读 jiàng"),
 ("j8上_53",1,118):("jiàng","「诏将军」将领，读 jiàng"),
 ("j8上_53",1,150):("jiàng","「将军约」将领，读 jiàng"),
 ("j8上_53",1,175):("jiàng","「将军亚夫」将领，读 jiàng"),
 ("j8上_53",1,219):("jiàng","「劳将军」将领，读 jiàng"),
 ("j8上_53",2,20):("jiàng","「此真将军矣」将领，读 jiàng"),
 ("j8上_53",2,39):("jiàng","「其将固可袭而虏」将领，读 jiàng"),
 ("j9上_97",1,162):("jiàng","「项燕为楚将」将领，读 jiàng"),
 ("j9上_97",2,176):("jiàng","「自立为将军」将领，读 jiàng"),
 ("j9上_97",2,307):("jiàng","「将军身被坚执锐」将领，读 jiàng"),
 ("j9上_98",3,0):("jiàng","「将军向宠」将领，读 jiàng"),
 ("j9上_100",3,0):("jiàng","「将军角弓不得控」将领，读 jiàng"),
 ("j9下_115",1,28):("jiàng","「将军白发征夫泪」将领，读 jiàng"),
 ("h必下_23",1,364):("jiàng","「待将军」将领，读 jiàng"),
 ("h必下_23",1,370):("jiàng","「遣将守关」将领，读 jiàng"),
 ("h必下_23",1,389):("jiàng","「望将军至」将领，读 jiàng"),
 ("h必下_23",2,23):("jiàng","「与将军戮力」将领，读 jiàng"),
 ("h必下_23",2,31):("jiàng","「将军战河北」将领，读 jiàng"),
 ("h必下_23",2,56):("jiàng","「见将军于此」将领，读 jiàng"),
 ("h必下_23",2,70):("jiàng","「令将军与臣有郤」将领，读 jiàng"),
 ("h必下_23",3,289):("jiàng","「与诸将约」将领，读 jiàng"),
 ("h必下_23",3,341):("jiàng","「遣将守关」将领，读 jiàng"),
 ("h必下_23",5,56):("jiàng","「大将军足下」将领，读 jiàng"),
 ("h选上_40",0,167):("jiàng","「吴王使之将」统率，读 jiàng"),
 ("h选中_46",3,154):("jiàng","「楚将屈匄」将领，读 jiàng"),
 ("h选中_46",5,15):("jiàng","「杀其将唐眜」将领，读 jiàng"),
 ("h选中_47",0,123):("jiàng","「中郎将」官名，读 jiàng"),
 ("h选中_47",0,152):("jiàng","「副中郎将张胜」官名，读 jiàng"),
 ("h选中_47",1,55):("jiàng","「卫律所将降者」统率，读 jiàng"),
 ("h选中_47",6,355):("jiàng","「位列将」将领，读 jiàng"),
 ("h选中_48",3,80):("jiàng","「将数百之众」统率，读 jiàng"),
 ("h选中_50",1,9):("jiàng","「汉将辞家」将领，读 jiàng"),
 ("h选中_50",14,14):("jiàng","「李将军」将领，读 jiàng"),
 ("hP_茶馆节选",197,11):("jiàng","象棋术语「将！」，读 jiàng"),
 ("jP_背影",5,337):("jiāng","「将橘子放在车上」介词「把」，统编教材注 jiāng（联网核实）"),
 ("h必下_28",0,96):("jiāng","「将崇极天之峻」副词将要，读 jiāng"),
 ("hP_林教头风雪山神庙",9,352):("jiāng","「将那条絮被放开」介词「把」，统编教材注 jiāng（联网核实）"),
 ("hP_林教头风雪山神庙",11,516):("jiāng","「将葫芦里冷酒都吃尽」介词「把」，统编教材注 jiāng（联网核实）"),
 ("h选下_54",0,40):("qiāng","「将子无怒」愿、请，统编教材注 qiāng（联网核实）"),
},
"相": {
 ("jP_藤野先生",38,15):("xiàng","「没有照过相」相片，读 xiàng"),
 ("jP_社戏",23,59):("xiàng","「罗汉豆正旺相」旺盛，读 xiàng"),
 ("h必下_19",7,29):("xiàng","「愿为小相焉」傧相/司仪，读 xiàng"),
 ("h必下_23",0,93):("xiàng","「使子婴为相」丞相，读 xiàng"),
 ("h选下_55",26,1):("xiàng","「悔相道之不察兮」观察，读 xiàng"),
 ("h选下_56",3,17):("xiàng","「儿已薄禄相」福相，读 xiàng"),
 ("hP_装在套子里的人",33,25):("xiàng","「滑稽的脸相」相貌，读 xiàng"),
 ("hP_装在套子里的人",37,48):("xiàng","「忧郁和谦虚的脸相」相貌，读 xiàng"),
 ("hP_茶馆节选",10,30):("xiàng","「先给您相相面」动词看相，读 xiàng"),
 ("hP_茶馆节选",11,98):("xiàng","「这是我的相法」看相之法，读 xiàng"),
 ("j7上_10",4,260):("xiāng","「对面相还」互相还击，读 xiāng"),
 ("h选下_62",1,172):("xiāng","「吾从板外相为应答」偏指副词，读 xiāng"),
},
"发": {
 ("jP_金色花",3,7):("fà","「湿发披在两肩」头发，读 fà"),
 ("h必下_27",2,102):("fà","「无毫发爽」毫发（毛发），读 fà"),
 ("h选中_46",9,8):("fà","「被发行吟泽畔」披散头发，读 fà"),
 ("h选中_49",2,94):("fà","「誓天断发」断发，读 fà"),
 ("hP_祝福",107,158):("fà","「头发也花白起来了」头发，读 fà"),
},
"当": {
 ("jP_社戏",3,68):("dāng","「当时我并不想到」正当那时，读 dāng"),
 ("h选下_61",3,107):("dāng","「生当陨首，死当结草」应当，读 dāng"),
 ("hP_拿来主义",5,66):("dāng","「不当众摔在毛厕里」当众，读 dāng"),
 ("hP_林教头风雪山神庙",4,51):("dāng","「当晚无事」当晚，读 dāng"),
 ("hP_祝福",33,102):("dāng","「死了当家人」当家，读 dāng"),
 ("hP_祝福",69,82):("dāng","「当她初到的时候」正当，读 dāng"),
 ("hP_茶馆节选",19,9):("dāng","「当差不当差」当差，读 dāng"),
 ("g5下_87",0,12):("dàng","「彩丝穿取当银钲」当作，读 dàng"),
 ("j7上_7",4,12):("dàng","「捷报飞来当纸钱」当作，读 dàng"),
 ("h必下_24",8,40):("dàng","「只当把你亡化的孩儿荐」当作，读 dàng"),
 ("h选中_46",4,45):("dàng","「以一仪而当汉中地」抵偿，读 dàng"),
 ("h选中_47",0,68):("dàng","「汉亦留之以相当」抵押，统编教材注 dàng（联网核实）"),
 ("h选下_65",0,45):("dàng","「名我固当」恰当，统编教材注 dàng（联网核实）"),
 ("hP_林教头风雪山神庙",8,166):("dàng","「权当接风」当作，读 dàng"),
 ("hP_变形记节选",20,29):("dàng","「把我们当傻瓜吧」当作，读 dàng"),
 ("hP_祝福",99,10):("dàng","「及早抵当」抵当，读 dàng"),
 ("h必下_31",2,199):("tǎng","「当与秦相较」通「倘」，统编教材注 tǎng（联网核实）"),
},
"几": {
 ("h必上_14",1,195):("jī","「磴几不可登」几乎，统编教材注 jī（联网核实）"),
 ("h必下_27",2,46):("jī","「帘外设香几」小桌，读 jī"),
 ("h选下_62",3,28):("jī","「或凭几学书」靠几（小桌），读 jī"),
},
}

# 存疑（暂不改，需用户定夺）
DOUBT = {}

# 已联网核实并决定维持原标注的项（不进 decisions）
VERIFIED_KEEP = [
 "「吃草的当儿」（pP_白鹅 li5 i92）：国语辞典/维基词典均注 dāngr，本调 dāng，现值 dāng 正确，维持。",
 "「常于几成而败之」（h选上_39 li3 i98）：古诗文网标 jǐ、喜马拉雅/ReadTao 标 jī，两读并存；属旧选修隐藏篇目，维持现行 jǐ 不改。",
 "「吾从板外相为应答」（h选下_62 li1 i172）：偏义复词指「她」，多家注音 xiāng，判定改 xiāng 已列入。",
]

# 建立语料索引
corpus_of = {}
poem_idx = {}
for corpus, fn in FILES.items():
    arr = json.loads((HERE / fn).read_text(encoding="utf-8"))
    for p in arr:
        poem_idx[p["id"]] = p
        corpus_of[p["id"]] = corpus

# 审计卡索引（取 ctx / 字数）
cards = json.loads((HERE / "audit_by_char.json").read_text(encoding="utf-8"))
card_idx = {c["ch"]: c for c in cards}
ctx_idx = {(r["id"], r["li"], r["i"]): r["ctx"] for c in cards for r in c["rows"]}

# 生成 decisions
all_errors = []
lines = ["# 逐字穷举校对 · 第 16–20 字（将 / 相 / 发 / 当 / 几）", "",
         "方法：对当前语料中五字的全部出现处逐条人工语义判定；存疑项联网核实。",
         "本稿只列应改与存疑；「维持」项数量见表，不逐条列出。", ""]
summary = []
for ch, fixes in FIX.items():
    card = card_idx[ch]
    decisions = []
    for (pid, li, i), (new, why) in sorted(fixes.items()):
        p = poem_idx.get(pid)
        if not p:
            all_errors.append("缺篇 %s" % pid); continue
        line = p["lines"][li]
        cur_char = line["text"][i]
        old = line["pinyin"][i]
        if cur_char != ch:
            all_errors.append("%s li%d i%d 字不符 %s≠%s" % (pid, li, i, cur_char, ch)); continue
        if old == new:
            all_errors.append("%s li%d i%d 现值已是 %s" % (pid, li, i, new)); continue
        decisions.append({
            "corpus": corpus_of[pid], "id": pid, "li": li, "i": i, "ch": ch,
            "old": old, "new": new, "ctx": ctx_idx.get((pid, li, i), ""), "why": why,
        })
    out = HERE / ("AUDIT_CHAR_%s_decisions.json" % ch)
    out.write_text(json.dumps(decisions, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    n_doubt = len(DOUBT.get(ch, {}))
    summary.append((ch, card["n"], len(decisions), n_doubt, card["n"] - len(decisions) - n_doubt))

    lines += ["## 「%s」：%d 处，应改 %d，存疑 %d，维持 %d" %
              (ch, card["n"], len(decisions), n_doubt, card["n"]-len(decisions)-n_doubt), "",
              "| 篇目 | 位置 | 上下文 | 现→改 | 依据 |", "|---|---|---|---|---|"]
    for d in decisions:
        lines.append("| %s | li%d i%d | %s | %s→%s | %s |" %
                     (d["id"], d["li"], d["i"], d["ctx"], d["old"], d["new"], d["why"]))
    if n_doubt:
        lines += ["", "存疑（暂不改）：", "", "| 篇目 | 位置 | 上下文 | 现值 | 问题 |", "|---|---|---|---|---|"]
        for (pid, li, i), note in sorted(DOUBT[ch].items()):
            p = poem_idx[pid]; old = p["lines"][li]["pinyin"][i]
            lines.append("| %s | li%d i%d | %s | %s | %s |" %
                         (pid, li, i, ctx_idx.get((pid,li,i),""), old, note))
    lines.append("")

lines += ["## 已核实维持项", ""]
for v in VERIFIED_KEEP:
    lines.append("- " + v)
lines.append("")

lines += ["## 汇总", "", "| 字 | 出现处 | 应改 | 存疑 | 维持 |", "|---|---:|---:|---:|---:|"]
for ch, n, fix, doubt, keep in summary:
    lines.append("| %s | %d | %d | %d | %d |" % (ch, n, fix, doubt, keep))

out = HERE / "AUDIT_CHAR_16-20_REVIEW.md"
out.write_text("\n".join(lines) + "\n", encoding="utf-8")
if all_errors:
    print("错误:", *all_errors, sep="\n  ")
else:
    print("校验通过")
print("汇总:", summary)
print("已写", out)
