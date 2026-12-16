# -*- coding: utf-8 -*-
"""合并三套待重生成音频记录，按「篇目 id + 自然段」去重。

来源：
1. resplit      —— data/resplit_plan.json 中 audio=true 的长段重切分（旧方案切点落在词中间）
2. pinyin-old   —— data/pinyin_fixes.json 上轮 135 处修正中有音频的正文段（数据改了、音频没跟上）
3. pinyin-new   —— 本轮逐字穷举校对 AUDIT_CHAR_*_decisions.json / gen_char_audit.py FIX 段中
                   有音频的正文段
4. pinyin-header—— AUDIT_HEADER_*_decisions.json / header_pinyin_fixes.json 中
                   标题/朝代/作者注音修正（只在 intro 段朗读）

口径（用户 2026-12-09 定，2026-12-10 修订）：
- 无音频篇目不计入需重生成总数，只改语料注音。
- 错哪段只重生成哪段，同一段多处只重生成一次。
- 小学必背（poems.json）不重生成音频：既有智宇 501003 大模型音频质量已过关，
  大模型已自行处理多音字；拼音修正只用于 UI 显示。
- 只输出清单，不执行生成。
"""
import json
import re
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent

m = json.loads((HERE / 'audio_manifest.json').read_text(encoding='utf-8'))
HAS_AUDIO = set(m['pieces'])
PRIMARY_RECITE_IDS = {
    p['id'] for p in json.loads((HERE / 'poems.json').read_text(encoding='utf-8'))
}
DONE = json.loads((HERE / 'rework_done.json').read_text(encoding='utf-8'))
FINISHED = {(x['id'], x['part']) for x in DONE['done']} | {
    (x['id'], x['part']) for x in DONE['skipped']}

queue = defaultdict(set)  # (id, part) -> {source}


def add(pid, part, source):
    if pid in PRIMARY_RECITE_IDS:
        return
    if pid in HAS_AUDIO and part is not None:
        if isinstance(part, int):
            part = 'line%d' % part
        if (pid, part) in FINISHED:
            return
        queue[(pid, part)].add(source)


# 1. 长段重切分
for r in json.loads((HERE / 'resplit_plan.json').read_text(encoding='utf-8')):
    if r.get('audio'):
        add(r['id'], r.get('li'), 'resplit')

# 2. 上轮 135 处修正
for r in json.loads((HERE / 'pinyin_fixes.json').read_text(encoding='utf-8')):
    if r.get('scope') == 'vernacular' or r.get('part') == 'vern':
        continue
    add(r['id'], r.get('li'), 'pinyin-old')

# 3. 本轮逐字穷举（长/为/说）
src = (HERE / 'gen_char_audit.py').read_text(encoding='utf-8')
fixblock = src.split('FIX = {')[1].split('\n}')[0]
for pid, li, _i in re.findall(r'\("([^"]+)",(\d+),(\d+)\)', fixblock):
    add(pid, int(li), 'pinyin-new')
# 决策表已归档到 archive/decisions/（2026-12-14 清理），同时兼容原位与归档路径
_CHAR_DECISIONS = list(HERE.glob('AUDIT_CHAR_*_decisions.json')) + list(
    (HERE / 'archive' / 'decisions').glob('AUDIT_CHAR_*_decisions.json'))
for f in sorted(_CHAR_DECISIONS):
    for e in json.loads(f.read_text(encoding='utf-8')):
        add(e['id'], e['li'], 'pinyin-new')

# 4. 标题/朝代/作者注音修正：这些字只在 intro 段朗读
INTRO = {pid for pid in HAS_AUDIO if 'intro' in m['pieces'][pid]}
for r in json.loads((HERE / 'header_pinyin_fixes.json').read_text(encoding='utf-8')):
    if r['id'] in INTRO:
        add(r['id'], 'intro', 'pinyin-header')
_HEADER_DECISIONS = list(HERE.glob('AUDIT_HEADER_*_decisions.json')) + list(
    (HERE / 'archive' / 'decisions').glob('AUDIT_HEADER_*_decisions.json'))
for f in sorted(_HEADER_DECISIONS):
    for e in json.loads(f.read_text(encoding='utf-8')):
        if e['id'] in INTRO:
            add(e['id'], 'intro', 'pinyin-header')

out = [{'id': pid, 'part': part, 'sources': sorted(srcs)}
       for (pid, part), srcs in sorted(queue.items())]
(HERE / 'rework_queue.json').write_text(
    json.dumps(out, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')

# 统计
src_count = defaultdict(int)
for e in out:
    for s in e['sources']:
        src_count[s] += 1
from collections import Counter
comb = Counter('+'.join(e['sources']) for e in out)
print('去重后总段数', len(out), '/ 篇数', len({e['id'] for e in out}))
print('各来源段数', dict(src_count))
print('来源组合', dict(comb))
