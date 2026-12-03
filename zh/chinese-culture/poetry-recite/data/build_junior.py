# -*- coding: utf-8 -*-
"""把 raw_junior.json 转成与 poems.json 同构的 poems_junior.json。
当前阶段：原文 + 逐字拼音 + 版权过滤；多音字覆盖、注释与解说待补。
"""
import json
import re
import unicodedata
from pypinyin import pinyin, Style
from key_pinyin import apply_key_pinyin, build_key_chars
from junior_pinyin_rules import to_pinyin_array as header_pinyin_array, apply_body_fixes

CJK = re.compile(r"[\u3400-\u9fff]")


def load_copyright():
    cfg = json.load(open("copyright.json", encoding="utf-8"))
    return cfg["publicDomainDeathYearMax"], cfg.get("knownDeathYears", {})


def is_public_domain(item, cutoff, death_years):
    author = (item.get("author") or "").strip()
    if author in death_years:
        return death_years[author] <= cutoff
    if author == "佚名" or not author:
        return True
    return True  # 其余均为清代及以前作者


def make_id(title, grade, term, idx):
    slug = re.sub(r"[^a-zA-Z0-9]", "", unicodedata.normalize("NFKD", title))
    return f"j{grade}{term}_{slug or idx}"


def to_pinyin_array(text):
    out = [None] * len(text)
    chars = [c for c in text if CJK.match(c)]
    if not chars:
        return out
    vals = [p[0] for p in pinyin("".join(chars), style=Style.TONE, heteronym=False)]
    it = iter(vals)
    for i, c in enumerate(text):
        if CJK.match(c):
            out[i] = next(it)
    return out


def main():
    raw = json.load(open("raw_junior.json", encoding="utf-8"))
    cutoff, death_years = load_copyright()
    seen, poems, excluded = {}, [], []
    for i, item in enumerate(raw):
        if not is_public_domain(item, cutoff, death_years):
            excluded.append((item["title"], item["author"]))
            continue
        pid = make_id(item["title"], item["grade"], item["term"], i)
        if pid in seen:
            pid += "_" + str(i)
        seen[pid] = True
        lines = [{"text": t, "pinyin": to_pinyin_array(t)} for t in item["lines"]]
        poems.append({
            "id": pid,
            "title": item["title"],
            "dynasty": item["dynasty"],
            "author": item["author"],
            "stage": item["stage"],
            "grade": item["grade"],
            "term": item["term"],
            "source": item["source"],
            "url": item["url"],
            "titlePinyin": header_pinyin_array(item["title"], "title"),
            "dynastyPinyin": header_pinyin_array(item["dynasty"], "dynasty"),
            "authorPinyin": header_pinyin_array(item["author"], "author"),
            "lines": lines,
            "polyphones": [],
            "notes": {},
            "vernacular": "",
        })
    print("key pinyin applied to", apply_key_pinyin(poems, build_key_chars()), "long pieces")
    print("body pinyin corrections:", apply_body_fixes(poems))
    with open("poems_junior.json", "w", encoding="utf-8") as f:
        json.dump(poems, f, ensure_ascii=False, indent=1)
    print("wrote poems_junior.json", len(poems),
          "lines", sum(len(x["lines"]) for x in poems),
          "chars", sum(sum(len(l["text"]) for l in x["lines"]) for x in poems))
    if excluded:
        print("excluded by copyright:", excluded)


if __name__ == "__main__":
    main()
