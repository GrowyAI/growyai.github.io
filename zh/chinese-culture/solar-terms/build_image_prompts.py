"""Build accurate image prompts from key_imagery data.

Correct pipeline: source text -> accurate subject description -> prompt -> API.
An accurate subject description uses visual terms the image model actually knows,
NOT Chinese-specific food names the model has never seen (e.g. "chunbing" -> pancake).

Two winning styles: minimalist flat / flat pastel.
Output: image-prompts.json (structured, for the batch generator).

This script does NOT call any API.
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent

# 准确的物品视觉描述：用图像模型熟悉的通用视觉概念，不用中国专有名词。
# key = "term_id::subject_zh"
# 立春「春饼卷鲜蔬」不常见且模型画不对 -> 完全去掉，只保留春卷。
ACCURATE = {
    # 春
    "lichun::东风解冻": "broken ice sheets floating on a river surface, thin cracks spreading through melting ice",
    "lichun::春饼春卷": "several uniform golden crispy deep-fried spring rolls of equal size, cylindrical rolled pastry, neatly arranged on a round plate on a simple table",
    "yushui::候雁北": "a flock of wild geese flying in formation",
    "yushui::草木萌动": "tender green shoots emerging from damp soil",
    "yushui::红枣粥": "a bowl of thick reddish-brown porridge with dates on a simple table",
    "jingzhe::桃始华": "pink peach blossoms blooming on a single branch, simple stylized flat shapes",
    "jingzhe::吃梨": "several fresh yellow pears in a small bowl on a simple table",
    "jingzhe::艾草": "a bundle of fresh green herb sprigs on a table",
    "chunfen::竖蛋": "a single white egg standing upright on a table",
    "chunfen::玄鸟至": "a swallow building a nest under the roof eaves",
    "chunfen::野苋菜春汤": "a bowl of clear green vegetable soup on a simple table",
    "qingming::青团": "round green glutinous rice cakes, smooth and glossy, on a small plate on a simple table",
    "qingming::风筝": "a diamond-shaped kite with a long tail and a thin flying string",
    "qingming::虹始见": "a faint rainbow in a clear sky after rain",
    "guyu::谷雨茶": "a cup of fresh green tea on a simple table",
    "guyu::香椿炒鸡蛋": "scrambled eggs mixed with chopped green leaves on a plate on a simple table",
    "guyu::牡丹花": "a large pink peony in full bloom",
    # 夏
    "lixia::五色饭": "a bowl of white rice mixed with colorful grains on a simple table",
    "lixia::蚯蚓出": "several earthworms crawling out of moist soil",
    "lixia::王瓜藤蔓": "a climbing green vine bearing small green oval melons with tendrils",
    "xiaoman::饱满麦穗": "several plump green unripe wheat ears",
    "xiaoman::一盘苦菜": "a plate of fresh leafy green vegetables on a simple table",
    "xiaoman::水车": "a wooden waterwheel beside a field",
    "mangzhong::青梅与梅子酒": "a bowl of green plums beside a jar of plum wine on a simple table",
    "mangzhong::金黄麦穗": "several ripe golden wheat ears",
    "mangzhong::青绿秧苗": "a bundle of young green rice seedlings",
    "xiazhi::蝉始鸣": "a dark brown cicada resting on a thick tree trunk",
    "xiazhi::夏至面": "a bowl of fresh wheat noodles on a simple table",
    "xiazhi::折扇": "an open folding fan",
    "xiaoshu::一碗新米": "a bowl of freshly cooked white rice on a simple table",
    "xiaoshu::莲藕": "several round slices of fresh lotus root on a plate on a simple table",
    "xiaoshu::晒伏": "clothes and books spread out to dry in the sun",
    "dashu::烧仙草": "a bowl of dark brown jelly dessert cubes on a simple table",
    "dashu::大雨时行": "a sudden summer thunderstorm with dark clouds and heavy rain",
    "dashu::枯草中的萤火虫": "fireflies glowing above a wide flat field of dry withered grass covering the ground",
    # 秋
    "liqiu::啃秋西瓜": "a freshly cut watermelon with red flesh on a simple table",
    "liqiu::晒秋": "red chili peppers and yellow corn cobs laid out to dry",
    "liqiu::草叶露珠": "crystal dewdrops on green grass leaves",
    "chushu::荷花灯": "a pink lotus flower lantern floating on a river",
    "chushu::烤鸭": "a whole roasted duck on a plate on a simple table",
    "chushu::金黄稻穗": "several ripe golden rice ears",
    "bailu::清晨露珠": "crystal dewdrops on grass leaves in early morning light",
    "bailu::白露茶": "a cup of pale yellow tea on a simple table",
    "bailu::龙眼": "a small bowl of fresh longans on a simple table",
    "qiufen::竖鸡蛋": "a single egg standing upright on a table",
    "qiufen::风筝": "a diamond-shaped kite with a long tail and a thin flying string",
    "qiufen::竹签串汤圆": "small white rice balls threaded on bamboo skewers on a simple table",
    "hanlu::金黄菊花": "several golden chrysanthemum flowers in bloom",
    "hanlu::菊花茶": "a cup of pale yellow chrysanthemum tea on a simple table",
    "hanlu::螃蟹": "a cooked crab on a plate on a simple table",
    "shuangjiang::熟柿子": "several ripe orange persimmons on a simple table",
    "shuangjiang::白萝卜": "a fresh white radish with green leaves",
    "shuangjiang::结霜黄叶": "yellow leaves covered with a thin layer of white frost",
    # 冬
    "lidong::一盘饺子": "a plate of half-moon shaped dumplings with crimped pleated edges on a simple table",
    "lidong::池塘薄冰": "a thin layer of ice forming on a pond surface",
    "lidong::储藏冬菜": "Chinese cabbages and radishes stored indoors",
    "xiaoxue::枝头薄雪": "a light dusting of snow on bare tree branches",
    "xiaoxue::腊肉香肠": "cured meat and sausages hanging under the eaves",
    "xiaoxue::糍粑": "soft white glutinous rice cakes on a plate on a simple table",
    "daxue::红薯粥": "a bowl of warm sweet potato porridge on a simple table",
    "daxue::腌肉年货": "pieces of cured meat hanging to dry",
    "daxue::冰封河面": "a frozen river covered with snow",
    "dongzhi::一盘饺子": "a plate of half-moon shaped dumplings with crimped pleated edges on a simple table",
    "dongzhi::一碗汤圆": "a bowl of round white rice balls on a simple table",
    "xiaohan::菜饭": "a bowl of rice cooked with green vegetables and cured meat on a simple table",
    "xiaohan::红色窗花": "red paper-cut decorations on a window pane, no letters",
    "xiaohan::春联": (
        "a pair of red paper spring couplet scrolls lying flat on a simple table, "
        "black Chinese calligraphy written on them, the upper scroll reads "
        "\"天增岁月人增寿\" and the lower scroll reads \"春满乾坤福满门\", "
        "antithetical couplet"
    ),
    "dahan::年糕": "soft white rice cakes on a plate on a simple table",
    "dahan::厚实冰层": "thick solid ice on a frozen lake surface",
}

# 分层方案：A = SVG 手工（模型翻车/需写字/中式白色米糕），B = 模型淡彩 + SVG 双路对比。
# C 层 6 条（模型无概念或场景杂）不生成图片，直接从输出剔除。
TIER_A = {
    "lichun::春饼春卷", "qingming::风筝", "qiufen::风筝",
    "xiaohan::春联", "xiaohan::红色窗花",
    "lidong::一盘饺子", "dongzhi::一盘饺子", "dongzhi::一碗汤圆",
    "qiufen::竹签串汤圆", "xiaoxue::糍粑", "dahan::年糕", "xiaoshu::莲藕",
}
TIER_C = {
    "lixia::五色饭", "dashu::烧仙草", "xiaoshu::晒伏",
    "lidong::储藏冬菜", "xiaoxue::腊肉香肠", "daxue::腌肉年货",
}

STYLE_PREFIX = {
    "flat": "Minimalist flat vector illustration of {subject}, clean solid colors, warm off-white background, {text_rule}.",
    "pastel": "Flat pastel illustration of {subject}, soft muted colors, simple stylized flat shapes, minimal realistic detail, warm off-white background, {text_rule}.",
}

# 春联必须带文字：对联的灵魂就是对仗文字，空 surface 不符合常识。
# 其余意象一律 no text，避免模型生成乱码汉字。
TEXT_REQUIRED = {"xiaohan::春联"}


def text_rule(key):
    return ("write the Chinese characters exactly as specified, no other text"
            if key in TEXT_REQUIRED else "no text")


def main():
    terms = json.loads((ROOT / "solar-terms.json").read_text(encoding="utf-8"))
    items = []
    missing = []
    for t in terms:
        for c in t["key_imagery"]:
            key = "%s::%s" % (t["id"], c["subject_zh"])
            if key in TIER_C:
                continue
            if key not in ACCURATE:
                missing.append(key)
                continue
            subject = ACCURATE[key]
            rule = text_rule(key)
            items.append({
                "id": t["id"],
                "term_zh": t["name_zh"],
                "subject_zh": c["subject_zh"],
                "scene_en": c["scene_en"],
                "tier": "A" if key in TIER_A else "B",
                "subject_accurate": subject,
                "text_required": key in TEXT_REQUIRED,
                "prompt_flat": STYLE_PREFIX["flat"].format(subject=subject, text_rule=rule),
                "prompt_pastel": STYLE_PREFIX["pastel"].format(subject=subject, text_rule=rule),
            })
    assert not missing, "missing accurate descriptions: %s" % missing

    out = ROOT / "image-prompts.json"
    out.write_text(json.dumps(items, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("wrote %s (%d items)" % (out, len(items)))


if __name__ == "__main__":
    main()
