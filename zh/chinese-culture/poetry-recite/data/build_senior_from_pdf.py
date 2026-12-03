# -*- coding: utf-8 -*-
"""补入鲁迅《阿Q正传（节选）》、老舍《茶馆（节选）》（统编版选择性必修下册）。

来源：yuwen-docs docs 分支 11c 整册 PDF 的文字层（教育部组织编写，温儒敏总主编）。
两篇单篇 PDF 均为扫描件无文字层，故从整册 PDF 提取；字号过滤正文（12pt），
丢掉页眉页脚（9pt）与脚注上标（7pt），首末句锚点裁掉助读系统。
《茶馆》按剧本版式处理：台词顶格且以人物名开头者独立成段，续行（缩进约 47pt）
接上一段，避免被小说式缩进规则误判。幂等：标题已在库则跳过。
"""
import json
import re
import zipfile

import pymupdf

from build_prose_from_repo import norm, pinyin_array
from key_pinyin import build_key_chars
from senior_pinyin_rules import to_pinyin_array
from extract_prose_from_pdf import body_start_cut, clean_inline, heading_cut, page_lines

ZIP = "C:/Users/kelly/AppData/Local/Temp/yuwen-docs.zip"
PDF_NAME = "yuwen-docs/11c-高中选择性必修下册/普通高中教科书·语文选择性必修 下册.pdf"
OUT = "poems_senior_prose.json"
URL = "https://github.com/hantang/yuwen/tree/docs/11c-高中选择性必修下册"

SPEAKERS = """王利发 刘麻子 庞太监 唐铁嘴 康六 小牛儿 松二爷 黄胖子 宋恩子 常四爷
秦仲义 吴祥子 李三 老人 康顺子 二德子 乡妇 茶客甲 茶客乙 茶客丙 茶客丁
马五爷 小妞 茶房""".split()

LESSONS = [
    ("阿Q正传（节选）", "鲁迅", "高中选择性必修下册", 26, 32,
     "阿Q不独是姓名籍贯有些渺茫", "哈哈哈！”酒店里的人也九分得意的笑", False),
    ("茶馆（节选）", "老舍", "高中选择性必修下册", 61, 71,
     "幕启：这种大茶馆现在已经不见了", "——幕落", True),
]


def extract(doc, start, end, head, tail, play=False):
    raw = []
    for pno in range(start, end + 1):
        page = doc[pno]
        cut = body_start_cut(page) if pno == start else 0
        head_y, sidebar = heading_cut(page)
        rows = []
        for x0, y0, text in page_lines(page):
            if cut and y0 < cut:
                continue
            if head_y is not None and y0 >= head_y:
                continue
            if sidebar and x0 > 330:
                continue
            rows.append((x0, text))
        if not rows:
            continue
        page_left = min(x for x, _ in rows)
        for x0, text in rows:
            speaker = play and x0 - page_left <= 12 and any(text.startswith(s) for s in SPEAKERS)
            raw.append((page_left, x0, text, speaker))
    paras = []
    for page_left, x0, text, speaker in raw:
        text = clean_inline(text)
        if not text:
            continue
        indent = x0 - page_left
        new_para = (indent > 12) if not play else (speaker or (12 < indent < 40))
        if paras and not new_para:
            paras[-1] += text
        else:
            paras.append(text)
    start_i = next((i for i, p in enumerate(paras) if head in p), None)
    if start_i is None:
        raise SystemExit("找不到首句锚点：" + head)
    paras = paras[start_i:]
    paras[0] = paras[0][paras[0].index(head):]
    end_i = next((i for i, p in enumerate(paras) if tail in p), None)
    if end_i is None:
        raise SystemExit("找不到末句锚点：" + tail)
    cut = paras[end_i].index(tail) + len(tail)
    while cut < len(paras[end_i]) and paras[end_i][cut] in "。！？…”』」）】":
        cut += 1
    return paras[:end_i] + [paras[end_i][:cut]]


def main():
    items = json.load(open(OUT, encoding="utf-8"))
    existing = {norm(x["title"]) for x in items}
    ids = {x["id"] for x in items}
    key_chars = build_key_chars()
    with zipfile.ZipFile(ZIP) as z:
        doc = pymupdf.open(stream=z.read(PDF_NAME), filetype="pdf")
    added = []
    for title, author, stage, s, e, head, tail, play in LESSONS:
        if norm(title) in existing:
            print("跳过（已存在）", title)
            continue
        paras = extract(doc, s, e, head, tail, play)
        ident = "hP_" + re.sub(r"[^\w\u3400-\u9fff]", "", title)[:24]
        while ident in ids:
            ident += "_"
        ids.add(ident)
        item = {
            "id": ident, "title": title, "dynasty": "", "author": author,
            "stage": stage, "source": "课文", "url": URL,
            "titlePinyin": to_pinyin_array(title, "title"),
            "dynastyPinyin": [],
            "authorPinyin": to_pinyin_array(author, "author"),
            "lines": [{"text": t, "pinyin": pinyin_array(t)} for t in paras],
            "polyphones": [], "notes": {}, "vernacular": "",
        }
        count = sum(len(t) for t in paras)
        if count > 200:
            item["textMode"] = "long"
            item["pinyinMode"] = "key"
            for line in item["lines"]:
                line["pinyin"] = [v if c in key_chars else None
                                  for c, v in zip(line["text"], line["pinyin"])]
        items.append(item)
        added.append((title, len(paras), count))
    if added:
        with open(OUT, "w", encoding="utf-8") as f:
            json.dump(items, f, ensure_ascii=False, indent=1)
    print("共", len(items), "篇；新增", added)


if __name__ == "__main__":
    main()
