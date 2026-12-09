# -*- coding: utf-8 -*-
"""第41-50字逐字穷举校对：石/兴/里/解/朝/月/也/倒/亡/数。
存疑项均联网核实，依据见 AUDIT_CHAR_41-50_REVIEW.md。
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
FILES = {
    "小学必背": "poems.json", "小学经典": "poems_primary_prose.json",
    "初中必背": "poems_junior.json", "初中经典": "poems_junior_prose.json",
    "高中必背": "poems_senior.json", "高中经典": "poems_senior_prose.json",
}

# (id, li, i) -> (new, why)
FIX = {
"石": {},  # 79处全 shí；「五石之瓠」容量单位两读并存(shí/dàn)，现行教材多注dàn，但shí亦通，维持
"兴": {
 ("j8上_66",0,14):("xìng","「兴尽晚回舟」兴致义，读 xìng（统编八上教材词语积累明确：兴尽 xìng jìn，易误读 xīng）"),
},
"里": {},  # 72处全 lǐ，里程/里面/乡里，无「里」作量词异读
"解": {},  # 71处：70 jiě + 1 xiè（浑身解数 xiè 正确）；无 jiè（押解/解元）用法
"朝": {},  # 68处：35 zhāo（早晨）+ 33 cháo（朝廷/朝向），逐条核对无误
"月": {},  # 67处全 yuè
"也": {},  # 66处全 yě
"倒": {
 # ---- dào(误) → dǎo：倒下/倒塌/摔倒/倾倒/跌倒义 ----
 ("jP_回忆鲁迅先生节选",40,22):("dǎo","「也不倒在床上睡觉」躺倒义，读 dǎo"),
 ("jP_社戏",12,58):("dǎo","「石马倒在地下」倒下义，读 dǎo"),
 ("jP_回忆我的母亲",13,66):("dǎo","「没被困难吓倒」吓倒义，读 dǎo"),
 ("h必上_5",3,11):("dǎo","「对此欲倒东南倾」倾倒义，读 dǎo"),
 ("h必下_24",16,9):("dǎo","「正旦倒科」舞台倒地动作，读 dǎo"),
 ("hP_林教头风雪山神庙",11,43):("dǎo","「若不是倒了草厅」倒塌义，读 dǎo"),
 ("hP_林教头风雪山神庙",11,126):("dǎo","「先搠倒差拨」搠倒义，读 dǎo"),
 ("hP_林教头风雪山神庙",11,176):("dǎo","「又搠倒了」搠倒义，读 dǎo"),
 ("hP_变形记节选",23,275):("dǎo","「随即倒了下去」倒下义，读 dǎo"),
 ("hP_变形记节选",27,409):("dǎo","「立即倒了下去」倒下义，读 dǎo"),
 ("hP_变形记节选",27,696):("dǎo","「咖啡被碰倒了」碰倒义，读 dǎo"),
 # ---- dǎo(误) → dào：倒是/倒反/反倒（副词，表转折/出乎意料）----
 ("jP_阿长与山海经",20,4):("dào","「倒是没有什么的」倒是，读 dào"),
 ("jP_中国人失掉自信力了吗",3,27):("dào","「倒是一条新生路」倒是，读 dào"),
 ("jP_故乡",81,17):("dào","「干青豆倒是自家晒在那里的」倒是，读 dào"),
 ("h必下_24",6,345):("dào","「倒把他老子药死了」反倒义，读 dào"),
 ("hP_变形记节选",4,126):("dào","「这对我倒是大好事」倒是，读 dào"),
 ("hP_变形记节选",10,31):("dào","「他倒是轻易地成功了」倒是，读 dào"),
 ("hP_祝福",56,71):("dào","「婆婆倒是精明强干的女人」倒是，读 dào"),
 ("hP_祝福",65,115):("dào","「倒反来了狼」倒反，读 dào"),
 ("hP_阿Q正传节选",36,30):("dào","「自己倒反这样少」倒反，读 dào"),
 ("hP_茶馆节选",31,12):("dào","「这倒是个怪人」倒是，读 dào"),
},
"亡": {
 # 通「无」，读 wú
 ("j7上_12",0,11):("wú","「身亡所寄」通『无』，没有安身之处，读 wú（统编七上教材注音）"),
 ("j7上_12",1,23):("wú","「亡处亡气」通『无』，没有一处没有气，读 wú"),
 ("j7上_12",1,25):("wú","「亡处亡气」通『无』，读 wú"),
 ("j7上_12",5,17):("wú","「亡处亡块」通『无』，没有一处没有土块，读 wú"),
 ("j7上_12",5,19):("wú","「亡处亡块」通『无』，读 wú"),
 ("h选中_47",6,84):("wú","「空自苦亡人之地」通『无』，荒无人烟之地，读 wú（教材注释明确）"),
 ("h选中_47",6,295):("wú","「法令亡常」通『无』，没有定规，读 wú"),
 ("h选中_47",6,300):("wú","「大臣亡罪夷灭者」通『无』，无罪，读 wú"),
 ("h选中_47",6,341):("wú","「武父子亡功德」通『无』，没有功德，读 wú"),
 ("h选中_47",6,407):("wú","「亡所恨」通『无』，没有遗憾，读 wú"),
 ("h选上_41",2,74):("wú","「不孝不慈亡(有)」通『无』，读 wú（兼爱教材注：亡有 wú）"),
 ("h选上_41",2,107):("wú","「盗贼有亡」即『亡有』通『无』，读 wú"),
 ("h选上_41",2,163):("wú","「相攻国者有亡」即『亡有』通『无』，读 wú"),
},
"数": {
 # shuò：副词，屡次/多次
 ("j9上_97",1,124):("shuò","「扶苏以数谏故」屡次劝谏，读 shuò（教材明确）"),
 ("j9上_97",1,164):("shuò","「数有功」屡次立功，读 shuò"),
 ("j9上_97",2,19):("shuò","「广故数言欲亡」屡次说，读 shuò"),
 ("h选中_47",0,31):("shuò","「数通使相窥观」屡次互派使者，读 shuò（教材注音 shuò）"),
 ("h必下_23",2,155):("shuò","「范增数目项王」屡次使眼色，读 shuò"),
 # shǔ：动词，数数/计算/列举
 ("j8下_69",2,155):("shǔ","「珠可历历数也」逐个数得清，读 shǔ"),
 ("h必下_26",4,179):("shǔ","「不可数计」数不过来，读 shǔ"),
 ("jP_社戏",16,75):("shǔ","「亲自数过的」数筋斗，读 shǔ"),
 ("hP_故都的秋",2,148):("shǔ","「朝东细数着」细数，读 shǔ"),
 ("hP_荷塘月色",5,153):("shǔ","「要数树上的蝉声」数得上，读 shǔ"),
 ("jP_阿长与山海经",5,39):("shǔ","「自然要数除夕了」数得上，读 shǔ"),
},
}

# 已联网核实并决定维持原标注的项（不进 decisions）
VERIFIED_KEEP = [
 "「五石之瓠」（h选上_40 li0 i24/i218）：『石』为容量单位，shí/dàn 两读并存，香港教育局与百度百科均两读并列，现行教材多注 dàn；当前 shí 亦通，维持不改。",
 "「一食或尽粟一石」（j8下_76 li1 i12）：统编教材编写组官方答疑明确读 shí（非 dàn），维持。",
 "「死而不亡者寿」（h选上_39 li2 i42）：『亡』为消亡/不朽义，读 wáng，非通『无』，维持。",
 "「河曲智叟亡以应」（j8上_52 li2 i124）：通『无』读 wú，当前已正确，维持（仅『应』字另案改 yìng）。",
 "「最喜小儿亡赖」（g4下_64 li1 i18）：『亡赖』即『无赖』（顽皮），读 wú，当前已正确，维持。",
 "「解数」（hP_变形记节选 li22 i300）：『浑身解数』读 xiè，当前已正确，维持。",
 "「倒影」（j8上_40）、「倒挂」（h选下_57 li14 i10）、「倒退」（人民报）：均读 dào，维持。",
 "「倒是/倒也/反倒/倒不如」（dào 组多处）：表转折/出乎意料的副词，读 dào，维持。",
 "「跌倒/打倒/倒霉/潦倒/颠倒/压倒/晕倒/放倒」（dǎo 组多处）：倒下义，读 dǎo，维持。",
 "「数日/数月/数十/数万人/无数/胜负之数/分数/礼数/数据/解数」：名词或数量义，读 shù，维持。",
 "「朝服衣冠/朝闻道/朝辞白帝」（zhāo 组）：早晨义读 zhāo；「朝廷/朝向」（cháo 组）：朝廷与朝向义读 cháo，逐条核对全对。",
]

poem_idx, corpus_of = {}, {}
for corpus, fn in FILES.items():
    for p in json.loads((HERE / fn).read_text(encoding="utf-8")):
        poem_idx[p["id"]] = p
        corpus_of[p["id"]] = corpus

cards = json.loads((HERE / "audit_by_char.json").read_text(encoding="utf-8"))
card_idx = {c["ch"]: c for c in cards}
ctx_idx = {(r["id"], r["li"], r["i"]): r["ctx"] for c in cards for r in c["rows"]}

all_errors, summary = [], []
lines = ["# 逐字穷举校对 · 第 41–50 字（石 / 兴 / 里 / 解 / 朝 / 月 / 也 / 倒 / 亡 / 数）", "",
         "方法：对当前语料中十字的全部出现处逐条人工语义判定；存疑项联网核实。",
         "本稿只列应改；「维持」项数量见表，关键维持项列于文末。", ""]
for ch, fixes in FIX.items():
    card = card_idx[ch]
    decisions = []
    for (pid, li, i), (new, why) in sorted(fixes.items()):
        p = poem_idx.get(pid)
        if not p:
            all_errors.append("缺篇 %s" % pid); continue
        line = p["lines"][li]
        if line["text"][i] != ch:
            all_errors.append("%s li%d i%d 字不符 %s≠%s" % (pid, li, i, line["text"][i], ch)); continue
        old = line["pinyin"][i]
        if old == new:
            all_errors.append("%s li%d i%d 现值已是 %s" % (pid, li, i, new)); continue
        decisions.append({
            "corpus": corpus_of[pid], "id": pid, "li": li, "i": i, "ch": ch,
            "old": old, "new": new, "ctx": ctx_idx.get((pid, li, i), ""), "why": why,
        })
    (HERE / ("AUDIT_CHAR_%s_decisions.json" % ch)).write_text(
        json.dumps(decisions, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    summary.append((ch, card["n"], len(decisions), card["n"] - len(decisions)))
    lines += ["## 「%s」：%d 处，应改 %d，维持 %d" % (ch, card["n"], len(decisions), card["n"]-len(decisions)), "",
              "| 篇目 | 位置 | 上下文 | 现→改 | 依据 |", "|---|---|---|---|---|"]
    for d in decisions:
        lines.append("| %s | li%d i%d | %s | %s→%s | %s |" %
                     (d["id"], d["li"], d["i"], d["ctx"], d["old"], d["new"], d["why"]))
    lines.append("")

lines += ["## 已核实维持项", ""]
for v in VERIFIED_KEEP:
    lines.append("- " + v)
lines.append("")
lines += ["## 汇总", "", "| 字 | 出现处 | 应改 | 维持 |", "|---|---:|---:|---:|"]
for ch, n, fix, keep in summary:
    lines.append("| %s | %d | %d | %d |" % (ch, n, fix, keep))
lines.append("| **合计（10字）** | **%d** | **%d** | **%d** |" %
             (sum(x[1] for x in summary), sum(x[2] for x in summary), sum(x[3] for x in summary)))

out = HERE / "AUDIT_CHAR_41-50_REVIEW.md"
out.write_text("\n".join(lines) + "\n", encoding="utf-8")
if all_errors:
    print("错误:", *all_errors, sep="\n  ")
else:
    print("校验通过")
print("汇总:", summary)
print("应改合计:", sum(x[2] for x in summary))
print("已写", out)
