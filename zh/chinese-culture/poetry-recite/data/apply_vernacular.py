#!/usr/bin/env python3
"""把讲解审校稿导入对应语料的 vernacular 字段（幂等，先校验后写入）。

用法：
    python data/apply_vernacular.py data/VERN_J古诗文第一批_REVIEW.md ...

审校稿格式：
    # 标题
    说明：……
    ## N. 篇名（id）
    一段或多段大白话正文

行为：
1. 解析每篇正文，合并段落为不带换行的连续字符串（页面用 textContent 渲染）。
2. 校验序号连续、id 不重复、id 与篇名在六个语料中唯一且一致、正文非空且无占位/外链。
3. 全部通过后才写文件；只写入审校稿覆盖的 id，不动其他讲解。
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CORPUS_FILES = [
    "poems.json",
    "poems_primary_prose.json",
    "poems_junior.json",
    "poems_junior_prose.json",
    "poems_senior.json",
    "poems_senior_prose.json",
]

HEADING = re.compile(r"^## (\d+)\. (.+?)（([^）]+)）$")
BANNED = ("译文", "赏析", "TODO", "待补", "http://", "https://", "```", "## ")


def read_json(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def write_json(path, data):
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(data, fh, ensure_ascii=False, indent=1)
        fh.write("\n")


def parse_review(path):
    entries = []
    current = None
    with open(path, encoding="utf-8") as fh:
        for raw in fh:
            line = raw.strip()
            m = HEADING.match(line)
            if m:
                current = {"num": int(m.group(1)), "title": m.group(2).strip(),
                           "id": m.group(3).strip(), "parts": []}
                entries.append(current)
                continue
            if current is None or not line or line.startswith("#") or line.startswith("|"):
                continue
            current["parts"].append(line)
    return entries


def main():
    if len(sys.argv) < 2:
        print("用法：python data/apply_vernacular.py <审校稿.md> ...", file=sys.stderr)
        sys.exit(2)

    imported = {}
    errors = []
    for path in sys.argv[1:]:
        entries = parse_review(path)
        if not entries:
            errors.append("%s：未解析到任何篇目" % path)
            continue
        nums = [e["num"] for e in entries]
        if nums != list(range(1, len(entries) + 1)):
            errors.append("%s：序号不连续" % path)
        for e in entries:
            iid = e["id"]
            text = "".join(e["parts"])
            if iid in imported:
                errors.append("%s：id 重复 %s" % (path, iid))
            if not text:
                errors.append("%s：%s 正文为空" % (path, iid))
            for word in BANNED:
                if word in text:
                    errors.append("%s：%s 含禁用字样 %s" % (path, iid, word))
            imported[iid] = {"title": e["title"], "text": text}
        print("解析 %s：%d 篇" % (os.path.basename(path), len(entries)))

    corpora = {}
    by_id = {}
    for name in CORPUS_FILES:
        path = os.path.join(HERE, name)
        items = read_json(path)
        corpora[name] = (path, items)
        for item in items:
            if item["id"] in by_id:
                errors.append("id 在多个语料中出现：%s" % item["id"])
            by_id[item["id"]] = (name, item)

    for iid, entry in imported.items():
        if iid not in by_id:
            errors.append("语料中找不到 id：%s" % iid)
            continue
        name, item = by_id[iid]
        if item["title"] != entry["title"]:
            errors.append("篇名不符：%s 审校稿=%s 语料=%s" % (iid, entry["title"], item["title"]))

    if errors:
        print("校验失败，未写入任何文件：")
        for err in errors:
            print(" -", err)
        sys.exit(1)

    for iid, entry in imported.items():
        name, item = by_id[iid]
        item["vernacular"] = entry["text"]
    for name, (path, items) in corpora.items():
        changed = sum(1 for item in items if item["id"] in imported)
        if changed:
            write_json(path, items)
            print("写入 %s：%d 篇" % (name, changed))
    print("完成：%d 篇讲解入库" % len(imported))


if __name__ == "__main__":
    main()
