# -*- coding: utf-8 -*-
"""初中 126 篇拼音数据审计（A2+A3）：结构完整 + 已知易错读音回归。"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data", "poems_junior.json")

# (id, field, char index, expected)
HEADER_FIXES = [
    ("j7上_6", "title", 0, "lún"),       # 论语十二章
    ("j7上_8", "title", 1, "zǐ"),        # 诫子书
    ("j7上_10", "title", 4, "xiáng"),    # 降大圣
    ("j7上_12", "author", 2, "zǐ"),      # 《列子》
    ("j7上_15", "author", 1, "shēn"),    # 岑参
    ("j7下_25", "title", 2, "shuō"),     # 爱莲说
    ("j7下_26", "author", 1, "zǐ"),      # 陈子昂
    ("j7下_36", "title", 0, "bó"),       # 泊秦淮
    ("j7上_6", "author", 1, "zǐ"),       # 孔子及其弟子
    ("j8上_49", "author", 1, "zǐ"),      # 孟子
    ("j8上_52", "author", 1, "zǐ"),      # 列子
    ("j8下_73", "title", 1, "zǐ"),       # 庄子与惠子
    ("j8下_73", "title", 4, "zǐ"),
    ("j8下_86", "title", 0, "bǔ"),       # 卜算子
    ("j8下_87", "title", 0, "bǔ"),
    ("j9上_105", "author", 1, "cháng"),  # 刘长卿
    ("j9上_106", "author", 1, "yù"),     # 韩愈（对照组）
]

# (id, anchor, offset, expected)
BODY_FIXES = [
    ("j7上_6", "不亦说乎", 1, "yuè"),
    ("j7上_8", "夫君子之行", 0, "fú"),
    ("j7上_9", "苫蔽成丘", 0, "shàn"),
    ("j7下_24", "调素琴", 0, "tiáo"),
    ("j7下_25", "甚蕃", 1, "fán"),
    ("j7下_25", "予独爱莲", 0, "yú"),
    ("j8上_40", "属引凄异", 0, "zhǔ"),
    ("j8上_40", "泪沾裳", 2, "cháng"),
    ("j8下_68", "悄怆幽邃", 0, "qiǎo"),
    ("j9上_89", "属予作文", 0, "zhǔ"),
    ("j9上_89", "樯倾楫摧", 2, "jí"),
    ("j9下_114", "俟其欣悦", 0, "sì"),
    ("j9下_114", "容臭", 1, "xiù"),
    ("j9下_114", "缊袍敝衣", 0, "yùn"),
    ("j8上_51", "傅说", 1, "yuè"),
    ("j8上_51", "曾益其所不能", 0, "zēng"),
    ("j8上_52", "亡以应", 0, "wú"),
    ("j7下_22", "著我旧时裳", 0, "zhuó"),
    ("j7下_22", "著我旧时裳", 4, "cháng"),
]


def main():
    poems = json.load(open(DATA, encoding="utf-8"))
    ok = True

    def check(name, cond, extra=""):
        nonlocal ok
        ok &= bool(cond)
        print(("PASS " if cond else "FAIL ") + name + (" " + extra if extra else ""))

    check("篇目数126", len(poems) == 126, str(len(poems)))
    by_id = {p["id"]: p for p in poems}

    structural = []
    for p in poems:
        for field in ("title", "dynasty", "author"):
            text = p.get(field) or ""
            pys = p.get(field + "Pinyin")
            if pys is None or len(text) != len(pys):
                structural.append((p["id"], field, "missing/length"))
                continue
            for i, ch in enumerate(text):
                if "\u3400" <= ch <= "\u9fff" and not pys[i]:
                    structural.append((p["id"], field, "empty:" + ch))
        for i, line in enumerate(p["lines"]):
            if len(line["pinyin"]) != len(line["text"]):
                structural.append((p["id"], i, "line length"))
                continue
            if p.get("pinyinMode") == "key":
                continue
            for ch, py in zip(line["text"], line["pinyin"]):
                if "\u3400" <= ch <= "\u9fff" and not py:
                    structural.append((p["id"], i, "line empty"))
                    break
    check("拼音数组结构完整", not structural, str(structural[:5]))

    bad = []
    for pid, field, idx, expected in HEADER_FIXES:
        p = by_id.get(pid)
        if not p or p[field + "Pinyin"][idx] != expected:
            bad.append((pid, field, idx, expected))
    check("题注易错读音回归", not bad, str(bad))

    bad = []
    for pid, anchor, offset, expected in BODY_FIXES:
        p = by_id.get(pid)
        found = False
        if p:
            for line in p["lines"]:
                if anchor in line["text"]:
                    got = line["pinyin"][line["text"].index(anchor) + offset]
                    if got != expected:
                        bad.append((pid, anchor, expected, got))
                    found = True
                    break
        if not found:
            bad.append((pid, anchor, "anchor missing"))
    check("正文易错读音回归", not bad, str(bad))

    print("RESULT: " + ("ALL PASS" if ok else "SOME FAILED"))
    raise SystemExit(0 if ok else 1)


if __name__ == "__main__":
    main()
