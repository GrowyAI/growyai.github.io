# -*- coding: utf-8 -*-
"""统编版语文教材（小学 1 上—高中选必下）课文清单盘点。

数据源：hantang/yuwen docs 分支 zip 中每册的 toc.tsv（教材目录）。
只做盘点与缺口统计，不写页面数据。

用法：python inventory_textbook.py
"""
import json
import re
import zipfile
from pathlib import Path

ZIP = Path("C:/Users/kelly/AppData/Local/Temp/yuwen-docs.zip")
OUT = Path("TEXTBOOK_INVENTORY.md")
CJK = re.compile(r"[\u3400-\u9fff]")

# 古典篇目识别：标题含这些词，基本就是古诗文课
CLASSICAL_TITLE = re.compile(
    "古诗|诗词|诗三首|诗五首|诗二首|诗四首|词三首|诵读|论语|孟子|庄子|礼记|"
    "左传|战国策|世说新语|寓言|文言|古文|赋|三峡|与朱元思|马说|陋室铭|爱莲说|"
    "核舟记|桃花源|小石潭|岳阳楼|醉翁亭|湖心亭|出师表|曹刿|邹忌|陈涉|送东阳|"
    "劝学|师说|赤壁赋|登泰山|古人谈读书|少年中国说|两小儿辩日|精卫填海|司马光|"
    "守株待兔|自相矛盾|杨氏之子|伯牙|书戴嵩画牛|学弈|囊萤夜读|铁杵成针|"
    "王戎不取道旁李|诗经|离骚|孔雀东南飞|氓|蜀道难|蜀相|望海潮|扬州慢|"
    "陈情表|项脊轩志|兰亭集序|归去来兮辞|种树郭橐驼传|石钟山记|"
    "子路|庖丁解牛|齐桓晋文之事|烛之武|鸿门宴|谏逐客|答司马谏议|谏太宗|六国论|"
    "阿房宫赋|促织|窦娥冤|屈原列传|苏武传|过秦论|五代史|大学之道|人皆有不忍|"
    "老子|五石之瓠|兼爱|无衣|春江花月夜|将进酒|锦瑟|燕歌行|李凭箜篌引|书愤|"
    "拟行路难|客至|登快阁|临安春雨|静女|涉江采芙蓉|虞美人|鹊桥仙|"
    "观沧海|次北固山下|天净沙|咏雪|陈太丘|诫子书|狼|孙权劝学|卖油翁|活板|"
    "答谢中书书|记承天寺夜游|富贵不能淫|得道多助|生于忧患|愚公移山|周亚夫|"
    "关雎|蒹葭|北冥有鱼|虽有嘉肴|大道之行|石壕吏|茅屋|卖炭翁|醉翁|"
    "出塞|凉州词|夏日绝句|别董大|四时田园|宿新市|清平乐|芙蓉楼|塞下曲|墨梅|"
    "独坐敬亭山|浪淘沙|稚子弄冰|村晚|游子吟|鸟鸣涧|从军行|闻官军|己亥杂诗|"
    "示儿|题临安邸|山居秋暝|枫桥夜泊|早春呈水部|迢迢牵牛星|寒食|马诗|石灰吟|竹石|"
    "采薇|春夜喜雨|泊船瓜洲|秋思|长相思|七律|卜算子|浣溪沙|西江月|忆江南|"
    "咏鹅|悯农|静夜思|春晓|赠汪伦|小池|梅花|敕勒歌|池上|村居|咏柳|晓出净慈寺|"
    "绝句|望庐山瀑布|夜宿山寺|江雪|山行|赠刘景文|九月九日|望天门山|饮湖上|望洞庭|"
    "早发白帝城|采莲曲|元日|清明|惠崇春江|三衢道中|滁州西涧|大林寺|暮江吟|题西林壁|"
    "雪梅|嫦娥|蜂|画|江南|登鹳雀楼|望天门|秋夕|夜书所见|舟夜书所见|"
    "十五从军征|白雪歌送|南乡子|过零丁洋|山坡羊|咸阳城东楼|无题|丑奴儿|"
    "沁园春|赤壁怀古|永遇乐|声声慢|念奴娇|短歌行|归园田居|梦游天姥|琵琶行|登高|"
    "芣苢|插秧歌|峨日朵|致云雀|红烛|立在地球边上"
)
# 明显是现代文（即使标题像古诗文）
MODERN_OVERRIDE = {"少年中国说（节选）", "古人谈读书"}


