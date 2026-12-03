# -*- coding: utf-8 -*-
"""从 hantang/yuwen docs 分支 zip 生成初中/高中「其他课文」数据。

只取 text/*.md（统编版原文），排除 index 与「语文园地」等；
按 copyright.json 过滤版权，按「必背古诗文」篇名去重，长文只标重点拼音。
"""
import json
import re
import unicodedata
import zipfile
from pathlib import Path
from pypinyin import pinyin, Style
from key_pinyin import build_key_chars

ZIP = Path("C:/Users/kelly/AppData/Local/Temp/yuwen-docs.zip")
JUNIOR_PREFIX = ("07", "08", "09")
SENIOR_PREFIX = ("10", "11")
CJK = re.compile(r"[\u3400-\u9fff]")

# 已在「必背古诗文」板块的篇名（按统编标题归一化后精确匹配）
JIANGU = set("""观沧海 次北固山下 闻王昌龄左迁龙标遥有此寄 天净沙·秋思 咏雪 陈太丘与友期行
论语十二章 诫子书 狼 小圣施威降大圣 穿井得一人 杞人忧天 木兰诗 孙权劝学 卖油翁 陋室铭 爱莲说
活板 三峡 答谢中书书 记承天寺夜游 与朱元思书 富贵不能淫 得道多助失道寡助 生于忧患死于安乐 愚公移山 周亚夫军细柳
桃花源记 小石潭记 核舟记 关雎 蒹葭 北冥有鱼 虽有嘉肴 大道之行也 马说 石壕吏 茅屋为秋风所破歌 卖炭翁
岳阳楼记 醉翁亭记 湖心亭看雪 曹刿论战 邹忌讽齐王纳谏 陈涉世家 出师表 鱼我所欲也 唐雎不辱使命 送东阳马生序""".split())
JIANGU |= set("""沁园春·长沙 芣苢 插秧歌 短歌行 归园田居·其一 梦游天姥吟留别 登高 琵琶行并序
念奴娇·赤壁怀古 永遇乐·京口北固亭怀古 声声慢·寻寻觅觅 劝学 师说 赤壁赋 登泰山记 静女 涉江采芙蓉
虞美人·春花秋月何时了 鹊桥仙·纤云弄巧 子路曾皙冉有公西华侍坐 齐桓晋文之事 庖丁解牛 烛之武退秦师 鸿门宴
窦娥冤 谏逐客书 与妻书 促织 谏太宗十思疏 答司马谏议书 阿房宫赋 六国论 大学之道 人皆有不忍之心
老子四章 五石之瓠 兼爱 无衣 春江花月夜 将进酒 屈原列传 苏武传 过秦论 五代史伶官传序 氓 离骚 孔雀东南飞
蜀道难 蜀相 望海潮·东南形胜 扬州慢·淮左名都 陈情表 项脊轩志 兰亭集序 归去来兮辞 种树郭橐驼传 石钟山记""".split())


def norm(s):
    return re.sub(r"[^\u3400-\u9fff]", "", unicodedata.normalize("NFKC", s or ""))


