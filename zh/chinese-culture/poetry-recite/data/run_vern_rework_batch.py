# -*- coding: utf-8 -*-
"""按现行切分规则重生成初中必背解说(vern)音频。

命中条件：manifest 的 vern offset 与 chunk_rule.spans 不一致，或解说含「将军」。
已有 rework_done 记录的段跳过。成功后写 rework_done.json。

用法：python data/run_vern_rework_batch.py [--dry-run] [--limit N]
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import chunk_rule  # noqa: E402

MANIFEST = HERE / 'audio_manifest.json'
DONE = HERE / 'rework_done.json'
POEMS = HERE / 'poems_junior.json'
LOG = HERE / 'vern_rework_batch.log'
GENERATOR = HERE / 'generate_audio_junior.py'
REASON = '2026-12-10 解说按现行切分规则重做（含将军 jiāng）'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dry-run', action='store_true')
    ap.add_argument('--limit', type=int)
    args = ap.parse_args()

    manifest = json.loads(MANIFEST.read_text(encoding='utf-8'))['pieces']
    poems = json.loads(POEMS.read_text(encoding='utf-8'))
    done = json.loads(DONE.read_text(encoding='utf-8'))
    finished = {(x['id'], x['part']) for x in done['done']}

    targets = []
    for p in poems:
        pid = p['id']
        piece = manifest.get(pid)
        if not piece or not piece.get('vern'):
            continue
        if (pid, 'vern') in finished:
            continue
        v = p.get('vernacular') or ''
        old = [x['offset'] for x in piece['vern']['parts']]
        new = [a for a, b in chunk_rule.spans(v)]
        if old != new or '将军' in v:
            targets.append(pid)
    if args.limit:
        targets = targets[:args.limit]

    total_parts = sum(len(manifest[pid]['vern']['parts']) for pid in targets)
    print('待处理 %d 篇 / %d 旧段' % (len(targets), total_parts), flush=True)
    if args.dry_run:
        for pid in targets:
            print(' ', pid, [x['file'] for x in manifest[pid]['vern']['parts']])
        return

    log = LOG.open('a', encoding='utf-8')
    failed = []
    for n, pid in enumerate(targets, 1):
        cmd = [sys.executable, str(GENERATOR), '--ids', pid, '--parts', 'vern']
        print('[%d/%d] %s' % (n, len(targets), pid), flush=True)
        r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True,
                           encoding='utf-8', errors='replace')
        out = (r.stdout or '') + (r.stderr or '')
        log.write('\n===== %s rc=%d =====\n%s' % (pid, r.returncode, out))
        log.flush()
        ok = r.returncode == 0 and 'PART-FAIL' not in out and 'PART-OK %s' % pid in out
        if ok:
            done['done'].append({'id': pid, 'part': 'vern', 'reason': REASON})
            DONE.write_text(json.dumps(done, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
            print('  OK', flush=True)
        else:
            failed.append(pid)
            print('  FAIL', out[-300:].replace('\n', ' | '), flush=True)
    log.close()
    print('完成。失败 %d 篇' % len(failed), flush=True)
    for pid in failed:
        print(' ', pid, flush=True)
    if failed:
        sys.exit(2)


if __name__ == '__main__':
    main()
