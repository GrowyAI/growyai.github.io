# -*- coding: utf-8 -*-
"""从统编版整册 PDF 的文字层提取课文正文（初中八下 / 九上有逐篇 md 的册次不走这里）。

只取正文（12pt），丢掉页眉页脚（9pt）、脚注（9pt）、脚注上标（7pt）；
首行缩进 2 字视为新段落。产出中间 JSON 供人工校对后再并入 build_prose_from_repo。
"""
import json
import re
import sys
from pathlib import Path

import pymupdf

PDF_DIR = Path(r"C:\Users\kelly\AppData\Local\Temp\yuwen-pdf")
ZIP = Path(r"C:\Users\kelly\AppData\Local\Temp\yuwen-docs.zip")
BODY_SIZE = (11.5, 13.5)


def ensure_pdf(key):
    """临时文件被清理时，从仓库 zip 里重新抽出整册 PDF。"""
    path = PDF_DIR / (key + ".pdf")
    if path.exists():
        return path
    PDF_DIR.mkdir(parents=True, exist_ok=True)
    import zipfile
    with zipfile.ZipFile(ZIP) as z:
        for name in z.namelist():
            if name.endswith(".pdf") and key in name and "教科书" in name:
                path.write_bytes(z.read(name))
                return path
    raise SystemExit("zip 中找不到 " + key + " 整册 PDF")

# 篇名 -> (pdf, 起始页, 结束页含, 作者, 册次, 正文首句/末句锚点)
LESSONS = {
    "社戏": ("08b", 8, 14, "鲁迅", "八年级下册",
             "我们鲁镇的习惯", "也不再看到那夜似的好戏了"),
    "大自然的语言": ("08b", 36, 39, "竺可桢", "八年级下册",
                 "立春过后", "争取农业更大的丰收"),
    "中国人失掉自信力了吗": ("09a", 36, 38, "鲁迅", "九年级上册",
                    "从公开的文字上看起来", "要自己去看地底下"),
    "故乡": ("09a", 74, 82, "鲁迅", "九年级上册",
           "我冒了严寒", "也便成了路"),
    "我的叔叔于勒": ("09a", 84, 90, "莫泊桑", "九年级上册",
               "我小时候，家在勒阿弗尔", "以免再遇见他"),
}


def page_lines(page):
    """返回 [(x0, y0, text)]，按「同一基线合并成行、行内按 x 排序」重建阅读顺序。"""
    spans = []
    for block in page.get_text("dict")["blocks"]:
        for line in block.get("lines", []):
            for s in line["spans"]:
                if not (BODY_SIZE[0] <= s["size"] <= BODY_SIZE[1]):
                    continue
                if not s["text"].strip():
                    continue
                spans.append((round((s["bbox"][1] + s["bbox"][3]) / 2, 1), s["bbox"][0], s["text"]))
    spans.sort(key=lambda t: (t[0], t[1]))
    rows = []
    for y, x0, text in spans:
        if rows and abs(y - rows[-1][0]) <= 7:
            rows[-1][1].append((x0, text))
        else:
            rows.append([y, [(x0, text)]])
    out = []
    for y, parts in rows:
        parts.sort(key=lambda p: p[0])
        out.append((parts[0][0], y, "".join(p[1] for p in parts).strip()))
    return out


def body_start_cut(page):
    """首篇页「预习」区上下各有分隔线，正文在最后一条分隔线之后。"""
    rules = [d["rect"] for d in page.get_drawings()
             if d["rect"].width > 300 and d["rect"].height < 5]
    return max((r.y0 for r in rules), default=0) if len(rules) >= 2 else 0


def clean_inline(text):
    text = re.sub(r"\s+", " ", text).strip()
    text = re.sub(r"^[a-z]\s+", "", text)     # 行首残留上标字母
    # 上标脚注被剔除后留下的空格：汉字之间、标点之前一律收紧
    text = re.sub(r"(?<=[\u3400-\u9fff])\s+(?=[\u3400-\u9fff“”‘’，。！？；：、）】\d])", "", text)
    text = re.sub(r"(?<=\d)\s+(?=年|月|日|到)", "", text)
    text = re.sub(r"\s+([，。！？；：、”’）】])", r"\1", text)
    return text


def heading_cut(page):
    """「思考·探究·积累」「读读写写」「阅读提示」之后的 12pt 文字不是课文正文。"""
    marks = []
    sidebar = False
    for block in page.get_text("dict")["blocks"]:
        for line in block.get("lines", []):
            text = "".join(s["text"] for s in line["spans"]).strip()
            if not text:
                continue
            size = max((s["size"] for s in line["spans"]), default=0)
            if size < 14.5:
                continue
            if re.search(r"思考|探究|积累|读读写写|阅读提示|写作|整本书阅读|专题学习", text):
                marks.append(line["bbox"][3])
                if "阅读提示" in text:
                    sidebar = True
    return (min(marks) if marks else None), sidebar


def extract(title):
    pdf, start, end, author, stage, head, tail = LESSONS[title]
    doc = pymupdf.open(ensure_pdf(pdf))
    raw = []                                   # [(page_left, x0, text)]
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
            if sidebar and x0 > 330:          # 旁批 / 阅读提示侧栏
                continue
            rows.append((x0, text))
        if not rows:
            continue
        page_left = min(x for x, _ in rows)
        for x0, text in rows:
            raw.append((page_left, x0, text))
    # 段落切分：首行缩进 2 字（约 24pt），其余行顶格
    paras = []
    for page_left, x0, text in raw:
        text = clean_inline(text)
        if not text:
            continue
        if paras and x0 - page_left <= 12:
            paras[-1] += text
        else:
            paras.append(text)
    # 用首句/末句锚点裁掉助读系统和跨页残留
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
    paras = paras[:end_i] + [paras[end_i][:cut]]
    return paras


def main():
    title = sys.argv[1]
    paras = extract(title)
    print("段数", len(paras), "字数", sum(len(p) for p in paras))
    for i, p in enumerate(paras):
        print(f"[{i}] {p}")


if __name__ == "__main__":
    main()
