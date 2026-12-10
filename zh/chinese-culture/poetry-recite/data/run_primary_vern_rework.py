# -*- coding: utf-8 -*-
"""重生成小学解说音频：小学经典按现行切分，小学必背《出塞》按将军 jiāng。

用法：python data/run_primary_vern_rework.py [--dry-run]
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
LOG = HERE / 'primary_vern_rework.log'
DONE = HERE / 'rework_done.json'
REASON = '2026-12-10 小学解说按现行切分 / 将军 jiāng 重做'

# (id, generator)
TARGETS = [
    ('pP_在天晴了的时候', 'generate_audio_primary_prose.py'),
    ('pP_母鸡', 'generate_audio_primary_prose.py'),
    ('pP_猫', 'generate_audio_primary_prose.py'),
    ('pP_白鹅', 'generate_audio_primary_prose.py'),
    ('p5上_0', 'generate_audio_primary_prose.py'),
    ('g4上_57', 'generate_audio.py'),
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dry-run', action='store_true')
    args = ap.parse_args()

    done = json.loads(DONE.read_text(encoding='utf-8'))
    finished = {(x['id'], x['part']) for x in done['done']}
    targets = [(pid, gen) for pid, gen in TARGETS if (pid, 'vern') not in finished]
    print('待处理 %d 篇' % len(targets), flush=True)
    if args.dry_run:
        for pid, gen in targets:
            print(' ', pid, gen)
        return

    log = LOG.open('a', encoding='utf-8')
    failed = []
    for pid, gen in targets:
        cmd = [sys.executable, str(HERE / gen), '--ids', pid, '--parts', 'vern']
        print(pid, gen, flush=True)
        r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True,
                           encoding='utf-8', errors='replace')
        out = (r.stdout or '') + (r.stderr or '')
        log.write('\n===== %s rc=%d =====\n%s' % (pid, r.returncode, out))
        log.flush()
        ok = r.returncode == 0 and 'PART-FAIL' not in out and 'PART-OK' in out
        if ok:
            done['done'].append({'id': pid, 'part': 'vern', 'reason': REASON})
            DONE.write_text(json.dumps(done, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
            print('  OK', flush=True)
        else:
            failed.append(pid)
            print('  FAIL', out[-400:].replace('\n', ' | '), flush=True)
    log.close()
    print('完成。失败 %d 篇' % len(failed), flush=True)
    for pid in failed:
        print(' ', pid, flush=True)
    if failed:
        sys.exit(2)


if __name__ == '__main__':
    main()
