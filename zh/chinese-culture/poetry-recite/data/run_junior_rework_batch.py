# -*- coding: utf-8 -*-
"""按 rework_queue 逐篇段级重生成初中必背音频，成功后登记 rework_done。

force_junior_parts.json 里的段即使已登记 done，也可用 --force 强制重做。

用法：python data/run_junior_rework_batch.py [--force]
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
FORCE = HERE / 'force_junior_parts.json'
LOG = HERE / 'junior_rework_batch.log'
DONE_REASON = '2026-12-10 初中必背逐段重生成（含多音字/header/重切）'
FORCE_REASON = '2026-12-10 将/骑读音修正后段级重生成'


def part_key(part):
    return (0, 0) if part == 'intro' else (1, int(part[4:]))


def load_force():
    if not FORCE.exists():
        return {}
    rows = json.loads(FORCE.read_text(encoding='utf-8'))
    return {(e['id'], e['part']): e.get('reason', FORCE_REASON) for e in rows}


def load_targets(force):
    q = json.loads(QUEUE.read_text(encoding='utf-8'))
    targets = defaultdict(list)
    for e in q:
        if e['id'].startswith('j') and not e['id'].startswith('jP'):
            targets[e['id']].append(e['part'])
    for pid, part in force:
        targets[pid].append(part)
    return {pid: sorted(set(parts), key=part_key) for pid, parts in targets.items()}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--force', action='store_true',
                    help='强制重做 force_junior_parts.json 中已登记完成的段')
    args = ap.parse_args()
    force = load_force()
    done = json.loads(DONE.read_text(encoding='utf-8'))
    finished = {(x['id'], x['part']) for x in done['done']}
    skip = finished - set(force) if args.force else finished
    targets = load_targets(force)
    todo = {pid: parts for pid, parts in targets.items()
            if any((pid, p) not in skip for p in parts)}
    print('待处理 %d 篇 / %d 段%s' %
          (len(todo), sum(len([p for p in ps if (pid, p) not in skip])
                          for pid, ps in todo.items()),
           '（--force 已忽略 %d 段 done 记录）' % len(force) if args.force else ''),
          flush=True)
    log = LOG.open('a', encoding='utf-8')
    failed = []
    for n, (pid, parts) in enumerate(sorted(todo.items()), 1):
        need = [p for p in parts if (pid, p) not in skip]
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
                key = (pid, p)
                reason = force.get(key, DONE_REASON)
                rec = next((x for x in done['done']
                            if x['id'] == pid and x['part'] == p), None)
                if rec:
                    rec['reason'] = reason
                else:
                    done['done'].append({'id': pid, 'part': p, 'reason': reason})
                finished.add(key)
                skip.add(key)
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