def parse_md(raw):
    body = raw
    # frontmatter 内的 tip 块可能夹着缩进的 "---"，不能用 split('---', 2)
    body = re.sub(r"^---\n[\s\S]*?\n---\n", "", body, count=1)
    title = ""
    author = ""
    m = re.search(r'^title:\s*"([^"]*)"', raw, re.M)
    if m:
        title = m.group(1)
    m = re.search(r'^author:\s*"([^"]*)"', raw, re.M)
    if m:
        author = m.group(1)
    # 行内脚注标记 [^1-a]；脚注定义块在下面按原始 block 判断后整块丢弃
    # 页码单独成行时会把一段切成两段（如「小玩/128/意儿」），先就地接回去
    body = re.sub(r"(?<=[^。！？…”』」）\)])\n\s*\d{1,4}\s*\n\s*\n?", "", body)
    lines = []
    for block in re.split(r"\n\s*\n", body):
        block = block.strip()
        if not block:
            continue
        # 脚注定义整块跳过（含续行，不可一路删到文末）
        if re.match(r"^\[\^[^\]]+\]:", block):
            continue
        block = re.sub(r"\[\^[^\]]+\]", "", block)
        # 版式残留：注释块、签名 div、HTML 标签、Markdown 注释
        block = re.sub(r"<!--[\s\S]*?-->", "", block)
        block = re.sub(r'<div[^>]*article-signature[^>]*>[\s\S]*?</div>', "", block)
        # 题注式成文日期 div（如「（1939年12月21日）」）单独成段时非正文，整块丢弃；
        # 仅匹配全角括号 + 阿拉伯数字年月日，避免误删「1856年4月14日在伦敦」等正文行
        if re.fullmatch(r'<div class="article-date"[^>]*>\s*（\d{4}年\d{1,2}月\d{1,2}日）\s*</div>', block):
            continue
        block = re.sub(r"</?(?:p|div|br|span|strong|em)[^>]*>", "", block)
        parts = []
        for x in block.split("\n"):
            x = re.sub(r"^#{1,6}\s*", "", x.strip())      # 剧本场次标题
            x = re.sub(r"^>+\s*", "", x)                  # 引文
            x = x.replace("*", "")                        # 剧本舞台提示的强调
            x = re.sub(r"\s+", " ", x).strip()
            if not x:
                continue
            if re.fullmatch(r"[\d\s.、\-—]+", x):          # 页码、分隔线
                continue
            parts.append(x)
        text = "".join(parts)
        if not text:
            continue
        # 单元导语、助读系统等非正文
        if text.startswith(("◎", "导读", "单元", "阅读提示", "思考探究", "积累拓展",
                            "读读写写", "活动·探究", "名著导读", "课外古诗词")):
            continue
        if norm(text) == norm(title) and len(text) <= len(title) + 4:
            continue
        if re.fullmatch(r"[\d\s.、\-]+", text):
            continue
        if len(text) < 2:
            continue
        lines.append(text)
    return title, author, lines


def pinyin_array(text):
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


def load_copyright():
    cfg = json.load(open("copyright.json", encoding="utf-8"))
    return cfg["publicDomainDeathYearMax"], cfg.get("knownDeathYears", {})


# 教材原文 frontmatter 多数未写作者，按篇名补常见作者（仅用于版权判定）
AUTHOR_BY_TITLE = {
    "春": "朱自清", "济南的冬天": "老舍", "雨的四季": "刘湛秋", "从百草园到三味书屋": "鲁迅",
    "再塑生命的人": "海伦·凯勒", "往事依依": "于漪", "荷叶·母亲": "冰心", "金色花": "泰戈尔",
    "散步": "莫怀戚", "秋天的怀念": "史铁生", "大雁归来": "利奥波德", "我的白鸽": "陈忠实",
    "猫": "郑振铎", "女娲造人": "袁珂", "皇帝的新装": "安徒生", "回忆我的母亲": "朱德",
    "列夫·托尔斯泰": "茨威格", "山地回忆": "孙犁", "老山界": "陆定一",
    "我为什么而活着": "罗素", "永久的生命": "严文井", "假如生活欺骗了你": "普希金",
    "未选择的路": "弗罗斯特", "说和做": "臧克家", "回忆鲁迅先生（节选）": "萧红",
    "纪念白求恩": "毛泽东", "列夫·托尔斯泰": "茨威格", "说和做": "臧克家", "邓稼先": "杨振宁",
    "台阶": "李森祥", "山地回忆": "孙犁", "阿长与《山海经》": "鲁迅", "土地的誓言": "端木蕻良",
    "老山界": "陆定一", "谁是最可爱的人": "魏巍", "黄河颂": "光未然", "井冈翠竹": "袁鹰",
    "假如生活欺骗了你": "普希金", "未选择的路": "弗罗斯特", "紫藤萝瀑布": "宗璞",
    "太空一日": "杨利伟", "带上她的眼睛": "刘慈欣", "蛟龙探海": "许晨", "有为有不为": "季羡林",
    "青春之光": "欧阳黔森", "驿路梨花": "彭荆风", "回忆鲁迅先生（节选）": "萧红",
    "天上有颗南仁东星": "王宏甲", "美丽的颜色": "艾芙·居里", "藤野先生": "鲁迅",
    "中国石拱桥": "茅以昇", "人民英雄永垂不朽": "周定舫", "梦回繁华": "毛宁", "苏州园林": "叶圣陶",
    "我为什么而活着": "罗素", "永久的生命": "严文井", "昆明的雨": "汪曾祺", "白杨礼赞": "茅盾",
    "背影": "朱自清", "峨日朵雪峰之侧": "昌耀", "立在地球边上放号": "郭沫若", "红烛": "闻一多",
    "致云雀": "雪莱", "哦，香雪": "铁凝", "百合花": "茹志鹃", "故都的秋": "郁达夫",
    "荷塘月色": "朱自清", "我与地坛（节选）": "史铁生", "喜看稻菽千重浪": "钟南山",
    "心有一团火，温暖众人心": "林为民", "探界者钟扬": "叶雨婷", "以工匠精神雕琢时代品质": "李斌",
    "乡土中国": "费孝通", "词义": "叶圣陶", "语言的演变": "吕叔湘", "上图书馆": "王佐良",
    "读书：目的和前提": "黑塞", "反对党八股（节选）": "毛泽东", "拿来主义": "鲁迅",
    "节日与文化": "钟敬文", "访谈法": "叶圣陶", "调查的技术": "毛泽东",
    "红楼梦": "曹雪芹", "一名物理学家的教育历程": "加来道雄", "青蒿素": "叶洪涛",
    "中国建筑的特征": "梁思成", "说木叶": "林庚", "哈姆莱特（节选）": "莎士比亚",
    "雷雨（节选）": "曹禺", "在《人民报》创刊纪念会上的演说": "马克思",
    "在马克思墓前的讲话": "恩格斯", "林教头风雪山神庙": "施耐庵", "装在套子里的人": "契诃夫",
    "变形记（节选）": "卡夫卡", "祝福": "鲁迅", "不同媒介的语言特征与网络语言的发展": "教育部",
    "传播媒介变迁的社会影响": "张国良", "涵养媒介素质，才有最美和声": "人民日报",
}

