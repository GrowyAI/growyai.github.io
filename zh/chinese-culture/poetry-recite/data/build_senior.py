# -*- coding: utf-8 -*-
"""把 raw_senior.json 转成 poems_senior.json：版权过滤 + 逐字/重点拼音 + 题注拼音。"""
import json
import re
import unicodedata
from pypinyin import pinyin, Style
from key_pinyin import apply_key_pinyin, build_key_chars
from senior_pinyin_rules import to_pinyin_array as header_pinyin_array, apply_body_fixes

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


def make_id(item, idx):
    stage = item["stage"]
    prefix = "h" + {"必修上": "必上", "必修下": "必下", "选择性必修上": "选上",
                     "选择性必修中": "选中", "选择性必修下": "选下", "选修": "选修"}.get(stage, "x")
    slug = re.sub(r"[^a-zA-Z0-9]", "", unicodedata.normalize("NFKD", item["title"]))
    return f"{prefix}_{slug or idx}"


def body_pinyin(text):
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
    raw = json.load(open("raw_senior.json", encoding="utf-8"))
    cutoff, death_years = load_copyright()
    seen, poems, excluded = {}, [], []
    for i, item in enumerate(raw):
        if not is_public_domain(item, cutoff, death_years):
            excluded.append((item["title"], item["author"]))
            continue
        pid = make_id(item, i)
        if pid in seen:
            pid += "_" + str(i)
        seen[pid] = True
        lines = [{"text": t, "pinyin": body_pinyin(t)} for t in item["lines"]]
        poems.append({
            "id": pid,
            "title": item["title"],
            "dynasty": item["dynasty"],
            "author": item["author"],
            "stage": item["stage"],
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
    with open("poems_senior.json", "w", encoding="utf-8") as f:
        json.dump(poems, f, ensure_ascii=False, indent=1)
    print("wrote poems_senior.json", len(poems),
          "lines", sum(len(x["lines"]) for x in poems),
          "chars", sum(sum(len(l["text"]) for l in x["lines"]) for x in poems))
    if excluded:
        print("excluded by copyright:", excluded)


if __name__ == "__main__":
    main()
