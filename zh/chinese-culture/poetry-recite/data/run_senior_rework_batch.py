# -*- coding: utf-8 -*-
"""按 rework_queue 逐篇段级重生成高中必背正文音频，成功后登记 rework_done。

只处理 h必*/h选*（排除 hP 高中经典，按用户口径不生成音频）。
用法：python data/run_senior_rework_batch.py [--dry-run]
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
LOG = HERE / 'senior_rework_batch.log'
DONE_REASON = '2026-12-10 高中必背逐段重生成（含多音字/header/重切）'


def part_key(part):
    return (0, 0) if part == 'intro' else (1, int(part[4:]))


def load_targets():
    q = json.loads(QUEUE.read_text(encoding='utf-8'))
    targets = defaultdict(list)
    for e in q:
        pid = e['id']
        if pid.startswith('h') and not pid.startswith('hP'):
            targets[pid].append(e['part'])
    return {pid: sorted(set(parts), key=part_key) for pid, parts in targets.items()}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dry-run', action='store_true', help='只列出待处理段，不调用 TTS')
    args = ap.parse_args()

    done = json.loads(DONE.read_text(encoding='utf-8'))
    finished = {(x['id'], x['part']) for x in done['done']}
    targets = load_targets()
    todo = {pid: parts for pid, parts in targets.items()
            if any((pid, p) not in finished for p in parts)}
    total = sum(len([p for p in ps if (pid, p) not in finished])
                for pid, ps in todo.items())
    print('待处理 %d 篇 / %d 段' % (len(todo), total), flush=True)
    if args.dry_run:
        for pid, parts in sorted(todo.items()):
            need = [p for p in parts if (pid, p) not in finished]
            print(' ', pid, ','.join(need))
        return

    log = LOG.open('a', encoding='utf-8')
    failed = []
    for n, (pid, parts) in enumerate(sorted(todo.items()), 1):
        need = [p for p in parts if (pid, p) not in finished]
        cmd = [sys.executable, str(HERE / 'generate_audio_senior.py'),
               '--ids', pid, '--parts', ','.join(need)]
        print('[%d/%d] %s %s' % (n, len(todo), pid, ','.join(need)), flush=True)
        r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True,
                           encoding='utf-8', errors='replace')
        out = (r.stdout or '') + (r.stderr or '')
        log.write('\n===== %s %s rc=%d =====\n%s' % (pid, ','.join(need), r.returncode, out))
        log.flush()
        ok = r.returncode == 0 and ('PART-FAIL' not in out) and ('PART-OK %s ' % pid in out)
        if ok:
            for p in need:
                key = (pid, p)
                if key not in finished:
                    done['done'].append({'id': pid, 'part': p, 'reason': DONE_REASON})
                    finished.add(key)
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
