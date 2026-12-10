# -*- coding: utf-8 -*-
"""扫描六语料「标题 / 朝代 / 作者」拼音数组里的多音字候选。

只读：不修改任何语料或音频。输出 data/header_candidates.json。
正文候选仍由 scan_pinyin_candidates.py 生成，两者互不干扰，
保证正文已完成的 1–300 字台账顺序不受影响。
"""
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from scan_pinyin_candidates import FILES, readings

HERE = Path(__file__).resolve().parent


def main():
    hidden = set(json.loads((HERE / "hidden_ids.json").read_text(encoding="utf-8")))
    out = []
    for fn, corpus in FILES:
        items = json.loads((HERE / fn).read_text(encoding="utf-8"))
        if isinstance(items, dict):
            items = items.get("poems", items.get("items", []))
        for p in items:
            if p["id"] in hidden:
                continue
            for fld, pyfld in (("title", "titlePinyin"),
                               ("dynasty", "dynastyPinyin"),
                               ("author", "authorPinyin")):
                text = p.get(fld) or ""
                pys = p.get(pyfld) or []
                if len(pys) != len(text):
                    print("长度不符（跳过）", p["id"], fld, text, len(pys))
                    continue
                for i, py in enumerate(pys):
                    if not py:
                        continue
                    ch = text[i]
                    rs = readings(ch)
                    if len(rs) < 2:
                        continue
                    out.append({
                        "corpus": corpus, "id": p["id"], "title": p["title"],
                        "field": fld, "i": i, "ch": ch, "py": py,
                        "alts": rs, "text": text,
                    })
    path = HERE / "header_candidates.json"
    path.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    by_corpus = Counter(x["corpus"] for x in out)
    by_field = Counter(x["field"] for x in out)
    by_char = Counter(x["ch"] for x in out)
    print("header 候选总数", len(out), "涉及字", len(by_char))
    print("按语料", dict(by_corpus))
    print("按字段", dict(by_field))
    print("top20", by_char.most_common(20))
    print("已写", path)


if __name__ == "__main__":
    main()
