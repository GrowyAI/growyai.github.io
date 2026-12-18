#!/usr/bin/env python3
"""Derive ui-data.js from the verified solar-terms.json.

The source of truth is solar-terms.json; this script only adds presentation
metadata (emoji, pinyin, search keywords) and packs each article into
complete bilingual units. Units are intentionally NOT split into sentences:
the original articles are meaning-aligned, not sentence-by-sentence translations.
"""
import json
import re
import unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
SOURCE = HERE / "solar-terms.json"
WORDS_DATA = REPO / "zh" / "games" / "words" / "data.js"
OUTPUT = HERE / "ui-data.js"
CAPTIONS = HERE / "image-captions.json"

# Home cards and rhyme cards use this image instead of the default P1 (order).
# 秋分 P1 is 竖鸡蛋, identical to 春分; use its 放风筝 illustration instead.
# 立冬 P1 is 一盘饺子, identical to 冬至; use its 池塘薄冰 illustration instead.
REPRESENTATIVE_IMAGE = {"qiufen": 40, "lidong": 43}

PINYIN = {
    "lichun": "lì chūn", "yushui": "yǔ shuǐ", "jingzhe": "jīng zhé",
    "chunfen": "chūn fēn", "qingming": "qīng míng", "guyu": "gǔ yǔ",
    "lixia": "lì xià", "xiaoman": "xiǎo mǎn", "mangzhong": "máng zhòng",
    "xiazhi": "xià zhì", "xiaoshu": "xiǎo shǔ", "dashu": "dà shǔ",
    "liqiu": "lì qiū", "chushu": "chǔ shǔ", "bailu": "bái lù",
    "qiufen": "qiū fēn", "hanlu": "hán lù", "shuangjiang": "shuāng jiàng",
    "lidong": "lì dōng", "xiaoxue": "xiǎo xuě", "daxue": "dà xuě",
    "dongzhi": "dōng zhì", "xiaohan": "xiǎo hán", "dahan": "dà hán",
}

PENTAD_LABELS = [
    ("一候", "First pentad"),
    ("二候", "Second pentad"),
    ("三候", "Third pentad"),
]

SEASON_LABELS = {
    "spring": ("春", "Spring"),
    "summer": ("夏", "Summer"),
    "autumn": ("秋", "Autumn"),
    "winter": ("冬", "Winter"),
}

# Curated concise answers for the "Why this name?" quiz question.
# Each entry answers the question directly (what happens around this time),
# rather than decoding the characters of the term name. The season characters
# 春/夏/秋/冬 are allowed; other name characters are avoided so the option
# does not give away the answer. Distractors are drawn from the same season.
WHY_SHORT = {
    "lichun": ("春天开始了。", "Spring begins."),
    "yushui": ("天气回暖，冰雪融化。", "The weather warms up, and ice and snow melt."),
    "jingzhe": ("春雷把土里冬眠的小虫叫醒了。", "Spring thunder wakes the sleeping insects underground."),
    "chunfen": ("白天和黑夜一样长，春天过了一半。", "Day and night are the same length, and spring is halfway through."),
    "qingming": ("天气晴朗，空气干净，草木茂盛。", "The weather is clear and bright, and plants grow lush."),
    "guyu": ("降水增多，庄稼喝饱水，长得又快又壮。", "More rain falls, and the crops drink it up and grow strong."),
    "lixia": ("夏天开始了。", "Summer begins."),
    "xiaoman": ("麦粒鼓起来了，但还没有熟透。", "The grains swell, but they are not fully ripe yet."),
    "mangzhong": ("有尖刺的麦子要收，稻子要赶紧播下。", "Prickly wheat is harvested, and rice is sown."),
    "xiazhi": ("夏天白天最长，影子最短。", "Summer has the longest day and the shortest shadow."),
    "xiaoshu": ("天气很热，但还没到最热的时候。", "It is very hot, but not yet the hottest time."),
    "dashu": ("天气非常非常热，是一年里最热的时候。", "It is extremely hot — the hottest time of the year."),
    "liqiu": ("秋天开始了。", "Autumn begins."),
    "chushu": ("炎热的天气到此停下，天气真的凉了。", "The hot weather stops here, and it really turns cool."),
    "bailu": ("颜色来自古人的五行说法，清晨草叶上结满小水珠。", "The color comes from ancient Five Elements ideas, and cool mornings bring tiny drops."),
    "qiufen": ("白天和黑夜一样长，秋天过了一半。", "Day and night are the same length, and autumn is halfway through."),
    "hanlu": ("天气比前一个节气更冷，清晨的小水珠摸起来凉凉的，快变成霜了。", "It is colder than before, and the morning drops feel cool — almost frost."),
    "shuangjiang": ("天气越来越冷，草叶上结出白白的冰晶，不再是小水珠。", "It gets so cold that white ice crystals form on grass instead of drops."),
    "lidong": ("冬天开始了。", "Winter begins."),
    "xiaoxue": ("天气变冷，天上落下白色薄片，地面还没有冻硬。", "It turns cold, and thin white flakes fall while the ground is not frozen hard yet."),
    "daxue": ("天气更冷，白色小片下得又急又密，地上很快积了一层。", "It is colder, and white flakes fall thick and fast, soon covering the ground."),
    "dongzhi": ("冬天白天最短、夜晚最长，寒意到了极点。", "Winter has the shortest day and the longest night, with cold at its peak."),
    "xiaohan": ("天气已经很冷，但还不是一年里最冷的时候。", "It is already very cold, but not yet the coldest time."),
    "dahan": ("天气非常非常冷，是一年里最冷的时候。", "It is extremely cold — the coldest time of the year."),
}


