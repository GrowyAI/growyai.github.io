# -*- coding: utf-8 -*-
"""第30字『一』全量变调（方案A，用户授权按常识判断）：
变调规则——去声前 yí、非去声前 yì、词尾/数字罗列本调 yī。
基于 AUDIT_一_rows_v2.json（单字读音，无词组噪声）+ 3 处多音后字人工核对 + 1 处词尾。
生成 AUDIT_CHAR_一_decisions.json + 审校稿。
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
FILES = {
    "小学必背": "poems.json", "小学经典": "poems_primary_prose.json",
    "初中必背": "poems_junior.json", "初中经典": "poems_junior_prose.json",
    "高中必背": "poems_senior.json", "高中经典": "poems_senior_prose.json",
}

corpus_of, poem_idx = {}, {}
for corpus, fn in FILES.items():
    for p in json.loads((HERE / fn).read_text(encoding="utf-8")):
        poem_idx[p["id"]] = p
        corpus_of[p["id"]] = corpus

rows = json.loads((HERE / "AUDIT_一_rows_v2.json").read_text(encoding="utf-8"))

# 人工复核覆盖：(id,li,i) -> (new, why)
MANUAL = {
    ("j8下_85", 1, 2): ("yì", "「此地一为别」的『为』是『成为/作为』义读 wéi(2声)，pypinyin 误判为 wèi；非去声前『一』读 yì"),
}

decisions, errors = [], []
for r in rows:
    key = (r["id"], r["li"], r["i"])
    new, why = MANUAL.get(key, (r["should"], ""))
    if not why:
        t = r["tone"]
        if new == "yí":
            why = "后字「%s」%s 去声(4声)，『一』变阳平 yí" % (r["nxt"], r["nxtpy"])
        elif new == "yì":
            why = "后字「%s」%s 非去声(%s声)，『一』变去声 yì" % (
                r["nxt"], r["nxtpy"], t)
        else:
            why = "词尾/数字罗列，读本调 yī"
    p = poem_idx.get(r["id"])
    if not p:
        errors.append("缺篇 %s" % r["id"]); continue
    line = p["lines"][r["li"]]
    if line["text"][r["i"]] != "一":
        errors.append("%s li%d i%d 字不符" % key); continue
    old = line["pinyin"][r["i"]]
    if old == new:
        continue
    decisions.append({
        "corpus": corpus_of[r["id"]], "id": r["id"], "li": r["li"], "i": r["i"],
        "ch": "一", "old": old, "new": new, "ctx": r["ctx"], "why": why,
    })

(HERE / "AUDIT_CHAR_一_decisions.json").write_text(
    json.dumps(decisions, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

from collections import Counter
cnt = Counter(d["new"] for d in decisions)
oldcnt = Counter(d["old"] for d in decisions)

lines = [
    "# 逐字穷举校对 · 第 30 字「一」全量变调（方案 A）", "",
    "## 口径", "",
    "用户授权「按常识判断」。采纳方案 A：全量变调，与已入库的「不」字口径一致。",
    "理由：本项目为跟读背诵工具，`<phoneme>` 强制注音锁死读音，必须锁「实际朗读音」而非字典字面音；教材标本调是书写规范，朗读时自然变调。", "",
    "规则：去声（4声）字前读 yí；非去声（1/2/3声）字前读 yì；词尾/句尾/序数/数字罗列读本调 yī。", "",
    "## 数据核实", "",
    "- 用单字读音取后字声调（v1 词组读音有「一葫芦→fù」「一怒→ér」噪声，已弃用）。",
    "- 3 处多音后字人工核对：「一为别」为 wéi(2)→yì、「一相逢」相 xiāng(1)→yì、「一石」石 shí(2)→yì。",
    "- 「一石」读 shí 不读 dàn：统编教材编写组官方答疑（人民网 2020-03-24）明确，《现代汉语词典》《新华字典》古书容量单位均标 shí。",
    "- 「心眼既不专一，」词尾后是逗号，维持本调 yī。", "",
    "## 统计", "",
    "- 117 处中应改 %d 处：%s。" % (len(decisions), dict(cnt)),
    "- 改前读音分布：%s。" % dict(oldcnt), "",
    "## 明细", "",
    "| 篇目 | 位置 | 上下文 | 现→改 | 后字 | 依据 |", "|---|---|---|---|---|---|",
]
for d in decisions:
    r = next(x for x in rows if (x["id"], x["li"], x["i"]) ==
             (d["id"], d["li"], d["i"]))
    lines.append("| %s | li%d i%d | %s | %s→%s | %s%s | %s |" % (
        d["id"], d["li"], d["i"], d["ctx"], d["old"], d["new"],
        r["nxt"], r["nxtpy"], d["why"]))

out = HERE / "AUDIT_CHAR_一_REVIEW.md"
out.write_text("\n".join(lines) + "\n", encoding="utf-8")
if errors:
    print("错误:", *errors, sep="\n  ")
else:
    print("校验通过")
print("应改 %d 处，分布 %s" % (len(decisions), dict(cnt)))
print("已写", out)
