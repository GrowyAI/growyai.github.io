# -*- coding: utf-8 -*-
"""第151-200字逐字穷举校对：百/红/绿/若/蓝/光/北/压/叶/喝/愁/色/趣/陆/鸟/事/拉/拔/族/乌/堪/夹/客/已/招/泣/洗/站/言/调/醒/了/予/但/余/同/意/扫/抱/祭/羽/舒/衰/过/价/只/呢/夫/射/平。
存疑项均联网核实，依据见 AUDIT_CHAR_151-200_REVIEW.md。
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
"百": {},  # 21处全 bǎi
"红": {},  # 21处全 hóng
"绿": {},  # 21处全 lǜ
"若": {},  # 21处全 ruò
"蓝": {},  # 21处全 lán
"光": {},  # 20处全 guāng
"北": {},  # 20处全 běi
"压": {},  # 20处：19 yā + 1 yà（「压根儿」读 yà，正确）
"叶": {},  # 20处全 yè
"喝": {
 # ---- hē(误) → hè：大声喊叫（教育部国语小字典/汉典明列「大喝一声」「喝彩」「喝道」hè）----
 ("j7上_10",0,198):("hè","「一齐吆喝道」吆喝=大声喊叫，喝读 hè（教育部国语辞典「高声呼叫：吆喝」列 hè）"),
 ("hP_林教头风雪山神庙",11,81):("hè","「大喝一声」喝=大声喊叫，读 hè（教育部国语小字典明例「大喝一声」hè）"),
 ("hP_林教头风雪山神庙",11,197):("hè","「林冲喝声道」喝=高声叫，读 hè（汉典喝 hè 大声喊叫义）"),
 ("h必下_24",8,137):("hè","「刽子做喝科，云」喝科=高声喝叫的科介，读 hè（元杂剧舞台提示，大声喝叫义）"),
},
"愁": {},  # 20处全 chóu
"色": {},  # 20处全 sè
"趣": {},  # 20处：19 qù + 1 qū（「虽趣舍万殊」通取/趋，统编兰亭集序导学案标 qū，两读并存维持）
"陆": {},  # 20处全 lù
"鸟": {},  # 20处全 niǎo
"事": {},  # 19处全 shì
"拉": {},  # 19处全 lā
"拔": {},  # 19处全 bá
"族": {},  # 19处全 zú
"乌": {},  # 18处全 wū
"堪": {},  # 18处全 kān
"夹": {
 # ---- jiā(误) → jiá：双层衣（统编《孔雀东南飞》课件明确「绣夹(jiá)裙」）----
 ("h选下_56",9,15):("jiá","「著我绣夹裙」夹裙=双层裙，读 jiá（统编选择性必修下册孔雀东南飞字词注音「绣夹(jiá)裙」，多版课件一致）"),
 ("h选下_56",23,45):("jiá","「朝成绣夹裙」同上，夹裙读 jiá"),
},
"客": {},  # 18处全 kè
"已": {},  # 18处全 yǐ
"招": {},  # 18处全 zhāo
"泣": {},  # 18处全 qì
"洗": {
 # ---- xǐ(误) → xiǎn：太子洗马（通「先」，前导）----
 ("h选下_61",1,59):("xiǎn","「除臣洗马」洗马=太子洗马官名，通「先」（前导），读 xiǎn（百度/搜狗百科、陈情表权威注释均 xiǎn）"),
},
"站": {},  # 18处全 zhàn
"言": {},  # 18处全 yán
"调": {},  # 18处：15 diào + 3 tiáo（调素琴/调羹/调和，正确）
"醒": {},  # 18处全 xǐng
"了": {
 # ---- le(误) → liǎo：完毕/了结（百度百科/汉典 liǎo 义）----
 ("g5下_97",1,9):("liǎo","「才了蚕桑又插田」了=做完、完毕，读 liǎo（乡村四月；汉典 liǎo 讫/毕义）"),
 ("h必上_17",0,6):("liǎo","「春花秋月何时了」了=了结、完结，读 liǎo（虞美人；汉典 liǎo 结束义）"),
},
"予": {},  # 17处：14 yǔ + 3 yú（爱莲说）。yú/yǔ 两读并存，部编课件与香港教育局均有标 yú，现值不算错，维持
"但": {},  # 17处全 dàn
"余": {},  # 17处全 yú
"同": {},  # 17处全 tóng
"意": {},  # 17处全 yì
"扫": {},  # 17处：16 sǎo + 1 sào（「扫帚」读 sào，正确）
"抱": {},  # 17处全 bào
"祭": {},  # 17处全 jì
"羽": {},  # 17处全 yǔ
"舒": {},  # 17处全 shū
"衰": {},  # 17处全 shuāi
"过": {},  # 17处全 guò
"价": {},  # 16处全 jià
"只": {},  # 16处：15 zhǐ + 1 zhī（「一只乌鸦」量词 zhī，正确）
"呢": {},  # 16处全轻声 ne
"夫": {
 # ---- fū(误) → fú：句首发语词（教材明确）----
 ("g5下_92",0,70):("fú","「夫不可陷之盾」夫=句首发语词将发议论，读 fú（统编五下自相矛盾教案明注：夫读 fú，不读 fū）"),
 ("j7下_27",0,2):("fú","「岱宗夫如何」夫=句首发语词无实义，读 fú（望岳教材注释与朗读版明注 fú）"),
},
"射": {
 # ---- shè(误) → yì：无射钟名 ----
 ("h选下_66",1,295):("yì","「周景王之无射也」无射(yì)=古钟名，读 yì（石钟山记教材注释：周景王之无射(yì)，多版一致）"),
},
"平": {},  # 16处全 píng
}

VERIFIED_KEEP = [
 "「压」hP_变形记节选「压根儿」标 yà：压根儿口语读 yà gēn r，现值正确。其余 19 处 yā（压城/压岁钱/压迫/压低/压倒）正确。",
 "「趣」h选下_63「虽趣舍万殊」标 qū：趣通取/趋，统编《兰亭集序》导学案标 qū、部分教参标 qǔ，两读并存，现值不算错，维持。",
 "「予」17处：14 yǔ + 3 yú（爱莲说「予独爱莲/予谓菊/同予者何人」）。予作第一人称兩读并存——部编版七下课件有标 yú（「予(yú)独爱莲」）、香港教育局《爱莲说》注「予：漢[yú]，我」，另有课件标 yǔ。现值不算错，维持，不强行统一。",
 "「调」18处：15 diào（音调/步调/才调/曲调/论调/调遣）+ 3 tiáo（调素琴/调羹/调和），正确。",
 "「了」h必上_8「小乔初嫁了」标 le：此处「了」为动态助词表完成，读 le（最高频读音）；「才了蚕桑」「何时了」是完毕/了结实词义读 liǎo，已改。",
 "「洗」h选下_61「除臣洗马」：太子洗马官名通「先」，读 xiǎn，已改；其余 17 处 xǐ（洗砚/洗澡/洗盏/洗马以外的洗涤义）正确。",
 "「夹」jiā 组 14 处维持：夹岸/夹竹桃/夹在里边/夹着/夹巷/夹杂等（夹杂义）；jiá 组「夹袄」（青布夹袄/蓝夹袄/破夹袄）本就正确维持；仅绣夹裙 2 处由 jiā 改 jiá。",
 "「夫」fú 组 4 处维持（逝者如斯夫/夫君子之行/夫学须静也/夫环而攻之，句首句末语气词）；fū 组其余 10 处（农夫/夫子/大丈夫/征夫/老夫/田夫，成年男子义）维持。",
 "「射」h选下_66「无射」钟名读 yì，已改；其余 15 处 shè（射箭/发射/射线）正确。",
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
lines = ["# 逐字穷举校对 · 第 151–200 字（百 / 红 / 绿 / 若 / 蓝 / 光 / 北 / 压 / 叶 / 喝 / 愁 / 色 / 趣 / 陆 / 鸟 / 事 / 拉 / 拔 / 族 / 乌 / 堪 / 夹 / 客 / 已 / 招 / 泣 / 洗 / 站 / 言 / 调 / 醒 / 了 / 予 / 但 / 余 / 同 / 意 / 扫 / 抱 / 祭 / 羽 / 舒 / 衰 / 过 / 价 / 只 / 呢 / 夫 / 射 / 平）", "",
         "方法：对当前语料中五十字的全部出现处逐条人工语义判定；存疑项联网核实。",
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
lines.append("| **合计（50字）** | **%d** | **%d** | **%d** |" %
             (sum(x[1] for x in summary), sum(x[2] for x in summary), sum(x[3] for x in summary)))

out = HERE / "AUDIT_CHAR_151-200_REVIEW.md"
out.write_text("\n".join(lines) + "\n", encoding="utf-8")
if all_errors:
    print("错误:", *all_errors, sep="\n  ")
else:
    print("校验通过")
print("汇总:", summary)
print("应改合计:", sum(x[2] for x in summary))
