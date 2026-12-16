# -*- coding: utf-8 -*-
"""把逐字穷举的 AUDIT_CHAR_*_decisions.json 幂等写入六语料。

按 (id, li, i, ch, old) 精确定位。已应用(new 值匹配)跳过；
old 值不匹配则整文件报错退出，不部分写入。
"""
import glob
import json
import re
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
FILES = {
    "小学必背": "poems.json",
    "小学经典": "poems_primary_prose.json",
    "初中必背": "poems_junior.json",
    "初中经典": "poems_junior_prose.json",
    "高中必背": "poems_senior.json",
    "高中经典": "poems_senior_prose.json",
}


def main():
    items = []
    # 决策表已归档到 archive/decisions/（2026-12-14 清理），同时兼容原位与归档路径
    _paths = glob.glob(str(HERE / "AUDIT_CHAR_*_decisions.json")) + glob.glob(
        str(HERE / "archive" / "decisions" / "AUDIT_CHAR_*_decisions.json"))
    for path in sorted(_paths):
        ch = re.search(r"AUDIT_CHAR_(.)_decisions", path).group(1)
        batch = json.loads(Path(path).read_text(encoding="utf-8"))
        items.extend(batch)
        print("读入 %s: %d 处" % (Path(path).name, len(batch)))

    by_file = defaultdict(list)
    for f in items:
        by_file[FILES[f["corpus"]]].append(f)

    for fn, fixes in by_file.items():
        path = HERE / fn
        arr = json.loads(path.read_text(encoding="utf-8"))
        idx = {p["id"]: p for p in arr}
        applied = skipped = 0
        errors = []
        for f in fixes:
            p = idx.get(f["id"])
            if not p:
                errors.append("缺篇 %s" % f["id"])
                continue
            line = p["lines"][f["li"]]
            pys = line["pinyin"]
            ch = line["text"][f["i"]]
            cur = pys[f["i"]]
            if ch != f["ch"]:
                errors.append("%s li%d i%d 字不符 %s≠%s" % (
                    f["id"], f["li"], f["i"], ch, f["ch"]))
                continue
            if cur == f["new"]:
                skipped += 1
                continue
            if cur != f["old"]:
                errors.append("%s li%d i%d 现值 %s 既非 old(%s) 也非 new(%s)" % (
                    f["id"], f["li"], f["i"], cur, f["old"], f["new"]))
                continue
            pys[f["i"]] = f["new"]
            applied += 1
        if errors:
            print(fn, "校验失败，未写入:", *errors, sep="\n  ")
            continue
        path.write_text(json.dumps(arr, ensure_ascii=False, indent=1),
                        encoding="utf-8")
        print("%s: 应用 %d 处，跳过(已应用) %d 处" % (fn, applied, skipped))


if __name__ == "__main__":
    main()
