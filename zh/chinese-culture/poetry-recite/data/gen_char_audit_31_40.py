# -*- coding: utf-8 -*-
"""第31-40字逐字穷举校对：空/难/尽/格/有/应/重/雨/乐/教。
存疑项均联网核实，依据见 AUDIT_CHAR_31-40_REVIEW.md。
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
"空": {
 ("j8上_51",0,75):("kòng","「空乏其身」贫穷义，人教社统编答疑明确读 kòng（『空乏』作贫穷讲空读四声）"),
},
"难": {},
"尽": {
 ("h必下_23",0,97):("jìn","「珍宝尽有之」全、都义，读 jìn"),
 ("h必下_23",1,156):("jìn","「秦地可尽王也」完全/全都义，读 jìn"),
 ("h选中_47",0,102):("jìn","「尽归汉使」全都义，读 jìn"),
},
"格": {},
"有": {},
"应": {
 # yīng(误) -> yìng：应答/响应/应承/应和/应考/使令
 ("j8上_52",2,126):("yìng","「河曲智叟亡以应」应答，读 yìng（教材与汉典例证）"),
 ("j8下_77",9,1):("yìng","「急应河阳役」应承/应征，读 yìng"),
 ("j9上_90",2,20):("yìng","「前者呼，后者应」应答，读 yìng"),
 ("j9上_97",0,62):("yìng","「佣者笑而应曰」应答，读 yìng（教材朗读注音 yìng）"),
 ("j9上_97",1,210):("yìng","「宜多应者」响应，读 yìng（教材朗读注音 yìng）"),
 ("j9上_97",2,370):("yìng","「杀之以应陈涉」响应，读 yìng（教材朗读注音 yìng）"),
 ("jP_故乡",30,47):("yìng","「我应声说」应声，读 yìng"),
 ("h必下_23",2,176):("yìng","「项王默然不应」应答，读 yìng"),
 ("h必下_23",3,404):("yìng","「项王未有以应」应答，读 yìng"),
 ("h必下_24",6,60):("yìng","「上朝取应去了」应科举考试，读 yìng"),
 ("h必下_24",16,155):("yìng","「众应科」戏曲术语做出反应动作，读 yìng"),
 ("h必下_27",7,113):("yìng","「则应节而舞」应和节拍，读 yìng（汉典例证）"),
 ("h选中_47",4,176):("yìng","「武不应」应答，读 yìng"),
 ("h选中_49",2,62):("yìng","「乱者四应」响应，读 yìng"),
 ("h选下_56",15,10):("yìng","「汝可去应之」应酬/回应，读 yìng"),
 ("h选下_56",24,99):("yìng","「以我应他人」答应（嫁人），读 yìng"),
 ("h选下_56",28,8):("yìng","「零泪应声落」应声，读 yìng"),
 ("hP_林教头风雪山神庙",2,3):("yìng","「李小二应了」应答，读 yìng"),
 ("hP_林教头风雪山神庙",3,178):("yìng","「差拨口里应道」应答，读 yìng"),
 ("hP_林教头风雪山神庙",5,131):("yìng","「林冲应道」应答，读 yìng"),
 ("hP_林教头风雪山神庙",10,147):("yìng","「一个应道」应答，读 yìng"),
 ("hP_祝福",66,146):("yìng","「没有应」应答，读 yìng"),
 ("hP_祝福",76,135):("yìng","「没有应」应答，读 yìng"),
 # yìng(误) -> yīng：应该/料想
 ("h选上_43",10,8):("yīng","「应照离人妆镜台」应该/料想义，读 yīng"),
},
"重": {
 ("h必上_7",6,12):("chóng","「添酒回灯重开宴」重新，读 chóng"),
 ("h必上_7",43,10):("chóng","「满座重闻皆掩泣」再次听到，读 chóng"),
 ("h必下_29",0,62):("chóng","「重念蒙君实视遇厚」又想到，读 chóng"),
 ("h选下_55",4,10):("chóng","「又重之以修能」加上，读 chóng（汉典明确例证）"),
 ("h选下_56",8,9):("chóng","「勿复重纷纭」不要再（多说），读 chóng"),
 ("h选下_59",1,0):("chóng","「重湖叠𪩘清嘉」重叠的湖，读 chóng"),
 ("h选下_60",2,9):("chóng","「重到须惊」再到，读 chóng"),
},
"雨": {
 ("h必上_5",11,5):("yù","「云青青兮欲雨」动词『下雨』，教材注 yù（非名词 yǔ）"),
},
"乐": {
 ("j8下_70",4,17):("lè","「钟鼓乐之」使动『使她快乐』，统编教材编者权威解答读 lè"),
 ("h必上_7",40,11):("yuè","「如听仙乐耳暂明」仙乐=仙界音乐，名词读 yuè"),
 ("h必下_25",1,255):("yuè","「异国之乐也」音乐义，读 yuè"),
 ("h选上_36",1,20):("yuè","「人而不仁，如乐何」礼乐义，读 yuè"),
},
"教": {
 ("pP_母鸡",6,1):("jiāo","「教鸡雏们啄食」传授技能，口语读 jiāo"),
 ("pP_母鸡",6,20):("jiāo","「一天不知教多少次」传授义，读 jiāo"),
 ("h选下_56",13,27):("jiāo","「十三教汝织」教（你）织布，传授技能读 jiāo"),
},
}

# 已联网核实并决定维持原标注的项
VERIFIED_KEEP = [
 "「尽可以送他」（jP_故乡 li86 i62）：用户 2026-12-09 指出此处『尽』是『都、全』义（凡是不必搬走的东西，全都可以送他），读 jìn，维持原标注不改。原先误判为『只管』义 jǐn，已撤销。",
 "「尽管」两义（《现汉》/《普通话审音表》）均读 jǐn guǎn，无『不用管读四声、即使读三声』之分；四声 jìn 用于『都、全』义（尽是、尽收眼底）。用户此点记忆有误，已澄清。",
 "「亏空」（jP_背影 li2 i12）：《现代汉语词典》主标 kuī kōng，国语辞典两读并存，维持 kōng。",
 "「少时，一狼径去」「陈涉少时」等已在第26字处理，本批不改。",
 "「雨 SSE」「雨雪霏霏」（g6下_118）：动词『下雨雪』，已标 yù，正确。",
 "「钟鼓乐之」以外『乐』：名词音乐（音乐/礼乐/乐师/乐毅/仙乐）读 yuè、形容词快乐与意动『以…为乐』读 lè，逐条核对。",
 "「乐岁终身饱/苦」（h必下_20）：乐岁=丰年，读 lè，维持。",
 "「又闻此语重唧唧」（h必上_7 li32 i12）：重唧唧=深深叹息，程度副词读 zhòng，维持（区别于『重闻/重开宴』的 chóng）。",
 "「商人重利轻别离」（h必上_7 li29 i2）：看重义，读 zhòng，维持。",
 "「应」表应该/料想（嫦娥应悔、不应有恨、雕栏玉砌应犹在等）读 yīng，维持；表应答/响应/应承/应和/应考读 yìng，本批 23 处 yīng→yìng。",
 "「教」表使令/让（教我坐下、教她走开、教你不吃亏）读 jiào，维持；表教育/宗教/教训读 jiào，维持；表口语传授技能读 jiāo，本批 3 处。",
 "「有」96 处全 yǒu，本语料无『十有五/二十有一年』通『又』读 yòu 的用例。",
 "「格」97 处全 gé（性格/资格/及格/格物/人名格利高尔），无异味。",
 "「难」103 处：困难/难以/难道读 nán；危难/磨难/灾难/苦难/患难/责难读 nàn，全对。",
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
lines = ["# 逐字穷举校对 · 第 31–40 字（空 / 难 / 尽 / 格 / 有 / 应 / 重 / 雨 / 乐 / 教）", "",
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

out = HERE / "AUDIT_CHAR_31-40_REVIEW.md"
out.write_text("\n".join(lines) + "\n", encoding="utf-8")
if all_errors:
    print("错误:", *all_errors, sep="\n  ")
else:
    print("校验通过")
print("汇总:", summary)
print("应改合计:", sum(x[2] for x in summary))
print("已写", out)
