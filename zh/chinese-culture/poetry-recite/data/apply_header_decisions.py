# -*- coding: utf-8 -*-
"""把 AUDIT_HEADER_*_decisions.json 幂等写入标题/朝代/作者拼音数组。

按 (id, field, i, ch, old) 精确定位。已应用(new 值匹配)跳过；
old 值不匹配则整文件报错退出，不部分写入。正文决策走
apply_char_decisions.py，两者互不干扰。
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
PYFIELD = {"title": "titlePinyin", "dynasty": "dynastyPinyin", "author": "authorPinyin"}


def main():
    items = []
    # 决策表已归档到 archive/decisions/（2026-12-14 清理），同时兼容原位与归档路径
    _paths = glob.glob(str(HERE / "AUDIT_HEADER_*_decisions.json")) + glob.glob(
        str(HERE / "archive" / "decisions" / "AUDIT_HEADER_*_decisions.json"))
    for path in sorted(_paths):
        ch = re.search(r"AUDIT_HEADER_(.)_decisions", path).group(1)
        batch = json.loads(Path(path).read_text(encoding="utf-8"))
        items.extend(batch)
        print("读入 %s: %d 处" % (Path(path).name, len(batch)))
    if not items:
        print("无 header 决策，未改动语料")
        return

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
            fld = f["field"]
            if fld not in PYFIELD:
                errors.append("%s 未知字段 %s" % (f["id"], fld))
                continue
            text = p.get(fld) or ""
            pys = p.get(PYFIELD[fld]) or []
            i = f["i"]
            if i >= len(text) or i >= len(pys):
                errors.append("%s %s i%d 越界" % (f["id"], fld, i))
                continue
            if text[i] != f["ch"]:
                errors.append("%s %s i%d 字不符 %s≠%s" % (
                    f["id"], fld, i, text[i], f["ch"]))
                continue
            cur = pys[i]
            if cur == f["new"]:
                skipped += 1
                continue
            if cur != f["old"]:
                errors.append("%s %s i%d 现值 %s 既非 old(%s) 也非 new(%s)" % (
                    f["id"], fld, i, cur, f["old"], f["new"]))
                continue
            pys[i] = f["new"]
            applied += 1
        if errors:
            print(fn, "校验失败，未写入:", *errors, sep="\n  ")
            continue
        path.write_text(json.dumps(arr, ensure_ascii=False, indent=1),
                        encoding="utf-8")
        print("%s: 应用 %d 处，跳过(已应用) %d 处" % (fn, applied, skipped))


if __name__ == "__main__":
    main()
