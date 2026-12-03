# -*- coding: utf-8 -*-
"""初中数据拼音校正规则（A2 + A3）。

header：题注（标题 / 朝代 / 作者）逐字校正。
body：正文逐字校正，按 (篇目 id, 锚点短语, 锚点内偏移, 正确读音) 描述；
      锚点在同一篇内出现几次就校正几次。

这些规则由人工核对教材常见读音得出，构建时统一应用，避免重新生成数据时回退。
"""

from pypinyin import pinyin, Style
import re

CJK = re.compile(r"[\u3400-\u9fff]")

# (字段, 原文) -> {字符下标: 正确读音}
HEADER_OVERRIDES = {
    ("title", "诫子书"): {1: "zǐ"},
    ("title", "小圣施威降大圣"): {4: "xiáng"},
    ("title", "泊秦淮"): {0: "bó"},
    ("title", "卜算子·黄州定慧院寓居作"): {0: "bǔ", 2: "zǐ"},
    ("title", "卜算子·咏梅"): {0: "bǔ", 2: "zǐ"},
    ("title", "子衿"): {0: "zǐ"},
    ("title", "庄子与惠子游于濠梁之上"): {1: "zǐ", 4: "zǐ"},
    ("author", "刘长卿"): {1: "cháng"},
    ("author", "岑参"): {1: "shēn"},
    ("author", "孔子及其弟子"): {1: "zǐ"},
    ("author", "孟子"): {1: "zǐ"},
    ("author", "孟子及其弟子"): {1: "zǐ"},
    ("author", "列子"): {1: "zǐ"},
    ("author", "《列子》"): {2: "zǐ"},
    ("author", "陈子昂"): {1: "zǐ"},
}

# (篇目 id, 锚点, 锚点内偏移, 正确读音)
BODY_OVERRIDES = [
    ("j7上_6", "不亦说乎", 1, "yuè"),
    ("j7上_6", "逝者如斯夫", 4, "fú"),
    ("j7上_8", "夫君子之行", 0, "fú"),
    ("j7上_8", "夫学须静也", 0, "fú"),
    ("j7上_8", "非淡泊", 2, "bó"),
    ("j7上_8", "遂成枯落", 0, "suì"),
    ("j7上_8", "穷庐", 1, "lú"),
    ("j7上_9", "苫蔽成丘", 0, "shàn"),
    ("j7下_23", "自矜", 1, "jīn"),
    ("j7下_24", "调素琴", 0, "tiáo"),
    ("j7下_24", "案牍", 1, "dú"),
    ("j7下_24", "诸葛庐", 2, "lú"),
    ("j7下_25", "甚蕃", 1, "fán"),
    ("j7下_25", "予", 0, "yú"),
    ("j7下_25", "鲜有闻", 0, "xiǎn"),
    ("j7下_22", "著我旧时裳", 0, "zhuó"),
    ("j7下_22", "著我旧时裳", 4, "cháng"),
    ("j7下_22", "扑朔", 1, "shuò"),
    ("j8上_40", "属引凄异", 0, "zhǔ"),
    ("j8上_40", "泪沾裳", 2, "cháng"),
    ("j8上_49", "夫环而攻之", 0, "fú"),
    ("j8上_51", "傅说", 1, "yuè"),
    ("j8上_51", "曾益其所不能", 0, "zēng"),
    ("j8上_51", "拂士", 0, "bì"),
    ("j8上_52", "荷担者", 0, "hè"),
    ("j8上_52", "亡以应", 0, "wú"),
    ("j8下_68", "悄怆幽邃", 0, "qiǎo"),
    ("j8下_68", "悄怆幽邃", 1, "chuàng"),
    ("j8下_77", "幽咽", 1, "yè"),
    ("j8下_78", "怒号", 1, "háo"),
    ("j9上_89", "属予作文", 0, "zhǔ"),
    ("j9上_89", "樯倾楫摧", 2, "jí"),
    ("j9上_89", "岸芷汀兰", 2, "tīng"),
    ("j9上_95", "肉食者鄙", 3, "bǐ"),
    ("j9上_95", "小信未孚", 3, "fú"),
    ("j9上_96", "窥镜", 0, "kuī"),
    ("j9上_96", "吾孰与徐公美", 1, "shú"),
    ("j9上_96", "王之蔽甚矣", 2, "bì"),
    ("j9上_98", "妄自菲薄", 2, "fěi"),
    ("j9上_98", "陟罚臧否", 3, "pǐ"),
    ("j9上_98", "郭攸之", 2, "yōu"),
    ("j9上_98", "费祎", 1, "yī"),
    ("j9上_98", "裨补阙漏", 2, "quē"),
    ("j9上_98", "斟酌损益", 1, "zhuó"),
    ("j9下_114", "俟其欣悦", 0, "sì"),
    ("j9下_114", "容臭", 1, "xiù"),
    ("j9下_114", "缊袍敝衣", 0, "yùn"),
]


def to_pinyin_array(text: str, field: str) -> list:
    """生成与字符串等长的拼音数组，标点为 None。"""
    out = [None] * len(text)
    chars = [c for c in text if CJK.match(c)]
    if not chars:
        return out
    vals = [p[0] for p in pinyin("".join(chars), style=Style.TONE, heteronym=False)]
    it = iter(vals)
    for i, c in enumerate(text):
        if CJK.match(c):
            out[i] = next(it)
    for i, value in HEADER_OVERRIDES.get((field, text), {}).items():
        if i < len(out):
            out[i] = value
    return out


def apply_body_fixes(poems: list) -> int:
    """按锚点把正确读音写回正文；返回实际改写次数。"""
    changed = 0
    by_id = {p["id"]: p for p in poems}
    for pid, anchor, offset, expected in BODY_OVERRIDES:
        p = by_id.get(pid)
        if not p:
            continue
        for line in p["lines"]:
            start = 0
            while True:
                pos = line["text"].find(anchor, start)
                if pos < 0:
                    break
                idx = pos + offset
                if idx < len(line["pinyin"]) and line["pinyin"][idx] != expected:
                    line["pinyin"][idx] = expected
                    changed += 1
                start = pos + 1
    return changed
