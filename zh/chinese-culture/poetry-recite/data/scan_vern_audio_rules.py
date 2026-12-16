# -*- coding: utf-8 -*-
"""扫描解说/总结里 TTS 默认读音会读错的锚点词。只读，输出候选 JSON。

候选来源（都是已经人工确认过的读音，不重新猜）：
- polyphones_vernacular.json 现有规则
- polyphones.json 正文规则
- AUDIT_CHAR_* / AUDIT_HEADER_* 逐字修正的上下文词窗口
- scan_vernacular_pinyin.py 的专名表
- 全部篇名

只保留 pypinyin 默认读音 != 已确认读音的词。结果供人工审校，不自动入库。
"""
import glob
import json
import re
from collections import defaultdict
from pathlib import Path

from pypinyin import Style, pinyin

from scan_vernacular_pinyin import PROPER

HERE = Path(__file__).resolve().parent
CORPORA = [
    "poems.json", "poems_primary_prose.json", "poems_junior.json",
    "poems_junior_prose.json", "poems_senior.json", "poems_senior_prose.json",
]
OUT = HERE / "vern_audio_candidates.json"

# 词窗口扫不到、但解说里确实出现且默认读音错的专名/固定词（人工补充）
EXTRA = [
    ("曾皙", "曾", "zēng", "专名人工补充"),
    ("长妈妈", "长", "cháng", "专名人工补充"),
    ("阿长", "长", "cháng", "专名人工补充"),
    ("一曲", "曲", "qǔ", "固定词人工补充"),
]


def cjk(s):
    return "".join(c for c in s if "\u4e00" <= c <= "\u9fff")


def default_pinyin(word, target):
    """整词默认读音里目标字对应的音节；找不到返回 None。"""
    off = word.find(target)
    if off < 0:
        return None
    pys = pinyin(cjk(word), style=Style.TONE)
    return pys[off][0] if off < len(pys) else None


def load_texts():
    texts, titles = [], []
    for name in CORPORA:
        for p in json.loads((HERE / name).read_text(encoding="utf-8")):
            titles.append(p["title"])
            if p.get("vernacular"):
                texts.append((p["id"], p["title"], p["vernacular"]))
    return texts, titles


def load_pairs():
    """[(anchor, target, right, source)]"""
    pairs = []
    existing = json.loads((HERE / "polyphones_vernacular.json").read_text(encoding="utf-8"))
    for r in existing:
        pairs.append((r["anchor"], r["target"], r["pinyin"], "现有解说规则"))
    for r in json.loads((HERE / "polyphones.json").read_text(encoding="utf-8")):
        pairs.append((r["anchor"], r["target"], r["pinyin"], "正文规则"))
    for word, correct in PROPER.items():
        if not word or word == "èn":
            continue
        rights = correct.split()
        for i, ch in enumerate(word):
            if i < len(rights):
                pairs.append((word, ch, rights[i], "专名表"))
    pairs.extend(EXTRA)
    # 逐字修正：取目标字及其后一字、前一字组成词窗口
    # 决策表已归档到 archive/decisions/（2026-12-14 清理），同时兼容原位与归档路径
    pattern = str(HERE / "AUDIT_CHAR_*_decisions.json")
    pattern_h = str(HERE / "AUDIT_HEADER_*_decisions.json")
    archived = str(HERE / "archive" / "decisions" / "AUDIT_*_decisions.json")
    for fn in glob.glob(pattern) + glob.glob(pattern_h) + glob.glob(archived):
        for d in json.loads(Path(fn).read_text(encoding="utf-8")):
            old, new = d.get("old"), d.get("new")
            if not old or not new or old == new:
                continue
            ctx, i, ch = d.get("ctx", ""), d.get("i", 0), d.get("ch", "")
            if i >= len(ctx) or ctx[i] != ch:
                continue
            for word in (ctx[i:i + 2], ctx[max(0, i - 1):i + 2]):
                if len(cjk(word)) >= 2 and ch in word:
                    pairs.append((word, ch, new, "正文逐字修正"))
    return pairs


def main():
    texts, titles = load_texts()
    got = defaultdict(lambda: {"n": 0, "pieces": [], "src": set()})
    for word, target, right, source in load_pairs():
        if len(cjk(word)) < 2 or len(target) != 1:
            continue
        default = default_pinyin(word, target)
        if not default or default == right:
            continue
        occ = []
        for pid, title, vern in texts:
            n = vern.count(word)
            if not n:
                continue
            k = vern.find(word)
            occ.append((pid, title, n, vern[max(0, k - 14):k + len(word) + 14]))
        if not occ:
            continue
        key = (word, target, right)
        entry = got[key]
        entry["default"] = default
        entry["n"] = max(entry["n"], sum(x[2] for x in occ))
        entry["src"].add(source)
        seen = {x["id"] for x in entry["pieces"]}
        for pid, title, n, ctx in occ:
            if pid not in seen:
                entry["pieces"].append({"id": pid, "title": title, "n": n, "ctx": ctx})
                seen.add(pid)

    out = []
    for (word, target, right), v in got.items():
        out.append({
            "word": word, "target": target, "right": right,
            "default": v["default"], "count": v["n"],
            "sources": sorted(v["src"]), "pieces": v["pieces"],
        })
    out.sort(key=lambda x: (-x["count"], x["word"]))
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("候选词", len(out), "写入", OUT.name)
    for x in out[:20]:
        print("  %-6s %s %s -> %s  篇=%d" % (
            x["word"], x["target"], x["default"], x["right"], x["count"]))


if __name__ == "__main__":
    main()
