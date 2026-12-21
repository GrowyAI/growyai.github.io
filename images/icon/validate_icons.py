#!/usr/bin/env python3
"""Validate the icon library. Run before commit.

Usage:
    python images/icon/validate_icons.py

Checks: manifest fields, unique n/id, file existence, orphans, duplicate file
(unless marked aliasOf), 256x256 RGBA, naming convention, category enum, and
manifest <-> icons.js (MAP/SHAPE) sync. Exit 0 = all green.
"""
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
MANIFEST = HERE / 'manifest.json'
ICONS_JS = HERE / 'icons.js'
CATEGORIES = {
    'animal', 'food', 'ui', 'people', 'nature', 'home', 'shape', 'fun',
    'transport', 'plant', 'emotion', 'clothing', 'study', 'sport', 'place', 'health',
    'body', 'direction', 'action', 'time',
}
NUM_NAME = re.compile(r'^icon-(\d{4})-([a-z]+)-([a-z0-9-]+)\.png$')
BEGIN = '/* @generated:begin */'
END = '/* @generated:end */'


def main():
    errs = []
    warns = []
    rows = json.loads(MANIFEST.read_text(encoding='utf-8'))
    files = {p.name for p in HERE.glob('icon-*.png')}

    # unique n / id
    for key in ('n', 'id'):
        dup = [k for k, c in Counter(r.get(key) for r in rows).items() if c > 1]
        if dup:
            errs.append('duplicate %s: %s' % (key, dup))
    for r in rows:
        for req in ('n', 'id', 'name', 'file'):
            if req not in r:
                errs.append('row n=%s missing %s' % (r.get('n'), req))
        if 'emoji' not in r and 'shape' not in r:
            errs.append('row n=%s has neither emoji nor shape' % r['n'])
        cat = r['id'].split('-')[0]
        if cat not in CATEGORIES:
            errs.append('row n=%s unknown category %s' % (r['n'], cat))

    # aliases
    ids = {r['id'] for r in rows}
    for r in rows:
        if 'aliasOf' in r and r['aliasOf'] not in ids:
            errs.append('row n=%s aliasOf unknown id %s' % (r['n'], r['aliasOf']))

    # file existence + naming + size
    by_file_all = defaultdict(list)
    for r in rows:
        by_file_all[r['file']].append(r)
    for r in rows:
        f = r['file']
        p = HERE / f
        if not p.exists():
            errs.append('missing file: %s (n=%s)' % (f, r['n']))
            continue
        m = NUM_NAME.match(f)
        if not m:
            errs.append('bad filename: %s' % f)
        else:
            # canonical name uses the primary (min-n) record's n and id
            prim = min(by_file_all[f], key=lambda x: x['n'])
            expect = 'icon-%04d-%s.png' % (prim['n'], prim['id'])
            if f != expect:
                errs.append('filename mismatch: %s (expected %s)' % (f, expect))
        with Image.open(p) as im:
            transparent = im.mode == 'RGBA' or (im.mode == 'P' and 'transparency' in im.info)
            if im.size != (256, 256) or not transparent:
                errs.append('bad image %s: %s %s transparent=%s' % (f, im.size, im.mode, transparent))

    # orphans
    used = {r['file'] for r in rows}
    orphans = sorted(files - used)
    if orphans:
        errs.append('orphan files (%d): %s' % (len(orphans), orphans))

    # duplicate file -> must be declared aliasOf
    by_file = defaultdict(list)
    for r in rows:
        by_file[r['file']].append(r)
    for f, group in by_file.items():
        if len(group) < 2:
            continue
        mains = [r for r in group if 'aliasOf' not in r]
        if len(mains) != 1:
            errs.append('duplicate file %s: expected 1 main, got %d' % (f, len(mains)))
            continue
        main_id = mains[0]['id']
        for r in group:
            if r is mains[0]:
                continue
            if r.get('aliasOf') != main_id:
                errs.append('duplicate file %s: alias n=%s must aliasOf=%s' % (f, r['n'], main_id))
        warns.append('reuse: %s -> %s' % (f, ', '.join(r['id'] for r in group)))

    # manifest <-> icons.js sync
    src = ICONS_JS.read_text(encoding='utf-8')
    if BEGIN not in src or END not in src:
        errs.append('icons.js missing @generated markers')
    else:
        block = src[src.index(BEGIN) + len(BEGIN):src.index(END)]
        js_map = dict(re.findall(r'^\s*"([^"]+)":\s*\{ name: "[^"]*", file: "(icon-[^"]+\.png)" \},?', block, re.M))
        js_shape = dict(re.findall(r'^\s*"([^"]+)":\s*"(icon-[^"]+\.png)",?', block, re.M))
        mf_map = {r['emoji']: r['file'] for r in rows if 'emoji' in r}
        mf_shape = {r['shape']: r['file'] for r in rows if 'shape' in r}
        if js_map != mf_map:
            errs.append('MAP out of sync: js=%d manifest=%d' % (len(js_map), len(mf_map)))
        if js_shape != mf_shape:
            errs.append('SHAPE out of sync: js=%d manifest=%d' % (len(js_shape), len(mf_shape)))

    print('rows=%d files=%d MAP=%d SHAPE=%d' % (
        len(rows), len(files), sum('emoji' in r for r in rows), sum('shape' in r for r in rows)))
    for w in warns:
        print('  [info]', w)
    for e in errs:
        print('  [ERROR]', e)
    if errs:
        print('FAILED: %d error(s)' % len(errs))
        return 1
    print('OK: all green')
    return 0


if __name__ == '__main__':
    sys.exit(main())
