# -*- coding: utf-8 -*-
"""把 raw_source.json 转成 MVP 可用的 poems.json。
拼音用 pypinyin 生成，多音字由 polyphones.json 人工覆盖。
字词解析由 notes.json 人工撰写（不抄教辅）。
"""
import json
import re
import unicodedata
from pypinyin import pinyin, Style

CJK = re.compile(r"[\u3400-\u9fff]")


def make_id(title, grade, term, idx):
    slug = re.sub(r"[^a-zA-Z0-9]", "", unicodedata.normalize("NFKD", title))
    return f"g{grade}{term}_{slug or idx}"


def to_pinyin_array(text):
    """返回与 text 等长的数组：汉字为带调拼音，非汉字为 None。"""
    out = [None] * len(text)
    chars = [c for c in text if CJK.match(c)]
    if not chars:
        return out
    py = pinyin("".join(chars), style=Style.TONE, heteronym=False)
    vals = [p[0] for p in py]
    it = iter(vals)
    for i, c in enumerate(text):
        if CJK.match(c):
            out[i] = next(it)
    return out


def apply_polyphones(lines, rules):
    """按锚点短语定位并覆盖拼音，返回被覆盖记录。"""
    applied = []
    for r in rules:
        for ln in lines:
            anchor = r["anchor"]
            pos = ln["text"].find(anchor)
            if pos < 0:
                continue
            tpos = pos + anchor.find(r["target"])
            if 0 <= tpos < len(ln["pinyin"]) and ln["text"][tpos] == r["target"]:
                ln["pinyin"][tpos] = r["pinyin"]
                applied.append({"anchor": anchor, "pinyin": r["pinyin"], "why": r["why"]})
                break
    return applied


def main():
    raw = json.load(open("raw_source.json", encoding="utf-8"))
    poly_rules = json.load(open("polyphones.json", encoding="utf-8"))
    poly = {}
    for r in poly_rules:
        poly.setdefault(r["title"], []).append(r)
    notes = json.load(open("notes.json", encoding="utf-8"))

    seen = {}
    poems = []
    for i, item in enumerate(raw):
        title_note = item["title"]
        pid = make_id(title_note, item["grade"], item["term"], i)
        if pid in seen:
            pid = pid + "_" + str(i)
        seen[pid] = True

        lines = []
        for text in item["lines"]:
            lines.append({
                "text": text,
                "pinyin": to_pinyin_array(text),
            })

        applied = apply_polyphones(lines, poly.get(title_note, []))
        notes_rules = notes.get(title_note, {})

        # 源站把两段不同来源的选文合编，作者标注需修正
        author = item["author"]
        extra = {}
        if title_note == "古人谈读书":
            author = "《论语》、朱熹"
            extra["note"] = "由《论语》选段与朱熹《训学斋规》选段合编"

        poems.append({
            "id": pid,
            "title": title_note,
            "dynasty": item["dynasty"],
            "author": author,
            **extra,
            "stage": item["stage"],
            "grade": item["grade"],
            "term": item["term"],
            "source": item["source"],
            "url": item["url"],
            "lines": lines,
            "polyphones": applied,
            "notes": notes_rules,
        })

    with open("poems.json", "w", encoding="utf-8") as f:
        json.dump(poems, f, ensure_ascii=False, indent=1)
    print("wrote poems.json", len(poems))


if __name__ == "__main__":
    main()
