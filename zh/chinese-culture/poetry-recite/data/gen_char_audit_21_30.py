# -*- coding: utf-8 -*-
"""第21-30字中9字（之/别/种/似/什/少/处/衣/无）逐字穷举校对。
『一』属变调而非多音，且涉及上百处、口径待用户确认，暂不入库，另见 AUDIT_CHAR_一_口径说明.md。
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
"之": {
 ("j9上_98",2,7):("zhī","「郭攸之」人名，『之』读 zhī；原标 yōu 串了前字『攸 yōu』的音"),
},
"别": {},
"种": {
 ("j7上_7",6,11):("zhòng","「人间遍种自由花」动词种植，读 zhòng"),
 ("j8下_67",1,84):("zhòng","「往来种作」耕作，读 zhòng"),
 ("jP_阿长与山海经",18,65):("zhòng","「爱种一点花木」动词种植，读 zhòng"),
 ("jP_大自然的语言",1,74):("zhòng","「赶快种谷子」动词种植，读 zhòng"),
 ("jP_大自然的语言",4,101):("zhòng","「春初种的花生」动词种植，读 zhòng"),
 ("jP_故乡",11,47):("zhòng","「都种着一望无际」动词种植，读 zhòng"),
 ("jP_故乡",83,49):("zhòng","「种出东西来」动词种植，读 zhòng"),
 ("jP_回忆我的母亲",7,182):("zhòng","「租种的地上」动词种植，读 zhòng"),
 ("h选下_56",32,20):("zhòng","「左右种梧桐」动词种植，读 zhòng"),
 ("hP_茶馆节选",47,9):("zhòng","「乡下种地的」动词种植，读 zhòng"),
},
"似": {
 ("j7上_4",0,34):("sì","「白雪纷纷何所似」动词『像』，读 sì"),
 ("j7上_10",1,271):("sì","「似青鹞」动词『像』，读 sì"),
 ("j7上_10",1,280):("sì","「似鹭鸶」动词『像』，读 sì"),
 ("j7上_10",1,289):("sì","「似老鹳」动词『像』，读 sì"),
 ("j7上_10",1,363):("sì","「似鲂鱼」动词『像』，读 sì"),
 ("j9上_91",1,85):("sì","「痴似相公者」动词『像』，读 sì"),
 ("h必下_27",6,213):("sì","「似报主知」动词『好像』，读 sì"),
},
"什": {},
"少": {
 ("j9上_97",0,26):("shào","「陈涉少时」年轻，读 shào（联网核实）"),
 ("j9上_97",1,104):("shào","「二世少子」小儿子，读 shào（联网核实）"),
 ("j9下_114",3,59):("shào","「自谓少时用心于学」年轻时，读 shào"),
 ("h必下_23",1,279):("shào","「孰与君少长」年龄大小，读 shào（联网核实）"),
 ("h选中_47",0,6):("shào","「少以父任」年轻时，读 shào"),
 ("h选下_61",0,48):("shào","「臣少多疾病」年少时，读 shào"),
 ("h选下_61",2,32):("shào","「臣少仕伪朝」年轻时，读 shào"),
 ("h选下_63",0,35):("shào","「少长咸集」年少者，读 shào"),
 ("hP_荷塘月色",4,100):("shǎo","「酣眠固不可少」缺少，读 shǎo"),
},
"处": {
 ("j9上_89",4,42):("chǔ","「处江湖之远」动词『处在』，读 chǔ"),
 ("h必下_26",4,51):("chǔ","「吾辈处今日之中国」动词『处在』，读 chǔ"),
 ("h必下_28",0,124):("chǔ","「德不处其厚」动词『处在』，读 chǔ"),
 ("h必下_31",2,136):("chǔ","「燕赵处秦革灭殆尽之际」动词『处在』，读 chǔ"),
 ("h选上_39",1,55):("chǔ","「故有道者不处」动词『居处』，读 chǔ"),
 ("jP_从百草园到三味书屋",6,99):("chù","「久已无处觅食」名词『地方』，读 chù"),
 ("hP_哈姆莱特节选",7,674):("chù","「有什么用处呢」名词『用处』，读 chù"),
},
"衣": {},
"无": {},
}

# 已联网核实并决定维持原标注的项
VERIFIED_KEEP = [
 "「少时，一狼径去」（j7上_9 li3 i0）：教材明确『少时』=一会儿，读 shǎo，维持（区别于『陈涉少时』shào）。",
 "「少焉，月出于东山之上」（h必上_13 li0 i50）：少焉=一会儿，读 shǎo，维持。",
 "「道少半」（h必上_14 li1 i114）：少半=不到一半，读 shǎo，维持。",
 "「少间，帘内掷一纸出」（h必下_27 li2 i83）：少间=一会儿，读 shǎo，维持。",
 "「主人何为言少钱」（h选上_44 li10 i5）：少钱=钱少，读 shǎo，维持。",
 "「是吾不是处」「有不解处」（h必下_26 li6 i16 / li7 i11）：名词处所，读 chù，维持。",
 "「飞也似」「撺梭也似」（hP_林教头 li9 i17 / li1 i390）：宋元白话『也似』=…似的，『似』读 shì，维持（联网核实两读并存，取教学口诀 shì）。",
 "「衣帛」（h必下_20 li34 i209 / i284）：动词『穿』，读 yì，原标注正确。",
 "「播种」「豆种」「大瓠之种」「谬种」「火种」（多处）：名词种子/种类，读 zhǒng，维持。",
 "「一个瓶子」「怎一个愁字」（pP_乌鸦喝水 / h必上_10）：属『一』变调问题，见口径说明，本批不动。",
]

corpus_of, poem_idx = {}, {}
for corpus, fn in FILES.items():
    for p in json.loads((HERE / fn).read_text(encoding="utf-8")):
        poem_idx[p["id"]] = p
        corpus_of[p["id"]] = corpus

cards = json.loads((HERE / "audit_by_char.json").read_text(encoding="utf-8"))
card_idx = {c["ch"]: c for c in cards}
ctx_idx = {(r["id"], r["li"], r["i"]): r["ctx"] for c in cards for r in c["rows"]}

all_errors, summary = [], []
lines = ["# 逐字穷举校对 · 第 21–30 字（之 / 别 / 种 / 似 / 什 / 少 / 处 / 衣 / 无）", "",
         "方法：对当前语料中九字的全部出现处逐条人工语义判定；存疑项联网核实。",
         "『一』属变调（非多音），涉及上百处且口径待用户确认，本批不入库，另见 AUDIT_CHAR_一_口径说明.md。",
         "本稿只列应改；「维持」项数量见表，不逐条列出。", ""]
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
lines.append("| **合计（9字）** | **%d** | **%d** | **%d** |" %
             (sum(x[1] for x in summary), sum(x[2] for x in summary), sum(x[3] for x in summary)))

out = HERE / "AUDIT_CHAR_21-30_REVIEW.md"
out.write_text("\n".join(lines) + "\n", encoding="utf-8")
if all_errors:
    print("错误:", *all_errors, sep="\n  ")
else:
    print("校验通过")
print("汇总:", summary)
print("已写", out)
