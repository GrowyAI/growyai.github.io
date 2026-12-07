# -*- coding: utf-8 -*-
"""音频重生成前置检查：新切分规则 + 段级 --parts 解析（不联网、不生成音频）。"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
sys.path.insert(0, DATA)

import chunk_rule                                             # noqa: E402
import generate_audio_junior as J                             # noqa: E402


def main():
    ok = True

    def check(name, cond, extra=""):
        nonlocal ok
        ok &= bool(cond)
        print(("PASS " if cond else "FAIL ") + name + (" " + extra if extra else ""))

    # 规则：<=140 整段
    t = "春" * 140
    check("140字整段", len(chunk_rule.spans(t)) == 1)
    check("141字切分", len(chunk_rule.spans("春" * 141)) == 2)

    # 窗口内句号优先，切在句号后
    s = "甲" * 110 + "。" + "乙" * 60
    sp = chunk_rule.split(s)
    check("句号切点", sp[0][1] == 111 and s[sp[0][1] - 1] == "。", str(sp))

    # 无句号用标点
    s = "甲" * 110 + "，" + "乙" * 60
    sp = chunk_rule.split(s)
    check("逗号切点", s[sp[0][1] - 1] == "，", str(sp))

    # 长文多段：每段 <=140，无空段
    s = ("春天来了，燕子飞回来了。" * 40)
    sp = chunk_rule.spans(s)
    check("多段长度合规", all(0 < b - a <= 140 for a, b in sp), str(len(sp)))
    check("连续覆盖", sp[0][0] == 0 and sp[-1][1] == len(s)
          and all(sp[i][1] == sp[i + 1][0] for i in range(len(sp) - 1)))

    # 燕子 line1（125 字）整段：停顿消失
    s = "燕子的羽毛" * 25
    check("125字整段", len(chunk_rule.spans(s[:125])) == 1)

    # --parts 解析
    check("解析 line1", J.parse_parts("line1") == {"line1"})
    check("解析多段", J.parse_parts("intro,line2,vern") == {"intro", "line2", "vern"})
    check("解析 all", J.parse_parts("all") == {"all"})
    try:
        J.parse_parts("bogus")
        check("非法项拒绝", False)
    except ValueError:
        check("非法项拒绝", True)

    # 语料长段全部合规（含隐藏篇，纯数据检查）
    import json
    bad = []
    for name in ("poems.json", "poems_primary_prose.json", "poems_junior.json",
                 "poems_junior_prose.json", "poems_senior.json", "poems_senior_prose.json"):
        arr = json.load(open(os.path.join(DATA, name), encoding="utf-8"))
        for p in arr:
            for li, ln in enumerate(p["lines"]):
                t = ln["text"]
                for a, b in chunk_rule.spans(t):
                    if not (0 < b - a <= 140):
                        bad.append((p["id"], li, a, b))
                    if b < len(t) and t[b - 1] not in chunk_rule.PUNCT:
                        bad.append((p["id"], li, a, b, "非标点切"))
    check("全语料切分合规", not bad, str(bad[:3]))

    print("RESULT", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
