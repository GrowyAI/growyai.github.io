# -*- coding: utf-8 -*-
"""长自然段切分的唯一规则源（2026-12-06 用户 propose）。

规则：
- 自然段 <=140 字：整段一条音频。
- >140 字：在本段第 100~140 字窗口内找第一个句号（。！？），切在句号之后；
  窗口内无句号则用该窗口内第一个其他标点；完全无标点则在第 140 字后硬切。
- 剩余部分若仍 >140 字，从剩余部分开头重新起算。

所有生成脚本与重算脚本都调用本模块，避免规则漂移。
"""
LO = 100
HI = 140
PUNCT = "，。！？；：、,.!?;:"
PERIOD = "。！？"


def split(text, lo=LO, hi=HI):
    """返回 [(start, end)]，end 为切点（含标点）。"""
    spans, start = [], 0
    while len(text) - start > hi:
        w_lo, w_hi = start + lo, min(start + hi, len(text))
        win = text[w_lo:w_hi]
        cut = -1
        for ch in PERIOD:
            i = win.find(ch)
            if i >= 0:
                c = w_lo + i + 1
                if cut < 0 or c < cut:
                    cut = c
        if cut < 0:
            for i, ch in enumerate(win):
                if ch in PUNCT:
                    cut = w_lo + i + 1
                    break
        if cut < 0:
            cut = w_hi
        spans.append((start, cut))
        start = cut
    if start < len(text):
        spans.append((start, len(text)))
    return spans or [(0, len(text))]


def spans(text, hi=HI):
    """给生成脚本用：等价 split()，仅返回区间。"""
    return split(text, lo=max(1, hi - 40), hi=hi)
