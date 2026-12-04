# -*- coding: utf-8 -*-
"""用统编版教材 text 层 / 整册 PDF 12pt 正文层核对语料库原文。

输出 data/text_verification.json，供 build_content_audit.py 读取。
判定只基于「规范化后的全文是否为教材正文的连续子串」，不做 OCR 猜测；
近似匹配只标记为 diff，不自动改语料，须人工确认后再修正。
"""
import json
import os
import sys
import zipfile

import pymupdf

from build_prose_from_repo import norm, parse_md

HERE = os.path.dirname(os.path.abspath(__file__))
ZIP = os.path.join(os.path.dirname(os.environ.get("TEMP", "C:/Users/kelly/AppData/Local/Temp")),
                   "yuwen-docs.zip")
ZIP = "C:/Users/kelly/AppData/Local/Temp/yuwen-docs.zip"

CORPORA = [
    "poems.json", "poems_primary_prose.json",
    "poems_junior.json", "poems_junior_prose.json",
    "poems_senior.json", "poems_senior_prose.json",
]

STAGE_VOL = {
    "一年级上": "01a", "一年级下": "01b", "二年级上": "02a", "二年级下": "02b",
    "三年级上": "03a", "三年级下": "03b", "四年级上": "04a", "四年级下": "04x",
    "五年级上": "05a", "五年级下": "05b", "六年级上": "06a", "六年级下": "06b",
    "七年级上": "07a", "七年级下": "07b", "八年级上": "08a", "八年级下": "08b",
    "九年级上": "09a", "九年级下": "09b",
    "高中必修上册": "10a", "高中必修下册": "10b",
    "高中选择性必修上册": "11a", "高中选择性必修中册": "11b", "高中选择性必修下册": "11c",
    "必修上": "10a", "必修下": "10b",
    "选择性必修上": "11a", "选择性必修中": "11b", "选择性必修下": "11c",
}


def load_sources():
    sources = []
    z = zipfile.ZipFile(ZIP)
    for n in z.namelist():
        if "/text/" not in n or not n.endswith(".md"):
            continue
        vol = n.split("/text/", 1)[0].split("/")[-1]
        _, _, lines = parse_md(z.read(n).decode("utf-8"))
        body = norm("".join(lines))
        if body:
            sources.append(("md", vol, n, body))
    for vol in ["01b", "02b", "03b", "04a", "05a", "06a", "07a", "07b",
                "08a", "08b", "09a", "10a", "10b", "11a", "11b", "11c"]:
        names = [n for n in z.namelist()
                 if n.startswith("yuwen-docs/" + vol + "-") and n.endswith(".pdf")
                 and n.count("/") == 2]
        if not names:
            continue
        doc = pymupdf.open(stream=z.read(names[0]), filetype="pdf")
        parts = []
        for page in doc:
            for block in page.get_text("dict")["blocks"]:
                for line in block.get("lines", []):
                    for span in line["spans"]:
                        if 11.5 <= span["size"] <= 12.5 and span["text"].strip():
                            parts.append(span["text"])
        body = norm("".join(parts))
        if body:
            sources.append(("pdf", vol, names[0], body))
    return sources


def longest_common_run(a, b, chunk=24, step=12):
    """用短锚点定位后向两侧扩展，避免 difflib 在大文本上 O(n*m)。"""
    best = 0
    for start in range(0, max(1, len(a) - chunk + 1), step):
        seed = a[start:start + chunk]
        if len(seed) < chunk:
            break
        pos = b.find(seed)
        if pos < 0:
            continue
        # 向右扩展
        right = 0
        while (start + chunk + right < len(a) and pos + chunk + right < len(b)
               and a[start + chunk + right] == b[pos + chunk + right]):
            right += 1
        # 向左扩展
        left = 0
        while (start - left - 1 >= 0 and pos - left - 1 >= 0
               and a[start - left - 1] == b[pos - left - 1]):
            left += 1
        best = max(best, left + chunk + right)
    return best


def classify(text, sources, expected_vol):
    if len(text) < 12:
        return {"status": "unmatched", "reason": "text_too_short"}
    exact, same_exact = [], []
    partial = []
    for method, vol, path, body in sources:
        if text in body:
            exact.append((method, vol, path))
            if vol == expected_vol:
                same_exact.append((method, vol, path))
        else:
            run = longest_common_run(text, body)
            if run >= 40:
                partial.append((run, method, vol, path))
    if same_exact or exact:
        method, vol, path = (same_exact or exact)[0]
        return {"status": "verified", "method": method, "volume": vol, "source": path,
                "length": len(text)}
    if partial:
        run, method, vol, path = max(partial)
        return {"status": "diff", "method": method, "volume": vol, "source": path,
                "run": run, "length": len(text), "ratio": round(run / len(text), 3)}
    return {"status": "unmatched", "reason": "no_local_source"}


def main():
    sources = load_sources()
    results = {}
    counts = {}
    for filename in CORPORA:
        items = json.load(open(os.path.join(HERE, filename), encoding="utf-8"))
        counts[filename] = {"total": len(items), "verified": 0, "diff": 0, "unmatched": 0}
        for item in items:
            text = norm("".join(line["text"] for line in item["lines"]))
            result = classify(text, sources, STAGE_VOL.get(item.get("stage", ""), ""))
            result["title"] = item["title"]
            result["corpus"] = filename
            results[item["id"]] = result
            counts[filename][result["status"]] += 1
    out = os.path.join(HERE, "text_verification.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=1, sort_keys=True)
    print("wrote", out, "items", len(results))
    for filename, c in counts.items():
        print(filename, c)
    print("--- diff items ---")
    for iid, r in sorted(results.items()):
        if r["status"] == "diff":
            print(iid, r["title"], r["volume"], r["run"], "/", r["length"], r["ratio"])
    print("--- unmatched items ---")
    for iid, r in sorted(results.items()):
        if r["status"] == "unmatched":
            print(iid, r["title"], r.get("stage", ""))


if __name__ == "__main__":
    main()
