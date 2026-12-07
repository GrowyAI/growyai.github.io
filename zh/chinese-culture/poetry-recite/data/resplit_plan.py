# -*- coding: utf-8 -*-
"""按用户方案重算长段落切分，只读语料，不生成音频。

方案（2026-12-06 用户 propose）：
- 自然段 <=140 字：整段一条音频。
- >140 字：在本段第 100~140 字窗口内找第一个句号「。」，切在句号之后；
  窗口内无句号则用该窗口内第一个其他标点（，！？；：、等）；
  窗口内完全无标点则在第 140 字后硬切。
- 切出的剩余部分若仍 >140 字，从剩余部分开头重新起算，以此类推。
"""
import json
import argparse
from pathlib import Path

HERE = Path(__file__).resolve().parent
import chunk_rule                                             # noqa: E402
FILES = {
    "poems.json": "小学必背",
    "poems_primary_prose.json": "小学经典",
    "poems_junior.json": "初中必背",
    "poems_junior_prose.json": "初中经典",
    "poems_senior.json": "高中必背",
    "poems_senior_prose.json": "高中经典",
}
LO, HI = 100, 140
PUNCT = "，。！？；：、,.!?;:"
PERIOD = "。！？"          # 句末优先


def split(text, lo=LO, hi=HI):
    """返回 [(start, end, reason, at_char)]；规则来自 chunk_rule 唯一源。"""
    raw = chunk_rule.split(text, lo=lo, hi=hi)
    spans = []
    for i, (s, e) in enumerate(raw):
        last = i == len(raw) - 1
        reason = "末段" if last and e == len(text) else ""
        if not reason:
            ch = text[e - 1] if e > 0 else ""
            reason = "句号" if ch in PERIOD else ("标点" if ch in PUNCT else "硬切")
        spans.append((s, e, reason, text[e - 1] if e > 0 else ""))
    return spans


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", help="写出逐段计划 JSON")
    args = ap.parse_args()
    hidden = set(json.load(open(HERE / "hidden_ids.json", encoding="utf-8")))
    manifest = json.load(open(HERE / "audio_manifest.json", encoding="utf-8"))
    plan = []
    for f, corpus in FILES.items():
        arr = json.load(open(HERE / f, encoding="utf-8"))
        items = arr if isinstance(arr, list) else arr.get("poems", arr.get("items", []))
        for p in items:
            if p["id"] in hidden:
                continue
            for li, ln in enumerate(p["lines"]):
                t = ln["text"]
                if len(t) <= HI:
                    continue
                sp = split(t)
                piece = manifest["pieces"].get(p["id"])
                seg = (piece.get("lines") or [])[li] if piece and li < len(piece.get("lines") or []) else None
                current = len(seg.get("parts") or []) if seg else 0
                plan.append(dict(corpus=corpus, id=p["id"], title=p["title"], li=li,
                                 n=len(t), new_parts=len(sp), old_parts=current,
                                 audio=bool(piece),
                                 cuts=[dict(at=e, reason=r, ch=c, len=e - s)
                                       for s, e, r, c in sp[:-1]]))

    json.dump(plan, open(HERE / "resplit_plan.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)

    print("=== 按新方案（<=140 单条，>140 在第100-140字窗口切）===")
    for c in FILES.values():
        s = [x for x in plan if x["corpus"] == c]
        if not s:
            continue
        old = sum(x["old_parts"] for x in s)
        new = sum(x["new_parts"] for x in s)
        a = [x for x in s if x["audio"]]
        print(f"{c}: 段 {len(s)} | 现 part {old} → 新 part {new} "
              f"| 有音频段 {len(a)}（现 {sum(x['old_parts'] for x in a)} → 新 {sum(x['new_parts'] for x in a)}）")
    old = sum(x["old_parts"] for x in plan)
    new = sum(x["new_parts"] for x in plan)
    print(f"合计: 段 {len(plan)} | 现 {old} → 新 {new} | 差值 {new - old}")
    print("涉及篇数", len(set(x["id"] for x in plan)))
    from collections import Counter
    reasons = Counter(c["reason"] for x in plan for c in x["cuts"])
    print("切点类型", dict(reasons))
    maxlen = max((c["len"] for x in plan for c in x["cuts"]), default=0)
    print("切出段最大长度", maxlen)
    yan = [x for x in plan if x["id"] == "pP_燕子"]
    for x in yan:
        print("燕子 line%d: %d字 → %d part, cuts=%s" %
              (x["li"], x["n"], x["new_parts"], x["cuts"]))


if __name__ == "__main__":
    main()
