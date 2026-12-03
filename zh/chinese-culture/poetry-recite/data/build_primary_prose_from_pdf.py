# -*- coding: utf-8 -*-
"""从统编版整册 PDF 文字层提取符合版权策略 A 的小学经典课文，补入小学「经典课文」数据。

采用首末句锚点裁掉助读系统/跨页残留，按字号过滤注音，逐篇核对首尾与段落。
正文不动一个字；只生成拼音字段与长文标记。幂等：标题已在库的篇目会跳过。
"""
import json
import re
import sys
import zipfile

import pymupdf

from build_prose_from_repo import norm, pinyin_array
from key_pinyin import build_key_chars
from senior_pinyin_rules import to_pinyin_array

ZIP = r"C:\Users\kelly\AppData\Local\Temp\yuwen-docs.zip"
OUT = "poems_primary_prose.json"

# 篇名 -> (zip 前缀, 正文字号区间, 正文起始页列表, 首句锚点, 末句锚点, 作者, 册次)
# 起始页为 PDF 物理页索引（0-based），仅列正文所在页；脚本按锚点在页内定位段落。
LESSONS = {
    "燕子": ("03b-三年级下册", (15.5, 16.5), [8, 9],
            "一身乌黑的羽毛", "多么有趣的一幅图画呀！", "郑振铎", "三年级下"),
    "少年闰土": ("06a-六年级上册", (13.5, 14.5), [114, 115, 116],
              "深蓝的天空中挂着一轮金黄的圆月", "四角的天空。", "鲁迅", "六年级上"),
}

# PDF 文字层里破折号 —— 因字号不同被 span 过滤丢弃，仅在确认处补回。
FIXES = {
    "燕子": {"休憩嫩蓝的春天": "休憩——嫩蓝的春天"},
}


def page_lines(page, body_size):
    spans = []
    for block in page.get_text("dict")["blocks"]:
        for line in block.get("lines", []):
            for s in line["spans"]:
                if not (body_size[0] <= s["size"] <= body_size[1]):
                    continue
                if not s["text"].strip():
                    continue
                spans.append((round((s["bbox"][1] + s["bbox"][3]) / 2, 1),
                              s["bbox"][0], s["text"]))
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
        out.append((parts[0][0], "".join(p[1] for p in parts).strip()))
    return out


def clean(text):
    text = re.sub(r"\s+", " ", text).strip()
    text = re.sub(r"^[a-z]\s+", "", text)
    text = re.sub(r"(?<=[\u3400-\u9fff])\s+(?=[\u3400-\u9fff“”‘’，。！？；：、）】\d])", "", text)
    text = re.sub(r"\s+([，。！？；：、”’）】])", r"\1", text)
    return text


def extract(z, spec):
    prefix, body_size, pages, head, tail, _author, _stage = spec
    name = [n for n in z.namelist()
            if n.startswith("yuwen-docs/" + prefix) and n.endswith(".pdf")
            and ("教科书" in n or "义务教育" in n)][0]
    doc = pymupdf.open(stream=z.read(name), filetype="pdf")
    raw = []
    for pno in pages:
        rows = page_lines(doc[pno], body_size)
        if not rows:
            continue
        left = min(x for x, _ in rows)
        for x0, text in rows:
            raw.append((left, x0, text))
    doc.close()
    paras = []
    for left, x0, text in raw:
        text = clean(text)
        if not text:
            continue
        if paras and x0 - left <= 12:
            paras[-1] += text
        else:
            paras.append(text)
    si = next((i for i, p in enumerate(paras) if head in p), None)
    if si is None:
        raise SystemExit("首句锚点缺失：" + head)
    paras = paras[si:]
    paras[0] = paras[0][paras[0].index(head):]
    ei = next((i for i, p in enumerate(paras) if tail in p), None)
    if ei is None:
        raise SystemExit("末句锚点缺失：" + tail)
    cut = paras[ei].index(tail) + len(tail)
    paras = paras[:ei] + [paras[ei][:cut]]
    return paras


def main():
    items = json.load(open(OUT, encoding="utf-8"))
    existing = {norm(x["title"]) for x in items}
    ids = {x["id"] for x in items}
    key_chars = build_key_chars()
    added = []
    with zipfile.ZipFile(ZIP) as z:
        for title, spec in LESSONS.items():
            if norm(title) in existing:
                print("跳过（已存在）", title)
                continue
            paras = extract(z, spec)
            for bad, good in FIXES.get(title, {}).items():
                paras = [p.replace(bad, good) for p in paras]
            author, stage = spec[5], spec[6]
            ident = "pP_" + re.sub(r"[^\w\u3400-\u9fff]", "", title)[:24]
            while ident in ids:
                ident += "_"
            ids.add(ident)
            item = {
                "id": ident,
                "title": title,
                "dynasty": "",
                "author": author,
                "stage": stage,
                "source": "课文",
                "url": "https://github.com/hantang/yuwen/tree/docs/" + spec[0] + "/pdf",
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
            added.append((title, len(paras), count, paras[0][:20], paras[-1][-20:]))
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(items, f, ensure_ascii=False, indent=1)
    print("共", len(items), "篇；新增", len(added))
    for t, n, c, first, last in added:
        print(f"   {t}: {n}段 {c}字 | 首「{first}」 末「{last}」")


if __name__ == "__main__":
    main()
