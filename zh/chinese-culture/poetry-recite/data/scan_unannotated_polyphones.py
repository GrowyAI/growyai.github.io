# -*- coding: utf-8 -*-
"""扫描古诗文正文（初中必背+高中必背）里「未注音的多音字」，供人工补注音。

只读：不修改任何语料或音频。输出 data/unannotated_polyphones.json。

口径（用户 2026-12-10 确认）：
- 范围只含古诗文正文：poems_junior.json + poems_senior.json 的 lines。
- 只扫 pinyin 数组里为 None 的位置；已注音的属上一轮逐字审计，不重复。
- 只列 pypinyin 有多读音的字；单音字不会读错，不列。
- 排除「一/不」变调：TTS 自己处理（沿用解说注音口径）。
- header 与 vernacular 不在本脚本范围。
"""
import json
from collections import Counter, defaultdict
from pathlib import Path

from pypinyin import pinyin, Style

HERE = Path(__file__).resolve().parent
FILES = [("poems_junior.json", "初中必背"), ("poems_senior.json", "高中必背")]
SKIP = set("一不")

_cache = {}


def readings(ch):
    if ch not in _cache:
        try:
            _cache[ch] = list(dict.fromkeys(
                pinyin(ch, style=Style.TONE, heteronym=True)[0]))
        except Exception:
            _cache[ch] = []
    return _cache[ch]


def main():
    hidden = set(json.loads((HERE / "hidden_ids.json").read_text(encoding="utf-8")))
    out = []
    for fn, corpus in FILES:
        items = json.loads((HERE / fn).read_text(encoding="utf-8"))
        for p in items:
            if p["id"] in hidden:
                continue
            for li, line in enumerate(p.get("lines") or []):
                text = line.get("text") or ""
                pys = line.get("pinyin") or []
                for i, py in enumerate(pys):
                    if py or i >= len(text):
                        continue
                    ch = text[i]
                    if ch in SKIP:
                        continue
                    rs = readings(ch)
                    if len(rs) < 2:
                        continue
                    out.append({
                        "corpus": corpus, "id": p["id"], "title": p["title"],
                        "li": li, "i": i, "ch": ch,
                        "default": rs[0],
                        "alts": rs,
                        "ctx": text[max(0, i - 10):min(len(text), i + 11)],
                    })

    (HERE / "unannotated_polyphones.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")

    by_ch = Counter(x["ch"] for x in out)
    by_corpus = Counter(x["corpus"] for x in out)
    print("候选总数", len(out), "去重字", len(by_ch))
    for k, v in by_corpus.items():
        print(" ", k, v)
    print("按字 top80:", by_ch.most_common(80))


if __name__ == "__main__":
    main()