def strip_tones(text):
    return "".join(
        c for c in unicodedata.normalize("NFD", text)
        if unicodedata.category(c) != "Mn"
    )


def read_emoji():
    text = WORDS_DATA.read_text(encoding="utf-8")
    block = re.search(r"'节气'\s*:\s*\[(.*?)^\s*\]\s*,?", text, re.S | re.M)
    if not block:
        raise RuntimeError("Cannot find the 节气 category in games/words/data.js")
    emoji = {}
    for m in re.finditer(r"word:\s*'([^']+)'.*?emoji:\s*'([^']+)'", block.group(1), re.S):
        emoji[m.group(1)] = m.group(2)
    return emoji


def paired(name_zh, desc_zh, name_en, desc_en):
    zh = "：".join(x for x in (name_zh, desc_zh) if x)
    en = " – ".join(x for x in (name_en, desc_en) if x)
    return zh, en


NAME_TAIL_ZH = re.compile(r"[，,]?(?:所以|因此|故|这就是为什么|因而|称为|叫作|叫它|称它为).*$")
NAME_TAIL_EN = re.compile(r"[,\s]*(?:That[’']?s why|That is why|So it[’']?s called|so it is called|hence|thus).*$", re.I)


def remove_name(text, name):
    if not name:
        return text
    for quoted in ('“%s”' % name, '"%s"' % name, "'%s'" % name):
        text = text.replace(quoted, "")
    return text.replace(name, "")


def clean_fragment(text, lang):
    text = re.sub(r"\s+", " ", text).strip()
    if lang == "en":
        text = text.replace("“", "").replace("”", "").replace('"', "")
        text = re.sub(r"\bname of\s+is\b", "name is", text)
        text = re.sub(r"^(?:So|And|But)\s+", "", text)
        text = re.sub(r"^(?:During|Around)\s*,\s*", "", text)
    else:
        # Drop empty quote pairs left behind after removing the term name,
        # but keep real quotes such as “立”是“开始”的意思.
        text = re.sub(r"[“”]{2,}", "", text)
    text = re.sub(r"^[，,、。！？!?\s的时节时候]+", "", text)
    if lang == "zh":
        text = re.sub(r"^(?:到了|但因为|不过|而且)[，,]?", "", text)
    text = re.sub(r"[，,、；;]+$", "", text)
    return text.strip()


def concise_sentence(sentence, name, lang):
    tail = NAME_TAIL_ZH if lang == "zh" else NAME_TAIL_EN
    sentence = tail.split(sentence)[0]
    sentence = clean_fragment(remove_name(sentence, name), lang)
    if not sentence:
        return ""
    parts = re.split(r"[，,；;]" if lang == "zh" else r",\s*", sentence)
    parts = [p.strip() for p in parts if p and p.strip()][:2]
    if not parts:
        return ""
    return ("，" if lang == "zh" else ", ").join(parts)


def short_from(text, name, lang):
    sentences = re.split(r"[。！？!?\n.]+", text or "")
    candidates = []
    for idx, sentence in enumerate(sentences):
        candidate = concise_sentence(sentence, name, lang)
        if not candidate or (name and name in candidate):
            continue
        limit = 60 if lang == "en" else 46
        if len(candidate) > limit:
            candidate = candidate[:limit]
            if lang == "en":
                candidate = candidate.rsplit(" ", 1)[0]
        n = len(candidate)
        if not 6 <= n <= limit:
            continue
        score = max(0, 2 - idx) * 0.5
        if lang == "zh":
            if re.search(r"[“”][^”]+[”]\s*(?:是|指|就是|意思|有)", candidate):
                score += 3
            if any(k in candidate for k in ("意思", "指", "因为", "表示", "就是")):
                score += 2
        else:
            if re.search(r"\b(?:means|refers to|is short for)\b", candidate, re.I):
                score += 3
            if re.search(r"\b(?:because|describes|when|this is)\b", candidate, re.I):
                score += 1
        score -= max(0, n - 30) / 10
        candidates.append((score, candidate))
    if not candidates:
        fallback = concise_sentence(sentences[0] if sentences else "", name, lang)
        return fallback[:40]
    candidates.sort(key=lambda x: (-x[0], len(x[1])))
    return candidates[0][1]