# 版权过滤按作者逝世年（仅列已知）；未在表中的近现代作者一律保守排除
DEATH = {
    "朱自清": 1948, "老舍": 1966, "鲁迅": 1936, "海伦·凯勒": 1968, "泰戈尔": 1941,
    "利奥波德": 1948, "安徒生": 1875, "毛泽东": 1976, "茨威格": 1942, "臧克家": 2004,
    "陆定一": 1996, "魏巍": 2008, "光未然": 2002, "普希金": 1837, "弗罗斯特": 1963,
    "罗素": 1970, "严文井": 2005, "茅盾": 1981, "萧红": 1942, "艾芙·居里": 2007,
    "郁达夫": 1945, "雪莱": 1822, "郭沫若": 1978, "闻一多": 1946, "费孝通": 2005,
    "吕叔湘": 2004, "黑塞": 1962, "莎士比亚": 1616, "马克思": 1883, "恩格斯": 1895,
    "施耐庵": 1372, "契诃夫": 1904, "卡夫卡": 1924, "曹雪芹": 1763,
    "伊索": -300, "安徒生": 1875, "罗贯中": 1400, "吴敬梓": 1754,
    "郑振铎": 1958, "海伦·凯勒": 1968, "利奥波德": 1948, "茨威格": 1942,
    "陆定一": 1996, "弗罗斯特": 1963,
}
EXCLUDE_AUTHORS = {
    "刘湛秋", "于漪", "冰心", "莫怀戚", "史铁生", "陈忠实", "朱德", "杨振宁",
    "李森祥", "端木蕻良", "袁鹰", "宗璞", "杨利伟", "刘慈欣", "许晨", "季羡林",
    "欧阳黔森", "彭荆风", "王宏甲", "王佐良", "叶圣陶", "毛宁", "周定舫", "汪曾祺",
    "昌耀", "铁凝", "茹志鹃", "钟南山", "林为民", "叶雨婷", "李斌", "钟敬文",
    "叶洪涛", "梁思成", "林庚", "曹禺", "习近平", "新华社", "人民日报",
}
# 明确公有领域（佚名寓言、古典名著节选、外国古典译本等）
PUBLIC_DOMAIN_TITLES = {
    "赫耳墨斯和雕像者", "蚊子和狮子", "皇帝的新装", "金色花", "女娲造人", "猫",
    "红楼梦", "林教头风雪山神庙", "装在套子里的人", "变形记（节选）",
    "哈姆莱特（节选）", "在《人民报》创刊纪念会上的演说", "在马克思墓前的讲话",
    "一棵小桃树", "伟大的悲剧", "最后一课", "我的叔叔于勒", "海燕",
    "孔乙己", "变色龙", "简·爱", "昆虫记",
}


