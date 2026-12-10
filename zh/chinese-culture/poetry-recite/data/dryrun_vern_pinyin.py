# -*- coding: utf-8 -*-
"""dry-run：不调用 TTS，统计解说/总结注入重点拼音后的 phoneme 分布。

按小学脚本的 chunk_text 切分后逐段套 apply_ssml，与实际生成路径一致。
输出 data/VERN_AUDIO_PINYIN_DRYRUN.md，供人工抽检。
"""
import json
from collections import Counter, defaultdict
from pathlib import Path

import generate_audio as G

HERE = Path(__file__).resolve().parent
CORPORA = [
    ("小学必背", "poems.json"),
    ("小学经典", "poems_primary_prose.json"),
    ("初中必背", "poems_junior.json"),
    ("初中经典", "poems_junior_prose.json"),
    ("高中必背", "poems_senior.json"),
    ("高中经典", "poems_senior_prose.json"),
]
OUT = HERE / "VERN_AUDIO_PINYIN_DRYRUN.md"


def main():
    rules = json.loads((HERE / "polyphones_vernacular.json").read_text(encoding="utf-8"))
    rows = []
    for corpus, name in CORPORA:
        for p in json.loads((HERE / name).read_text(encoding="utf-8")):
            vern = p.get("vernacular") or ""
            if not vern:
                continue
            chunks = G.chunk_text(vern)
            n = sum(G.apply_ssml(c, rules).count("<phoneme") for c in chunks)
            hits = sorted({r["anchor"] for r in rules if r["anchor"] in vern})
            rows.append((corpus, p["id"], p["title"], len(vern), len(chunks), n, hits))

    by_corpus = defaultdict(list)
    for r in rows:
        by_corpus[r[0]].append(r)

    lines = [
        "# 解说/总结重点注音 · dry-run 清单",
        "",
        "未调用 TTS、未生成音频、未改语料。按 `chunk_text` 切分后逐段套 `apply_ssml`，",
        "统计实际会插入的 `<phoneme>` 数量。规则表 %d 条。" % len(rules),
        "",
        "## 汇总",
        "",
        "| 语料 | 篇数 | 字数 | phoneme 数 | 命中篇数 |",
        "| --- | ---: | ---: | ---: | ---: |",
    ]
    for corpus, _ in CORPORA:
        rs = by_corpus.get(corpus, [])
        lines.append("| %s | %d | %d | %d | %d |" % (
            corpus, len(rs), sum(r[3] for r in rs),
            sum(r[5] for r in rs), sum(1 for r in rs if r[5])))
    lines += [
        "| 合计 | %d | %d | %d | %d |" % (
            len(rows), sum(r[3] for r in rows), sum(r[5] for r in rows),
            sum(1 for r in rows if r[5])),
        "",
        "## 命中篇目（phoneme 数 > 0）",
        "",
        "| 语料 | id | 篇名 | 字数 | 段数 | phoneme | 命中锚点 |",
        "| --- | --- | --- | ---: | ---: | ---: | --- |",
    ]
    for r in rows:
        if r[5]:
            lines.append("| %s | %s | %s | %d | %d | %d | %s |" % (
                r[0], r[1], r[2], r[3], r[4], r[5], "、".join(r[6])))
    lines.append("")
    OUT.write_text("\n".join(lines), encoding="utf-8")
    print("写成", OUT.name, "篇数", len(rows), "phoneme 合计", sum(r[5] for r in rows))


if __name__ == "__main__":
    main()
