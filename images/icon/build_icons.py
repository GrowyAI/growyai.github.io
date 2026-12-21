#!/usr/bin/env python3
"""Generate icons.js MAP/SHAPE from manifest.json (the single source of truth).

Usage:
    python images/icon/build_icons.py

Only the block between /* @generated:begin */ and /* @generated:end */ is
rewritten; the runtime logic around it is never touched. Safe to run repeatedly.
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
MANIFEST = HERE / 'manifest.json'
ICONS_JS = HERE / 'icons.js'
BEGIN = '/* @generated:begin */'
END = '/* @generated:end */'


def q(s):
    return json.dumps(s, ensure_ascii=False)


def build():
    rows = json.loads(MANIFEST.read_text(encoding='utf-8'))
    rows.sort(key=lambda r: r['n'])

    map_lines = ['  var MAP = {']
    for r in rows:
        if 'emoji' in r:
            map_lines.append('  %s: { name: %s, file: %s },' % (
                q(r['emoji']), q(r['name']), q(r['file'])))
    map_lines.append('  };')

    shape_lines = ['  var SHAPE = {']
    for r in rows:
        if 'shape' in r:
            shape_lines.append('  %s: %s,' % (q(r['shape']), q(r['file'])))
    shape_lines.append('  };')

    block = '\n' + '\n'.join(map_lines) + '\n\n' + '\n'.join(shape_lines) + '\n  '

    src = ICONS_JS.read_text(encoding='utf-8')
    if BEGIN not in src or END not in src:
        raise SystemExit('icons.js missing @generated markers')
    start = src.index(BEGIN) + len(BEGIN)
    stop = src.index(END)
    out = src[:start] + block + src[stop:]
    ICONS_JS.write_text(out, encoding='utf-8')
    print('generated icons.js: MAP=%d, SHAPE=%d' % (
        sum('emoji' in r for r in rows), sum('shape' in r for r in rows)))


if __name__ == '__main__':
    build()