# 用户 2026-12-03 明确确认纳入的两篇（作者逝世 1976，恰满 50 年临界）。
# 策略 A 默认 ≤1975，此处按用户决定对这两篇单独放行；重跑本脚本不会被过滤掉。
FORCE_INCLUDE_TITLES = {"纪念白求恩", "回忆我的母亲"}


def copyright_ok(title, author):
    if title in FORCE_INCLUDE_TITLES:
        return True
    a = author or AUTHOR_BY_TITLE.get(title, "")
    if a in DEATH:
        return DEATH[a] <= 1975
    if a in EXCLUDE_AUTHORS:
        return False
    if title in PUBLIC_DOMAIN_TITLES:
        return True
    # 未标注作者且不在已知表：保守排除
    return False


def main():
    cfg = json.load(open("copyright.json", encoding="utf-8"))
    cutoff = cfg["publicDomainDeathYearMax"]
    key_chars = build_key_chars()
    z = zipfile.ZipFile(ZIP)
    folders = [n.split("/")[1] for n in z.namelist()
               if n.startswith("yuwen-docs/") and "/" in n[11:]]
    folders = sorted(set(f for f in folders if re.match(r"^(07|08|09|10|11)", f)))

    all_items = []
    for folder in folders:
        prefix = folder[:2]
        names = [n for n in z.namelist()
                 if n.startswith("yuwen-docs/" + folder + "/text/")
                 and n.endswith(".md") and not n.endswith("/index.md")]
        for n in names:
            raw = z.read(n).decode("utf-8")
            title, author, lines = parse_md(raw)
            name = n.split("/")[-1][:-3]
            title = title or name
            title = re.sub(r"^[※*＊]+\s*", "", title).strip()
            if not lines:
                continue
            if norm(title) in {norm(x) for x in JIANGU}:
                continue
            if not copyright_ok(title, author):
                continue
            char_count = sum(len(x) for x in lines)
            if char_count < 30:
                continue
            stage = folder.split("-", 1)[1]
            item = {
                "id": ("j" if prefix in JUNIOR_PREFIX else "h") +
                      ("P" if prefix in JUNIOR_PREFIX else "P") + "_" + re.sub(r"\W", "", name)[:24],
                "title": title,
                "dynasty": "",
                "author": author or AUTHOR_BY_TITLE.get(title, "佚名"),
                "stage": stage,
                "source": "课文",
                "url": "https://github.com/hantang/yuwen/tree/docs/" + folder + "/text",
                "titlePinyin": [None] * len(title),
                "dynastyPinyin": [],
                "authorPinyin": [],
                "lines": [{"text": t, "pinyin": pinyin_array(t)} for t in lines],
                "polyphones": [], "notes": {}, "vernacular": "",
            }
            from senior_pinyin_rules import to_pinyin_array as hp
            item["titlePinyin"] = hp(title, "title")
            item["authorPinyin"] = hp(item["author"], "author")
            if char_count > 200:
                item["textMode"] = "long"
                item["pinyinMode"] = "key"
                key_chars_here = key_chars
                for line in item["lines"]:
                    line["pinyin"] = [v if c in key_chars_here else None
                                      for c, v in zip(line["text"], line["pinyin"])]
            all_items.append(item)

    junior = [x for x in all_items if x["id"].startswith("j")]
    senior = [x for x in all_items if x["id"].startswith("h")]
    for fn, items in [("poems_junior_prose.json", junior), ("poems_senior_prose.json", senior)]:
        with open(fn, "w", encoding="utf-8") as f:
            json.dump(items, f, ensure_ascii=False, indent=1)
        print("wrote", fn, len(items), "chars",
              sum(sum(len(l["text"]) for l in x["lines"]) for x in items))
        for x in items[:50]:
            print(" ", x["title"], "|", x["author"], "|", x["stage"])


if __name__ == "__main__":
    main()
