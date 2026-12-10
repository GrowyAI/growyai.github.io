# -*- coding: utf-8 -*-
"""导出正文某一字序区间及其对应 header 候选的逐处上下文审校底稿。

用法：python data/export_audit_ctx.py 401 500
输出：data/AUDIT_401-500_CTX.md、data/AUDIT_HEADER_401-500_CTX.md
header 取「同一批正文字符」在标题/朝代/作者里的候选，沿用双轨口径。
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load(name):
    return json.loads((HERE / name).read_text(encoding="utf-8"))


def body_rows(rows):
    out = []
    for j, r in enumerate(rows, 1):
        out.append("| %d | %s | %s | %s | li%d i%d | %s | %s |" % (
            j, r.get("corpus", ""), r.get("id", ""), r.get("title", ""),
            r.get("li", -1), r.get("i", -1), r.get("py", ""),
            (r.get("ctx") or "").replace("|", "\\|")))
    return out


def header_rows(rows):
    out = []
    for j, r in enumerate(rows, 1):
        text = r.get("text") or ""
        i = r.get("i", 0)
        marked = text[:i] + "【" + r["ch"] + "】" + text[i + 1:]
        out.append("| %d | %s | %s | %s | %s i%d | %s | %s |" % (
            j, r.get("corpus", ""), r.get("id", ""), r.get("title", ""),
            r.get("field", ""), i, r.get("py", ""),
            marked.replace("|", "\\|")))
    return out


def main():
    lo = int(sys.argv[1])
    hi = int(sys.argv[2])
    body = load("audit_by_char.json")
    header = load("audit_by_char_header.json")
    hmap = {x["ch"]: x for x in header}

    sel = body[lo - 1:hi]
    n_body = sum(x["n"] for x in sel)
    lines = [
        "# 逐字穷举校对 · 正文第 %d–%d 字" % (lo, hi),
        "",
        "正文 %d 字 / %d 处。按出现频次降序，逐条人工语义判定。" % (len(sel), n_body),
        "",
    ]
    for x in sel:
        lines += [
            "## %s（%d 处，候选读音 %s）" % (
                x["ch"], x["n"], "/".join(r for r, _ in x.get("readings", []))),
            "",
            "| # | 语料 | 篇目 id | 篇名 | 位置 | 现标 | 上下文 |",
            "|---|---|---|---|---|---|---|",
        ]
        lines += body_rows(x.get("rows", []))
        lines.append("")
    bp = HERE / ("AUDIT_%d-%d_CTX.md" % (lo, hi))
    bp.write_text("\n".join(lines) + "\n", encoding="utf-8")

    hs = [hmap[x["ch"]] for x in sel if x["ch"] in hmap]
    n_h = sum(x["n"] for x in hs)
    lines = [
        "# 逐字穷举校对 · header 第 %d–%d 字（与正文同字符）" % (lo, hi),
        "",
        "对应正文第 %d–%d 字的 %d 字 / %d 处；隐藏篇目已由扫描阶段排除。" % (
            lo, hi, len(hs), n_h),
        "",
    ]
    for x in hs:
        lines += [
            "## %s（%d 处，候选读音 %s）" % (
                x["ch"], x["n"], "/".join(r for r, _ in x.get("readings", []))),
            "",
            "| # | 语料 | 篇目 id | 篇名 | 字段位置 | 现标 | 原文（【】标出该字） |",
            "|---|---|---|---|---|---|---|",
        ]
        lines += header_rows(x.get("rows", []))
        lines.append("")
    hp = HERE / ("AUDIT_HEADER_%d-%d_CTX.md" % (lo, hi))
    hp.write_text("\n".join(lines) + "\n", encoding="utf-8")

    print("正文 %d 字 / %d 处 -> %s" % (len(sel), n_body, bp.name))
    print("header %d 字 / %d 处 -> %s" % (len(hs), n_h, hp.name))


if __name__ == "__main__":
    main()
