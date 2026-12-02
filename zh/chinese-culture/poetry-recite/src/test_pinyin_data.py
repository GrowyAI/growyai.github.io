# -*- coding: utf-8 -*-
"""标题/朝代/作者拼音数据审计：全部 123 篇结构完整 + 已知易错读音回归保护。"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data", "poems.json")

# (id, field, char index, expected pinyin) — 2026-12-02 权威核实后的易错读音
FIXES = [
    ("g1上_0", "author", 1, "yuè"),    # 汉乐府
    ("g2上_19", "author", 0, "yuè"),   # 乐府诗集
    ("g6下_117", "author", 1, "yuè"),  # 汉乐府
    ("g6下_117", "title", 0, "cháng"), # 长歌行
    ("g4上_57", "title", 1, "sài"),    # 出塞
    ("g4下_66", "title", 0, "sài"),    # 塞下曲
    ("g4下_66", "title", 2, "qǔ"),
    ("g5上_84", "title", 5, "sài"),    # 西塞山
    ("g5上_77", "title", 0, "shào"),   # 少年中国说
    ("g5上_81", "author", 1, "lún"),   # 论语
    ("g3上_33", "title", 1, "zhài"),   # 鹿柴
    ("g4下_62", "title", 5, "xìng"),   # 四时田园杂兴
    ("g5下_86", "title", 5, "xìng"),
    ("g4下_64", "title", 2, "yuè"),    # 清平乐
    ("g6下_124", "title", 2, "yuè"),
    ("g6下_122", "title", 0, "bǔ"),    # 卜算子
    ("g3上_40", "title", 2, "qǔ"),     # 采莲曲
    ("g1上_6", "author", 1, "qiáo"),   # 李峤
    ("g3下_49", "author", 1, "yìng"),  # 韦应物
    ("g1下_9", "author", 1, "yìng"),   # 王应麟
    ("g3下_43", "author", 0, "zēng"),  # 曾几
    ("g3下_43", "author", 1, "jī"),
    ("g3上_38", "author", 0, "zhā"),   # 查慎行
]


def main():
    poems = json.load(open(DATA, encoding="utf-8"))
    ok = True

    def check(name, cond, extra=""):
        nonlocal ok
        ok &= bool(cond)
        print(("PASS " if cond else "FAIL ") + name + (" " + extra if extra else ""))

    check("篇目数123", len(poems) == 123, str(len(poems)))
    by_id = {p["id"]: p for p in poems}
    structural = []
    for p in poems:
        for field in ("title", "dynasty", "author"):
            text = p.get(field) or ""
            pys = p.get(field + "Pinyin")
            if pys is None:
                structural.append((p["id"], field, "missing"))
                continue
            if len(text) != len(pys):
                structural.append((p["id"], field, "length"))
                continue
            for i, ch in enumerate(text):
                if "\u4e00" <= ch <= "\u9fff" and not pys[i]:
                    structural.append((p["id"], field, "empty:" + ch))
    check("全部标题/朝代/作者拼音结构完整", not structural, str(structural[:5]))

    bad = []
    for pid, field, idx, expected in FIXES:
        p = by_id.get(pid)
        if not p:
            bad.append((pid, "missing poem"))
            continue
        actual = p[field + "Pinyin"][idx]
        if actual != expected:
            bad.append((pid, field, p[field][idx], actual, expected))
    check("23处易错读音回归", not bad, str(bad))

    print("RESULT: " + ("ALL PASS" if ok else "SOME FAILED"))
    raise SystemExit(0 if ok else 1)


if __name__ == "__main__":
    main()