def build_units(term):
    units = []

    def add(kind, label_zh, label_en, zh, en, short=None):
        units.append({
            "type": kind,
            "label": {"zh": label_zh, "en": label_en},
            "zh": zh or "",
            "en": en or "",
            "short": short or {"zh": "", "en": ""},
        })

    why_short = WHY_SHORT.get(term["id"])
    if why_short is None:
        why_short = (
            short_from(term["why_name"]["zh"], term["name_zh"], "zh"),
            short_from(term["why_name"]["en"], term["name_en"], "en"),
        )

    add("intro", "开篇", "Introduction", term["intro"]["zh"], term["intro"]["en"])
    add("why", "名字由来", "Why this name", term["why_name"]["zh"], term["why_name"]["en"], {
        "zh": why_short[0],
        "en": why_short[1],
    })
    for i, p in enumerate(term["three_pentads"]):
        zh, en = paired(p["name_zh"], p["desc_zh"], p["name_en"], p["desc_en"])
        add("pentad%d" % (i + 1), PENTAD_LABELS[i][0], PENTAD_LABELS[i][1], zh, en,
            {"zh": p["name_zh"], "en": p["name_en"]})
    for c in term["customs"]:
        zh, en = paired(c["name_zh"], c["desc_zh"], c["name_en"], c["desc_en"])
        add("custom", "习俗", "Custom", zh, en,
            {"zh": c["name_zh"], "en": c["name_en"]})
    add("closing", "结语", "Closing", term["closing"]["zh"], term["closing"]["en"])
    if term.get("appendix"):
        a = term["appendix"]
        add("appendix", "附录", "Appendix",
            "\n".join([a["title_zh"]] + a["items_zh"]),
            "\n".join([a["title_en"]] + a["items_en"]))
    return units


def search_blob(term, pinyin):
    parts = [term["id"], term["name_zh"], term["name_en"], pinyin, strip_tones(pinyin)]
    parts.append(term.get("title", ""))
    for key in ("intro", "why_name", "closing"):
        if term.get(key):
            parts.extend([term[key].get("zh", ""), term[key].get("en", "")])
    for group in ("three_pentads", "customs"):
        for item in term.get(group, []):
            parts.extend(str(v) for v in item.values() if isinstance(v, str))
    if term.get("appendix"):
        a = term["appendix"]
        parts.extend(str(v) for v in a.values() if isinstance(v, str))
    return " ".join(parts).lower()


def main():
    terms = json.loads(SOURCE.read_text(encoding="utf-8"))
    emoji = read_emoji()
    captions = json.loads(CAPTIONS.read_text(encoding="utf-8"))
    out = []
    for term in terms:
        pinyin = PINYIN.get(term["id"], "")
        illustrations = []
        for offset in (0, 24):
            n = term["order"] + offset
            cap = captions[str(n)]
            illustrations.append({
                "src": "../../../images/solar-terms/%02d.png" % n,
                "zh": cap["subject_zh"],
                "en": cap["subject_en_short"],
            })
        out.append({
            "id": term["id"],
            "order": term["order"],
            "name_zh": term["name_zh"],
            "name_en": term["name_en"],
            "season": term["season"],
            "seasonLabel": {
                "zh": SEASON_LABELS[term["season"]][0],
                "en": SEASON_LABELS[term["season"]][1],
            },
            "emoji": emoji.get(term["name_zh"], ""),
            "image": "../../../images/solar-terms/%02d.png" % REPRESENTATIVE_IMAGE.get(term["id"], term["order"]),
            "illustrations": illustrations,
            "pinyin": pinyin,
            "search": search_blob(term, pinyin),
            "units": build_units(term),
            "vocabulary": term.get("vocabulary", []),
            "keyImagery": term.get("key_imagery"),
            "note": term.get("note"),
            "source_url": term.get("source_url"),
            "published": term.get("published"),
        })

    payload = {
        "generatedFrom": "solar-terms.json",
        "unitAlignment": "complete-unit",
        "terms": out,
    }
    OUTPUT.write_text(
        "/* Generated by build_ui_data.py — do not edit by hand. */\n"
        "window.SOLAR_TERM_UI_DATA = " +
        json.dumps(payload, ensure_ascii=False, indent=2) + ";\n",
        encoding="utf-8",
    )
    print("wrote %s (%d terms, %d units)" % (
        OUTPUT, len(out), sum(len(t["units"]) for t in out)))


if __name__ == "__main__":
    main()
