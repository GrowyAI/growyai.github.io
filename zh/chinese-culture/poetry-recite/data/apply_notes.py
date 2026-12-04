#!/usr/bin/env python3
"""把带来源的注释审校稿导入中央清单，并幂等注入六个语料 JSON。

用法：
    python data/apply_notes.py                       # 默认导入 NOTES_PILOT_REVIEW.md
    python data/apply_notes.py data/NOTES_X_REVIEW.md ...

行为：
1. 从每篇「## N. 篇名（id，n 条）」小节下的 Markdown 表格提取「key | 释义」。
2. 合并进 notes_by_id.json（按 id → 词语 → 释义），不删除已有条目。
3. 校验每个 key 都是对应语料正文的连续精确子串；不通过则整体中止，不写任何文件。
4. 把注释写入六个语料 JSON 的 notes 字段（只写中央清单里存在的 id，不动其他注释）。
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
STORE = os.path.join(HERE, "notes_by_id.json")
DEFAULT_REVIEWS = [os.path.join(HERE, "NOTES_PILOT_REVIEW.md")]

HEADING = re.compile(r"^## \d+\. .*（([^，]+)，(\d+) 条）$")


def read_json(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def write_json(path, data):
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(data, fh, ensure_ascii=False, indent=1)
        fh.write("\n")


def parse_review(path):
    out = {}
    current = None
    with open(path, encoding="utf-8") as fh:
        for raw in fh:
            line = raw.rstrip("\n")
            m = HEADING.match(line)
            if m:
                current = m.group(1).strip()
                out.setdefault(current, {})
                continue
            if not current or not line.startswith("| "):
                continue
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cells) < 2 or cells[0] in ("key", "---") or cells[0].startswith("---"):
                continue
            key, meaning = cells[0], cells[1]
            if key and meaning:
                out[current][key] = meaning
    return out


def main():
    reviews = sys.argv[1:] or DEFAULT_REVIEWS
    store = read_json(STORE) if os.path.exists(STORE) else {}
    imported = {}
    for path in reviews:
        data = parse_review(path)
        print("import", os.path.basename(path), sum(len(v) for v in data.values()), "entries")
        for iid, notes in data.items():
            imported.setdefault(iid, {}).update(notes)
    # 审校稿是其所覆盖 id 的唯一来源：整条替换，避免删掉的 key 残留在中央清单里。
    for iid, notes in imported.items():
        store[iid] = notes

    corpora = {}
    for name in CORPUS_FILES:
        path = os.path.join(HERE, name)
        corpora[name] = (path, read_json(path))
    by_id = {}
    for name, (_path, items) in corpora.items():
        for item in items:
            by_id.setdefault(item["id"], (name, item))

    errors = []
    for iid, notes in imported.items():
        if iid not in by_id:
            errors.append("%s: 语料中不存在" % iid)
            continue
        text = "".join(line["text"] for line in by_id[iid][1]["lines"])
        for key in notes:
            if key not in text:
                errors.append("%s: key 不是正文子串: %r" % (iid, key))
        # 相互包含的 key 会导致页面只高亮较长者，注释与高亮数不一致，入库前直接拒绝。
        keys = sorted(notes, key=len)
        for i, short in enumerate(keys):
            for long in keys[i + 1:]:
                if short in long:
                    errors.append("%s: key 重叠: %r 与 %r" % (iid, short, long))
    if errors:
        print("校验失败，未写入任何文件：")
        for err in errors:
            print(" ", err)
        return 1

    write_json(STORE, store)
    print("wrote", os.path.basename(STORE), sum(len(v) for v in store.values()), "entries")

    for name, (path, items) in corpora.items():
        changed = 0
        for item in items:
            notes = store.get(item["id"])
            if notes and item.get("notes") != notes:
                item["notes"] = notes
                changed += 1
        if changed:
            write_json(path, items)
        print(name, "updated", changed)
    return 0


if __name__ == "__main__":
    sys.exit(main())
