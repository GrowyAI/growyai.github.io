# -*- coding: utf-8 -*-
"""扫描解说/总结文本里可能出现的多音字专名，对照 vernacular 规则找遗漏。只读。"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pypinyin import pinyin, Style

HERE = Path(__file__).resolve().parent
FILES = ["poems.json", "poems_primary_prose.json", "poems_junior.json",
         "poems_junior_prose.json", "poems_senior.json", "poems_senior_prose.json"]

# 已知易错专名/词（正确读音）——从正文规则与古诗文常识整理
PROPER = {
    "单于": "chán yú", "阏氏": "yān zhī", "可汗": "kè hán", "阿房": "ē páng",
    "鹿柴": "lù zhài", "傅说": "fù yuè", "华山": "huà shān", "重阳": "chóng yáng",
    "孔子": "kǒng zǐ", "曾子": "zēng zǐ", "子路": "zǐ lù", "庄子": "zhuāng zǐ",
    "孟子": "mèng zǐ", "荀子": "xún zǐ", "老子": "lǎo zǐ", "墨子": "mò zǐ",
    "燕山": "yān shān", "燕赵": "yān zhào", "长勺": "cháng sháo",
    "将进酒": "qiāng jìn jiǔ", "霓裳": "ní cháng", "干将": "gān jiàng",
    "汗青": "hàn qīng", "èn": "èn",
}


def main():
    rules = json.loads((HERE / "polyphones_vernacular.json").read_text(encoding="utf-8"))
    covered = {r["anchor"] for r in rules}
    hits = []
    for fn in FILES:
        arr = json.loads((HERE / fn).read_text(encoding="utf-8"))
        for p in arr:
            text = p.get("vernacular") or ""
            if not text:
                continue
            for name, right in PROPER.items():
                if not name or name == "èn":
                    continue
                start = 0
                while True:
                    k = text.find(name, start)
                    if k < 0:
                        break
                    start = k + 1
                    got = "".join(x[0] for x in pinyin(name, style=Style.TONE))
                    hits.append(dict(file=fn, id=p["id"], title=p["title"],
                                     name=name, got=got, right=right,
                                     covered=name in covered,
                                     ctx=text[max(0, k - 10):k + len(name) + 10]))
    miss = [h for h in hits if not h["covered"] and h["got"] != h["right"]]
    print("专名出现", len(hits), "其中规则未覆盖且默认读音错", len(miss))
    byname = Counter(h["name"] for h in miss)
    print("按词:", byname.most_common())
    for h in miss[:40]:
        print("  %-12s %-4s %-12s -> %-12s | %s" % (
            h["id"], h["name"], h["got"], h["right"], h["ctx"]))
    (HERE / "vernacular_pinyin_scan.json").write_text(
        json.dumps(hits, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
