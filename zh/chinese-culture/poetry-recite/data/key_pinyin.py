# -*- coding: utf-8 -*-
"""长文本「重点拼音」过滤。

规则：
- 只对超过 200 字符（含标点）或显式 textMode:"long" 的篇目生效；
- 已设 pinyinMode 的篇目保持原样（《落花生》的 34 个关键拼音由统编版课文生字表和多音字人工挑选）；
- 重点字 = 多音字规则里的目标字 + 常见文言多音/易错字 + 语料中的低频生僻字；
- 只清空非重点字的拼音，不改拼音值、不改正文、不改音频清单。
"""
import json
from collections import Counter
from pathlib import Path

LONG_TEXT_MIN_CHARS = 200
HERE = Path(__file__).resolve().parent

# 常见文言多音 / 易错字；polyphones.json 的目标字会在运行时并入。
CURATED = set(
    '可汗燕帖著裳骑射系属相从难当冠数度石食衣语说论卜解供舍恶好兴宿藏王帅别量寒塞曾予召省'
    '崩倒仆僵抑扬顿挫覆辙藉籍契丹党项羌胡戎狄蛮夷戍戊戌亥阡陌黔敖溅啾鞍鞯辔柝傍霍'
)


def is_cjk(ch):
    return '\u3400' <= ch <= '\u9fff'


def text_len(poem):
    return sum(len(line.get('text', '')) for line in poem.get('lines', []))


def build_key_chars(corpus_files=None):
    """多音字目标字 + 人工清单 + 全语料中出现 <=2 次的低频字。"""
    key = set(CURATED)
    poly_path = HERE / 'polyphones.json'
    if poly_path.exists():
        for rule in json.loads(poly_path.read_text(encoding='utf-8')):
            if rule.get('target'):
                key.add(rule['target'])

    files = corpus_files or [
        HERE / 'poems.json',
        HERE / 'poems_junior.json',
        HERE / 'poems_primary_prose.json',
    ]
    freq = Counter()
    for path in files:
        path = Path(path)
        if not path.exists():
            continue
        for poem in json.loads(path.read_text(encoding='utf-8')):
            for line in poem.get('lines', []):
                freq.update(ch for ch in line.get('text', '') if is_cjk(ch))
    key.update(ch for ch, n in freq.items() if n <= 2)
    return key


def apply_key_pinyin(poems, key_chars=None):
    """就地过滤长文本的拼音数组，返回处理的篇目数。"""
    key_chars = key_chars or build_key_chars()
    changed = 0
    for poem in poems:
        if poem.get('pinyinMode'):
            continue
        if poem.get('textMode') != 'long' and text_len(poem) <= LONG_TEXT_MIN_CHARS:
            continue
        poem['pinyinMode'] = 'key'
        for line in poem.get('lines', []):
            pys = line.get('pinyin')
            if not pys:
                continue
            text = line.get('text', '')
            line['pinyin'] = [
                py if ch in key_chars else None
                for ch, py in zip(text, pys)
            ]
        changed += 1
    return changed


def main():
    key_chars = build_key_chars()
    for name in ('poems.json', 'poems_junior.json'):
        path = HERE / name
        poems = json.loads(path.read_text(encoding='utf-8'))
        n = apply_key_pinyin(poems, key_chars)
        path.write_text(
            json.dumps(poems, ensure_ascii=False, indent=1) + '\n',
            encoding='utf-8',
        )
        print(name, 'key pinyin applied to', n, 'long pieces')


if __name__ == '__main__':
    main()
