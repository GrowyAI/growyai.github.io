# -*- coding: utf-8 -*-
"""按 rework_queue 逐篇段级重生成初中必背音频，成功后登记 rework_done。

用法：python data/run_junior_rework_batch.py [--retry-failed]
"""
import argparse
import json
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
QUEUE = HERE / 'rework_queue.json'
DONE = HERE / 'rework_done.json'
LOG = HERE / 'junior_rework_batch.log'
DONE_REASON = '2026-12-10 初中必背逐段重生成（含多音字/header/重切）'


def part_key(part):
    return (0, 0) if part == 'intro' else (1, int(part[4:]))


def load_targets():
    q = json.loads(QUEUE.read_text(encoding='utf-8'))
    targets = defaultdict(list)
    for e in q:
        if e['id'].startswith('j') and not e['id'].startswith('jP'):
            targets[e['id']].append(e['part'])
    # 《狼》line0 刚重生成过被 rework_done 排除；补注音后需补做
    targets['j7上_9'].append('line0')
    return {pid: sorted(set(parts), key=part_key) for pid, parts in targets.items()}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--retry-failed', action='store_true')
    args = ap.parse_args()
    done = json.loads(DONE.read_text(encoding='utf-8'))
    finished = {(x['id'], x['part']) for x in done['done']}
    if args.retry_failed:
        finished -= {('j7上_9', 'line0')}
    targets = load_targets()
    todo = {pid: parts for pid, parts in targets.items()
            if any((pid, p) not in finished for p in parts)}
    print('待处理 %d 篇 / %d 段' %
          (len(todo), sum(len([p for p in ps if (pid, p) not in finished])
                          for pid, ps in todo.items())), flush=True)
    log = LOG.open('a', encoding='utf-8')
    failed = []
    for n, (pid, parts) in enumerate(sorted(todo.items()), 1):
        need = [p for p in parts if (pid, p) not in finished]
        cmd = [sys.executable, str(HERE / 'generate_audio_junior.py'),
               '--ids', pid, '--parts', ','.join(need)]
        print('[%d/%d] %s %s' % (n, len(todo), pid, ','.join(need)), flush=True)
        r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True,
                           encoding='utf-8', errors='replace')
        out = (r.stdout or '') + (r.stderr or '')
        log.write('\n===== %s %s rc=%d =====\n%s' % (pid, ','.join(need), r.returncode, out))
        log.flush()
        ok = r.returncode == 0 and ('PART-FAIL' not in out) and ('PART-OK %s' % pid in out)
        if ok:
            for p in need:
                if (pid, p) not in finished:
                    done['done'].append({'id': pid, 'part': p, 'reason': DONE_REASON})
                    finished.add((pid, p))
            DONE.write_text(json.dumps(done, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
            print('  OK', flush=True)
        else:
            failed.append((pid, need))
            print('  FAIL', out[-300:].replace('\n', ' | '), flush=True)
    log.close()
    print('完成。失败 %d 篇' % len(failed), flush=True)
    for pid, parts in failed:
        print(' ', pid, parts, flush=True)
    if failed:
        sys.exit(2)


if __name__ == '__main__':
    main()
