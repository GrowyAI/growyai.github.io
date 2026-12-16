# -*- coding: utf-8 -*-
"""把 raw_source.json 转成 MVP 可用的 poems.json。
拼音用 pypinyin 生成，多音字由 polyphones.json 人工覆盖。
字词解析由 notes.json 人工撰写（不抄教辅）。
"""
import json
import re
import unicodedata
from pypinyin import pinyin, Style
from key_pinyin import apply_key_pinyin, build_key_chars

CJK = re.compile(r"[\u3400-\u9fff]")


def load_copyright_filter():
    """返回 (cutoff_year, death_years, anonymous_policy)。作者逝世年份 > cutoff 的篇目排除。"""
    cfg = json.load(open("copyright.json", encoding="utf-8"))
    return cfg["publicDomainDeathYearMax"], cfg.get("knownDeathYears", {}), cfg.get("anonymousPolicy", "")


def is_public_domain(item, cutoff, death_years):
    """按作者逝世年份判断原文是否进入公有领域；古代作者与佚名默认可用。"""
    author = (item.get("author") or "").strip()
    if author in death_years:
        return death_years[author] <= cutoff
    if author == "佚名" or not author:
        return True
    return True  # 其余均为清代及以前作者，逝世年份远早于 cutoff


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
    # raw_source.json 已归档到 archive/snapshots/（2026-12-14 清理），兼容两处
    import os
    raw_path = "raw_source.json" if os.path.exists("raw_source.json") else "archive/snapshots/raw_source.json"
    raw = json.load(open(raw_path, encoding="utf-8"))
    poly_rules = json.load(open("polyphones.json", encoding="utf-8"))
    poly = {}
    for r in poly_rules:
        poly.setdefault(r["title"], []).append(r)
    notes = json.load(open("notes.json", encoding="utf-8"))
    vernacular = json.load(open("vernacular.json", encoding="utf-8"))
    cutoff, death_years, _ = load_copyright_filter()
    excluded = []

    seen = {}
    poems = []
    for i, item in enumerate(raw):
        if not is_public_domain(item, cutoff, death_years):
            excluded.append((item["title"], item["author"]))
            continue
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
        # 同名篇目按"标题|年级册次"取专属注释，否则回退到通用标题注释
        notes_rules = notes.get(title_note + "|" + item["stage"], notes.get(title_note, {}))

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
            "vernacular": vernacular.get(pid, ""),
        })

    print("key pinyin applied to", apply_key_pinyin(poems, build_key_chars()), "long pieces")
    with open("poems.json", "w", encoding="utf-8") as f:
        json.dump(poems, f, ensure_ascii=False, indent=1)
    print("wrote poems.json", len(poems))
    if excluded:
        print("excluded by copyright:", excluded)


if __name__ == "__main__":
    main()
