#!/usr/bin/env python3
"""One-shot audit fixes for the 123 primary pieces.

- Corrects a small set of verified metadata/pinyin mistakes.
- Adds per-character pinyin for title, dynasty and author.
- Scopes every polyphone rule to a poem id and extends rules for TTS intro.

Run from the project root:
    python data/audit_fix_primary.py
"""
import json
import re
from pathlib import Path

from pypinyin import pinyin, Style

DATA = Path(__file__).resolve().parent
POEMS = DATA / "poems.json"
RULES = DATA / "polyphones.json"

CJK = re.compile(r"[\u4e00-\u9fff]")


def load_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def save_json(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def fix_pinyin(poems, pid, anchor, offset, old, new, occurrence=0):
    """Replace one reading inside an anchor phrase, by occurrence index."""
    poem = next(p for p in poems if p["id"] == pid)
    found = 0
    for line in poem["lines"]:
        text = line["text"]
        start = 0
        while True:
            at = text.find(anchor, start)
            if at < 0:
                break
            idx = at + offset
            actual = line["pinyin"][idx]
            if found == occurrence:
                if actual not in (old, new):
                    raise SystemExit(
                        f"{pid} {anchor!r}: expected {old} or {new}, found {actual}"
                    )
                line["pinyin"][idx] = new
            found += 1
            start = at + 1
    if found <= occurrence:
        raise SystemExit(f"{pid}: anchor {anchor!r} not found (occurrence {occurrence})")


def fix_all_pinyin(poems, pid, anchor, offset, old, new):
    poem = next(p for p in poems if p["id"] == pid)
    count = 0
    for line in poem["lines"]:
        text = line["text"]
        start = 0
        while True:
            at = text.find(anchor, start)
            if at < 0:
                break
            idx = at + offset
            if line["pinyin"][idx] in (old, new):
                line["pinyin"][idx] = new
                count += 1
            start = at + 1
    if not count:
        raise SystemExit(f"{pid}: no {anchor!r} reading {old} or {new} found")


def meta_syllables(text, overrides=None):
    """Per-character pinyin; non-Hanzi characters get null."""
    overrides = overrides or {}
    out = []
    for i, ch in enumerate(text):
        if not CJK.match(ch):
            out.append(None)
        else:
            out.append(overrides.get(i) or pinyin(ch, style=Style.TONE)[0][0])
    return out


def add_meta_pinyin(poems):
    title_overrides = {
        ("鹿柴", 2): "zhài",
        ("清平乐·村居", 2): "yuè",
        ("清平乐·春归何处", 2): "yuè",
        ("四时田园杂兴·其二十五", 5): "xìng",
        ("四时田园杂兴·其三十一", 5): "xìng",
        ("泊船瓜洲", 0): "bó",
        ("枫桥夜泊", 3): "bó",
        ("晓出净慈寺送林子方", 7): "zǐ",
        ("游子吟", 1): "zǐ",
        ("渔歌子·西塞山前白鹭飞", 2): "zǐ",
        ("稚子弄冰", 1): "zǐ",
        ("杨氏之子", 3): "zǐ",
        ("卜算子·送鲍浩然之浙东", 0): "bǔ",
        ("卜算子·送鲍浩然之浙东", 2): "zǐ",
    }
    author_overrides = {
        ("查慎行", 0): "zhā",
        ("列子", 1): "zǐ",
        ("孟子", 1): "zǐ",
    }
    for p in poems:
        key = (p["title"], None)
        t_over = {i: py for (title, i), py in title_overrides.items() if title == p["title"]}
        a_over = {i: py for (author, i), py in author_overrides.items() if author == p["author"]}
        p["titlePinyin"] = meta_syllables(p["title"], t_over)
        p["dynastyPinyin"] = meta_syllables(p["dynasty"])
        p["authorPinyin"] = meta_syllables(p["author"], a_over)


def main():
    poems = load_json(POEMS)

    # 1) Metadata corrections verified against current 统编版 teaching sources.
    meta = {
        # 2024 统编版一上《语文园地二》日积月累只列诗题，不署作者；
        # 王维说不见于王维集与《全唐诗》，教材教学参考亦标明作者有争议。
        "g1上_3": ("", "佚名"),
        "g1上_1": ("", ""),                 # 统编教材课文页未署作者；教材分析称据《声律启蒙》《笠翁对韵》编写
        "g3上_36": ("宋代", "《宋史》"),       # 选自《宋史·司马光传》
        "g5上_81": ("先秦、宋代", "《论语》、朱熹"),
        "g3下_44": ("先秦", "韩非"),          # 与《自相矛盾》统一为作者名
        "g4下_69": ("宋代", "祝穆"),          # 《方舆胜览》作者
    }
    for p in poems:
        if p["id"] in meta:
            p["dynasty"], p["author"] = meta[p["id"]]

    # 2) Verified pinyin corrections in body text.
    fixes = [
        ("g1下_9", "老何为", 2, "wèi", "wéi"),
        ("g1下_11", "立上头", 2, "tou", "tóu"),
        ("g2上_21", "不应人", 1, "yīng", "yìng"),
        ("g2下_26", "六月中", 2, "zhòng", "zhōng"),
        ("g3下_44", "身为宋国笑", 1, "wèi", "wéi"),
        ("g4上_53", "未肯降", 2, "jiàng", "xiáng"),
        ("g4上_53", "阁笔", 0, "gé", "gē"),
        ("g4上_54", "故为精卫", 1, "wèi", "wéi"),
        ("g4上_58", "死亦为鬼雄", 2, "wèi", "wéi"),
        ("g4下_63", "无处寻", 1, "chǔ", "chù"),
        ("g4下_64", "亡赖", 0, "wáng", "wú"),
        ("g4下_69", "还卒业", 0, "huán", "huán"),  # keep, assertion below
        ("g5上_77", "干将", 0, "gàn", "gān"),
        ("g5上_81", "默而识之", 2, "shí", "zhì"),
        ("g5上_81", "是知也", 1, "zhī", "zhì"),
        ("g5上_81", "不知为不知", 2, "wèi", "wéi"),
        ("g5下_92", "弗能应", 2, "yīng", "yìng"),
        ("g5下_93", "应声", 0, "yīng", "yìng"),
        ("g6上_100", "忽见", 1, "jiàn", "xiàn"),
        ("g6上_105", "多知乎", 1, "zhī", "zhì"),
        ("g6上_107", "自在行", 2, "háng", "xíng"),
        ("g6下_110", "无处不飞花", 1, "chǔ", "chù"),
        ("g6下_116", "弈秋之为听", 3, "wèi", "wéi"),
        ("g6下_116", "弓缴", 1, "jiǎo", "zhuó"),
        ("g6下_117", "华叶衰", 0, "huá", "huā"),
        ("g6下_118", "雨雪", 0, "yǔ", "yù"),
        ("g6下_118", "行道", 0, "háng", "xíng"),
    ]
    for pid, anchor, offset, old, new in fixes:
        if old == new:
            continue  # placeholder that documents a checked reading
        fix_pinyin(poems, pid, anchor, offset, old, new)

    fix_all_pinyin(poems, "g6上_105", "孔子", 1, "zi", "zǐ")
    fix_all_pinyin(poems, "g6上_105", "此不为", 2, "wèi", "wéi")

    # 4) A few vernacular lines still added emphasis not supported by the notes.
    notes_extra = {
        "g6上_107": {
            "蒙冲巨舰": "古代的一种大战船",
            "一毛轻": "轻得像一根羽毛",
        },
    }
    vernacular_fixes = {
        "g2下_23": "一棵高高的柳树，像用碧绿的玉石打扮起来一样。千万条柳枝垂下来，就像绿色的丝带。不知道这些细细的叶子是谁裁剪出来的，二月的春风就像一把剪刀。",
        "g3上_32": "秋风吹着梧桐叶，送来寒凉的声音，江上的秋风勾起了我离开家乡的心情。我猜想，有小孩子在篱笆边用细东西拨弄蟋蟀，因为夜深了，那边的篱笆下还亮着一盏小灯。",
        "g3下_47": "重阳节这天，我一个人住在离家很远的地方，每到这样的节日，就格外想念家里的亲人。我远远地想到，兄弟们今天登高时，每个人都插上了一种有香气的植物，只是少了我一个人。",
        "g4上_59": "荷花已经谢了，连那像雨伞一样的荷叶也没有了；菊花虽然残了，可枝干还在，不怕寒霜。一年里最好的景色，你要记住，就是橙子变黄、橘子还绿的时候。",
        "g5上_85": "半亩大的小池塘像一面打开的镜子，天空的光和云彩的影子，一起在水面上慢慢移动。它为什么这样清亮呢？因为有流动的水从源头流进来。",
        "g5下_92": "古时候楚国有个卖盾牌和长矛的人，他先夸自己的盾结实，说什么东西都刺不破；接着又夸自己的矛锋利，说什么东西都能刺破。有人问他：那用你的矛刺你的盾，会怎么样呢？他一下子答不上话来。刺不破的盾和什么都刺得破的矛，是不能同时存在的。",
        "g6上_102": "黄河弯弯曲曲，带着万里泥沙，一路被波浪淘洗、被大风颠簸，好像从天边奔过来。现在顺着河水一直向上，到天上的银河去，就可以一起去到牛郎织女家了。",
        "g6上_107": "昨夜江边涨起了春水，又重又大的战船，现在轻得像一根羽毛浮在水上。过去，大家使劲推啊拉啊，白白费了好大力气也推不动；今天，大船就在江心自由自在地往前走。",
    }
    for p in poems:
        if p["id"] in notes_extra:
            p["notes"].update(notes_extra[p["id"]])
        if p["id"] in vernacular_fixes:
            p["vernacular"] = vernacular_fixes[p["id"]]
    vern_source = load_json(DATA / "vernacular.json")
    for pid, text in vernacular_fixes.items():
        vern_source[pid] = text
    save_json(DATA / "vernacular.json", vern_source)

    add_meta_pinyin(poems)

    # 3) Polyphone rules now scoped by poem id; intro also uses them.
    rules = load_json(RULES)
    valid_ids = {p["id"] for p in poems}
    rules = [r for r in rules if r.get("id") in valid_ids]
    # Drop the malformed rule before id assignment: its anchor does not contain the target.
    rules = [r for r in rules if not (
        r["title"] == "夏日绝句" and r["anchor"] == "当作人杰" and r["target"] == "为"
    )]
    body = {}
    for p in poems:
        intro = p["title"] + "，" + p["dynasty"] + "，" + p["author"] + "。"
        body[p["id"]] = "".join(l["text"] for l in p["lines"]) + intro
    for r in rules:
        candidates = [
            p["id"] for p in poems
            if p["title"] == r["title"] and r["anchor"] in body[p["id"]]
        ]
        if not candidates:
            raise SystemExit(f"rule anchor not found: {r['title']} {r['anchor']}")
        r["id"] = candidates[0]

    def upsert(pid, title, anchor, target, py, why):
        for r in rules:
            if r.get("id") == pid and r["anchor"] == anchor and r["target"] == target:
                r["pinyin"] = py
                r["why"] = why
                return
        rules.append({
            "id": pid, "title": title, "anchor": anchor,
            "target": target, "pinyin": py, "why": why,
        })

    # Correct the broken 夏日绝句 rule and 长歌行 华.
    upsert("g4上_58", "夏日绝句", "死亦为鬼雄", "为", "wéi", "成为")
    upsert("g6下_117", "长歌行", "华叶衰", "华", "huā", "同「花」")
    # Remove the old malformed rule if still present.
    rules = [r for r in rules if not (
        r.get("id") == "g4上_58" and r["anchor"] == "当作人杰" and r["target"] == "为"
    )]

    extra = [
        ("g1下_9", "人之初", "老何为", "为", "wéi", "做"),
        ("g2上_21", "小儿垂钓", "不应人", "应", "yìng", "回应"),
        ("g2下_26", "晓出净慈寺送林子方", "六月中", "中", "zhōng", "六月里"),
        ("g3下_44", "守株待兔", "身为宋国笑", "为", "wéi", "被"),
        ("g4上_53", "雪梅", "未肯降", "降", "xiáng", "服输"),
        ("g4上_53", "雪梅", "阁笔", "阁", "gē", "同「搁」，放下"),
        ("g4上_54", "精卫填海", "故为精卫", "为", "wéi", "成为"),
        ("g4下_63", "宿新市徐公店", "无处寻", "处", "chù", "地方"),
        ("g4下_64", "清平乐·村居", "亡赖", "亡", "wú", "同「无」"),
        ("g4下_64", "清平乐·村居", "清平乐", "乐", "yuè", "词牌名"),
        ("g4下_69", "铁杵成针", "祝穆", "祝", "zhù", "人名"),
        ("g5上_77", "少年中国说(节选)", "干将", "干", "gān", "古代宝剑名"),
        ("g5上_81", "古人谈读书", "默而识之", "识", "zhì", "记住"),
        ("g5上_81", "古人谈读书", "是知也", "知", "zhì", "同「智」"),
        ("g5上_81", "古人谈读书", "不知为不知", "为", "wéi", "就是"),
        ("g5上_81", "古人谈读书", "朱熹", "熹", "xī", "人名"),
        ("g5下_92", "自相矛盾", "弗能应", "应", "yìng", "回答"),
        ("g5下_93", "杨氏之子", "应声", "应", "yìng", "随着声音"),
        ("g6上_100", "西江月·夜行黄沙道中", "忽见", "见", "xiàn", "同「现」"),
        ("g6上_105", "两小儿辩日", "孔子", "子", "zǐ", "尊称"),
        ("g6上_105", "两小儿辩日", "此不为", "为", "wéi", "是"),
        ("g6上_105", "两小儿辩日", "多知乎", "知", "zhì", "同「智」"),
        ("g6上_107", "观书有感·其二", "自在行", "行", "xíng", "流动"),
        ("g6下_110", "寒食", "无处不飞花", "处", "chù", "地方"),
        ("g6下_116", "学弈", "弈秋之为听", "为", "wéi", "宾语前置标志"),
        ("g6下_116", "学弈", "弓缴", "缴", "zhuó", "系在箭上的丝绳"),
        ("g6下_117", "长歌行", "华叶衰", "衰", "shuāi", "现代教材读音"),
        ("g6下_118", "采薇(节选)", "雨雪", "雨", "yù", "下雨（动词）"),
        ("g6下_118", "采薇(节选)", "行道", "行", "xíng", "行走"),
        ("g6下_124", "清平乐·春归何处", "清平乐", "乐", "yuè", "词牌名"),
        ("g3上_33", "鹿柴", "鹿柴", "柴", "zhài", "地名用字"),
        ("g3上_38", "舟夜书所见", "查慎行", "查", "zhā", "姓氏"),
        ("g3下_43", "三衢道中", "曾几", "几", "jǐ", "人名"),
        ("g5下_97", "乡村四月", "翁卷", "卷", "juǎn", "人名"),
    ]
    for item in extra:
        upsert(*item)

    seen = set()
    deduped = []
    for r in rules:
        key = (r.get("id"), r["anchor"], r["target"])
        if key in seen:
            continue
        seen.add(key)
        deduped.append(r)
    rules = deduped

    # Keep the per-poem list in sync with body-text rules (intro-only rules stay
    # in polyphones.json only, since title/author pinyin now has its own fields).
    for p in poems:
        body_text = "".join(l["text"] for l in p["lines"])
        p["polyphones"] = [
            {"anchor": r["anchor"], "pinyin": r["pinyin"], "why": r["why"]}
            for r in rules
            if r.get("id") == p["id"] and r["anchor"] in body_text
        ]

    save_json(POEMS, poems)
    save_json(RULES, rules)
    print("audit fixes applied:", len(poems), "poems,", len(rules), "rules")


if __name__ == "__main__":
    main()
