# -*- coding: utf-8 -*-
"""第51-70字逐字穷举校对：何/食/其/科/而/语/上/切/干/春/识/吧/曾/罢/包/去/是/位/完/以。
存疑项均联网核实，依据见 AUDIT_CHAR_51-70_REVIEW.md。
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
"何": {},  # 61处全 hé，无「何」通「呵/荷」等异读
"食": {
 # ---- shí(误) → sì：通「饲」，喂养/供给食物（使动）----
 ("j8下_76",1,14):("sì","「食马者不知其能千里而食也」食通饲，喂养，读 sì（统编教材与安徽师大学报《文言文教学中的读音问题》明确）"),
 ("j8下_76",1,24):("sì","「而食也」食通饲，喂养，读 sì"),
 ("j8下_76",2,7):("sì","「食之不能尽其材」食通饲，喂养，读 sì"),
 ("j9下_114",1,73):("sì","「主人日再食」食为供养、给…吃，读 sì（安徽师大学报论文与送东阳马生序教材注释明确）"),
 ("h选中_47",5,31):("sì","「绝不饮食」食为使动，给…吃，读 sì（苏武传注释：断绝供应，不给他喝的吃的）"),
},
"其": {},  # 59处全 qí，含「其真无马邪」通「岂」但教材仍标 qí，无 jī 用法
"科": {},  # 59处全 kē，科学/科介/科举，无异读
"而": {},  # 59处全 ér
"语": {
 # ---- yǔ(误) → yù：及物动词，告诉 ----
 ("j8下_67",2,127):("yù","「此中人语云」告诉（渔人）说，读 yù（统编八下教材注音）"),
 ("h必下_20",19,11):("yù","「语人曰：我不能」告诉别人说，读 yù（安徽师大学报论文明确）"),
 ("h必下_20",19,33):("yù","「为长者折枝，语人曰」告诉，读 yù"),
 ("h必下_23",1,94):("yù","「亡去不义，不可不语」不能不告诉他（刘邦），读 yù（鸿门宴）"),
 ("h必下_26",2,13):("yù","「吾尝语曰」我曾告诉（你）说，读 yù（与妻书教学设计明确：吾尝语 yù 曰）"),
 ("h必下_26",3,174):("yù","「欲乘便以此行之事语汝」把这件事告诉你，读 yù"),
 ("h必下_26",6,9):("yù","「未尝以吾所志语汝」把志向告诉你，读 yù"),
 ("h必下_26",6,19):("yù","「然语之」告诉她，读 yù"),
 ("h选中_47",2,76):("yù","「以状语武」把情况告诉苏武，读 yù（苏武传注释明确）"),
},
"上": {},  # 58处全 shàng，无「上声」shǎng 用法
"切": {
 # ---- qiè(误) → qiē：动词，用刀切 ----
 ("h必下_23",3,220):("qiē","「拔剑切而啖之」用刀切，读 qiē（鸿门宴）"),
 ("hP_林教头风雪山神庙",8,173):("qiē","「店家切一盘熟牛肉」用刀切，读 qiē"),
 ("hP_阿Q正传节选",3,228):("qiē","「切细的葱丝」用刀切，读 qiē"),
},
"干": {
 # ---- gàn(误) → gān：干燥/盾牌/山涧/枯竭义 ----
 ("jP_阿长与山海经",27,138):("gān","「执干戚而舞」干为盾牌，读 gān（汉典：朱干玉戚）"),
 ("jP_社戏",0,200):("gān","「秩秩斯干」干为山涧，读 gān（诗经·斯干，朱熹注：干，水涯也）"),
 ("jP_社戏",2,172):("gān","「秩秩斯干」干为山涧，读 gān"),
 ("jP_故乡",81,14):("gān","「干青豆」晒干的青豆，读 gān"),
 ("hP_红烛",0,6):("gān","「蜡炬成灰泪始干」干为干涸，读 gān"),
 ("hP_故都的秋",12,80):("gān","「黄酒之与白干」白干为白酒，读 gān"),
 ("jP_背影",5,250):("gān","「拭干了泪」擦干，读 gān"),
},
"春": {},  # 57处全 chūn
"识": {},  # 57处：56 shí + 1 zhì（默而识之 zhì 正确，记住义）
"吧": {},  # 55处全轻声 ba，无「酒吧 bā」等用法
"曾": {
 # ---- céng(误) → zēng：与「不」连用，加强否定，竟然/连…都 ----
 ("j8上_52",1,74):("zēng","「曾不能损魁父之丘」曾不，竟然，读 zēng（统编教材编写组官方答疑明确）"),
 ("j8上_52",2,25):("zēng","「曾不能毁山之一毛」曾不，读 zēng（同上）"),
 ("j8上_52",2,60):("zēng","「曾不若孀妻弱子」曾不，读 zēng（同上）"),
 ("j8下_69",5,57):("zēng","「曾不盈寸」曾不，连…都不，读 zēng（统编八下答疑明确：核舟记曾不盈寸）"),
 ("h必上_13",3,51):("zēng","「天地曾不能以一瞬」曾不，连…都，读 zēng（武汉教育云朗诵版注音；学界有 céng 争议，但从统编编写组「曾不」口径）"),
 # ---- zēng(误) → céng：何曾/几曾，曾经义 ----
 ("pP_匆匆",3,103):("céng","「我何曾留着像游丝样的痕迹」何曾读 hé céng（百度百科/教育部国语辞典/汉典国语辞典）"),
 ("h必下_26",4,131):("céng","「古来几曾见破镜能重圆」几曾读 jǐ céng（教育部国语辞典：几曾何曾、何尝）"),
},
"罢": {},  # 51处全 bà，无「罢」通「疲」pí 用法
"包": {},  # 50处全 bāo
"去": {},  # 50处全 qù
"是": {},  # 50处全 shì
"位": {},  # 49处全 wèi
"完": {},  # 47处全 wán
"以": {},  # 46处全 yǐ
}

# 已联网核实并决定维持原标注的项（不进 decisions）
VERIFIED_KEEP = [
 "「一食或尽粟一石」（j8下_76 li1 i7）：食=吃一顿，读 shí；「石」依统编编写组答疑亦读 shí，维持。",
 "「食不饱」（j8下_76 li1 i38）：吃，读 shí，维持。",
 "「廪食不至」（h选中_47 li5 i99）：官府发给的粮食，名词，读 shí，维持（安徽师大学报论文明确）。",
 "「掘野鼠去草实而食之」（h选中_47 li5 i110）：吃，读 shí，维持。",
 "「给其衣食」（h选中_47 li5 i164）：名词衣食，读 shí，维持。",
 "「语云：仁者老吾老」（h必下_26 li1 i76）：语云=古语说，读 yǔ，非告诉义，维持。",
 "「何事不语？何情不诉？」（h必下_26 li3 i93）：语=说话/倾诉，读 yǔ，维持。",
 "「越人语天姥」（h必上_5 li1 i2）：语=谈论、说起，读 yǔ，维持。",
 "「恐前语发」（h选中_47 li2 i71）：名词，先前的话，读 yǔ，维持。",
 "「如惠语以让单于」（h选中_47 li8 i93）：名词，常惠的话，读 yǔ，维持。",
 "「卒中往往语」（j9上_97 li1 i356）：语=谈论，读 yǔ（汉典引《史记》此例读 yǔ），维持。",
 "「切切察察」（jP_阿长与山海经 li2）/「小弦切切如私语」「嘈嘈切切」（h必上_7）/「低低切切」（h必下_26）：拟声/叠词，读 qiē，现值已正确，维持。",
 "「一切/切实/密切/深切/急切/恳切」等（qiè 组）：抽象义读 qiè，逐条核对无误，维持。",
 "「干戈/阑干/若干/相干/干涸/干枯/干净/饼干」等（gān 组）：现值已正确，维持。",
 "「干事/能干/苦干/干吗/干什么/干家缘」等（gàn 组）：做、才能义读 gàn，逐条核对无误，维持。",
 "「多识于鸟兽草木之名」（h选上_36 li11 i44）：识=知道，读 shí；「汝识之乎」（h选下_66 li1 i282）读 shí，维持。",
 "「默而识之」（g5上_81 li0 i28）：识=记住，读 zhì，现值已正确，维持。",
 "「天地曾不能以一瞬」学界有 céng（王力《古汉语常用字字典》）与 zēng 两派：本稿依统编编写组「曾不」统一口径取 zēng，已在 why 注明争议。",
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
lines = ["# 逐字穷举校对 · 第 51–70 字（何 / 食 / 其 / 科 / 而 / 语 / 上 / 切 / 干 / 春 / 识 / 吧 / 曾 / 罢 / 包 / 去 / 是 / 位 / 完 / 以）", "",
         "方法：对当前语料中二十字的全部出现处逐条人工语义判定；存疑项联网核实。",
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
lines.append("| **合计（20字）** | **%d** | **%d** | **%d** |" %
             (sum(x[1] for x in summary), sum(x[2] for x in summary), sum(x[3] for x in summary)))

out = HERE / "AUDIT_CHAR_51-70_REVIEW.md"
out.write_text("\n".join(lines) + "\n", encoding="utf-8")
if all_errors:
    print("错误:", *all_errors, sep="\n  ")
else:
    print("校验通过")
print("汇总:", summary)
print("应改合计:", sum(x[2] for x in summary))
print("已写", out)