def load_volumes(z):
    names = z.namelist()
    vols = sorted({
        n.split("/")[1] for n in names
        if n.startswith("yuwen-docs/") and n.count("/") >= 2
        and re.match(r"^\d{2}[a-z]?-", n.split("/")[1])
    })
    return vols


def parse_toc(text):
    """返回 [(序号, 标题, 作者)]，按目录表头定位列。"""
    rows = [ln.split("\t") for ln in text.splitlines() if ln.strip()]
    if not rows:
        return []
    head = [c.strip() for c in rows[0]]
    def col(name, default):
        return head.index(name) if name in head else default
    i_idx = col("序号", 1)
    i_title = col("课文", 2)
    i_author = col("作者", 3)
    out = []
    for r in rows[1:]:
        while len(r) <= max(i_idx, i_title, i_author):
            r.append("")
        idx, title = r[i_idx].strip(), r[i_title].strip()
        author = r[i_author].strip()
        if not re.match(r"^\d+$", idx) or not title:
            continue
        title = title.replace("※", "").strip()
        if title in ("语文园地", "快乐读书吧", "阅读综合实践", "识字表", "写字表", "词语表"):
            continue
        out.append((int(idx), title, author))
    return out


def md_titles(z, vol):
    """该册 text/*.md 的标题集合，用于判断文本是否已到手。"""
    pre = f"yuwen-docs/{vol}/text/"
    got = set()
    for n in z.namelist():
        if n.startswith(pre) and n.endswith(".md") and not n.endswith("/index.md"):
            got.add(n.split("/")[-1][:-3].replace("※", "").strip())
            raw = z.read(n).decode("utf-8", "replace")
            m = re.search(r'^title:\s*"([^"]*)"', raw, re.M)
            if m:
                got.add(m.group(1).replace("※", "").strip())
    return got


def is_classical(title, author):
    if title in MODERN_OVERRIDE:
        return False
    return bool(CLASSICAL_TITLE.search(title))


def main():
    z = zipfile.ZipFile(ZIP)
    vols = load_volumes(z)
    lines = ["# 统编版语文教材课文盘点", "",
             "数据源：`hantang/yuwen` docs 分支每册 `toc.tsv`（教材目录页）。",
             "用途：核对「必背古诗文」与「其他课文」两个板块的真实规模，定位采集缺口。", ""]
    grand = dict(lesson=0, classical=0, modern=0, has_text=0, no_text=0)
    detail = {}
    for vol in vols:
        p = f"yuwen-docs/{vol}/toc.tsv"
        if p not in z.namelist():
            continue
        lessons = parse_toc(z.read(p).decode("utf-8", "replace"))
        got = md_titles(z, vol)
        classical = [x for x in lessons if is_classical(x[1], x[2])]
        modern = [x for x in lessons if not is_classical(x[1], x[2])]
        has = [x for x in lessons if x[1] in got]
        grand["lesson"] += len(lessons)
        grand["classical"] += len(classical)
        grand["modern"] += len(modern)
        grand["has_text"] += len(has)
        grand["no_text"] += len(lessons) - len(has)
        detail[vol] = dict(
            lesson=len(lessons), classical=len(classical), modern=len(modern),
            has_text=len(has), modern_titles=[x[1] for x in modern],
        )
        lines.append(f"## {vol}")
        lines.append("")
        lines.append(f"- 课数 **{len(lessons)}**：古诗文 {len(classical)}，现代文 {len(modern)}")
        lines.append(f"- 已有逐篇 md 文本：{len(has)} / {len(lessons)}")
        if modern:
            lines.append("- 现代文篇目：" + "、".join(x[1] for x in modern))
        lines.append("")
    lines.append("## 合计")
    lines.append("")
    lines.append(f"- 课数 **{grand['lesson']}**：古诗文 {grand['classical']}，现代文 {grand['modern']}")
    lines.append(f"- 已有逐篇 md：{grand['has_text']}，仅整册 PDF：{grand['no_text']}")
    OUT.write_text("\n".join(lines), encoding="utf-8")
    print(json.dumps(grand, ensure_ascii=False))
    print("written", OUT)
    for v in vols:
        if v in detail:
            d = detail[v]
            print(f"{v:22s} 课={d['lesson']:3d} 文={d['modern']:3d} md={d['has_text']:3d}")


if __name__ == "__main__":
    main()
