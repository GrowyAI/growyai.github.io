# -*- coding: utf-8 -*-
"""音频停顿检测（ffmpeg silencedetect），覆盖正文、题注与解说/总结。

现有 scan_audio_health.py 依赖正文的逐字 marks，解说/总结段没有 marks，
检测不到用户反馈的「无标点处反而更长」的停顿。本脚本直接对 MP3 做静音检测，
不依赖 marks；对有 marks 的正文可精确定位到两个字之间，对解说按时间比例估算上下文。

输出：
  data/PAUSE_SCAN.md              分布报告 + 最长停顿榜单
  data/pause_scan.json            全部候选（机器可读）
  audio-candidates/pause-audit-*/ 每个候选的 before/after 试听片段 + 审核页

用法：
  python data/scan_pauses.py --corpus primary_prose --top 12   # 小学经典（默认）
  python data/scan_pauses.py --all --top 20                    # 全库
  python data/scan_pauses.py --corpus primary_prose --no-clips # 只扫描不生成片段
"""
from __future__ import annotations

import argparse
import datetime
import html
import json
import re
import shutil
import subprocess
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
DATA = BASE / "data"
FFMPEG = shutil.which("ffmpeg") or "ffmpeg"
NOISE = "-35dB"
MIN_SEC = 0.30
KEEP_SEC = 0.06          # A/B 中压缩后保留的静音（60ms，几乎完全去掉）
CTX_SEC = 1.0            # 试听片段前后各留约 1 秒声音（几个字）
LEAD_TOL = 0.06

PUNCT = set("，。？！、；：,.!?;:（）()《》<>「」『』“”\"' \t\n")
SIL_RE = re.compile(r"silence_(start|end):\s*([0-9.]+)")

CORPUS_FILES = {
    "primary": "poems.json",
    "primaryProse": "poems_primary_prose.json",
    "junior": "poems_junior.json",
    "juniorProse": "poems_junior_prose.json",
    "senior": "poems_senior.json",
    "seniorProse": "poems_senior_prose.json",
}
CORPUS_LABEL = {
    "primary": "小学必背", "primaryProse": "小学经典",
    "junior": "初中必背", "juniorProse": "初中经典",
    "senior": "高中必背", "seniorProse": "高中经典",
}


def detect_silences(path: Path) -> list[tuple[float, float]]:
    """返回 [(start_sec, end_sec)]，解析 silencedetect 的 start/end 配对。"""
    try:
        r = subprocess.run(
            [FFMPEG, "-hide_banner", "-nostats", "-i", str(path),
             "-af", f"silencedetect=noise={NOISE}:d={MIN_SEC}", "-f", "null", "-"],
            capture_output=True, text=True, timeout=90,
        )
    except Exception:
        return []
    out, cur = [], None
    for line in r.stderr.splitlines():
        m = SIL_RE.search(line)
        if not m:
            continue
        kind, val = m.group(1), float(m.group(2))
        if kind == "start":
            cur = val
        elif cur is not None:
            out.append((cur, val))
            cur = None
    return out


def run(args: list[str]) -> bool:
    try:
        return subprocess.run(args, capture_output=True, timeout=90).returncode == 0
    except Exception:
        return False


def collect_parts(scope: str) -> list[dict]:
    manifest = json.loads((DATA / "audio_manifest.json").read_text(encoding="utf-8"))["pieces"]
    corpus_of: dict[str, str] = {}
    data_of: dict[str, dict] = {}
    for key, fname in CORPUS_FILES.items():
        for p in json.loads((DATA / fname).read_text(encoding="utf-8")):
            corpus_of[p["id"]] = key
            data_of[p["id"]] = p

    parts = []
    for pid, piece in manifest.items():
        corpus = corpus_of.get(pid, "?")
        if scope != "all" and corpus != scope:
            continue
        src = data_of.get(pid, {})
        lines = src.get("lines", [])

        def add(seg, kind, text, li=0, offset=0):
            if not isinstance(seg, dict):
                return
            seg_parts = seg.get("parts", [])
            for pi, part in enumerate(seg_parts):
                start = part.get("offset", 0)
                end = seg_parts[pi + 1].get("offset", len(text)) if pi + 1 < len(seg_parts) else len(text)
                parts.append({
                    "id": pid, "title": src.get("title", pid), "corpus": corpus,
                    "kind": kind, "li": li, "pi": pi,
                    "file": part["file"], "path": str(BASE / part["file"]),
                    "duration": part.get("duration", 0),
                    "marks": part.get("marks"), "offset": start,
                    "part_text": text[start:end], "text": text,
                })

        add(piece.get("intro"), "intro", "".join(
            [src.get("title", ""), "，", src.get("author", "")]))
        for li, seg in enumerate(piece.get("lines", [])):
            txt = lines[li].get("text", "") if li < len(lines) else ""
            add(seg, "line", txt, li=li)
        add(piece.get("vern"), "vern", src.get("vernacular", ""))
    return parts


def locate(meta: dict, s: float, e: float) -> tuple[int, str, bool, str]:
    """返回 (字符位置, 上下文, 此前是否标点, 定位方式)。"""
    text = meta["text"]
    marks = meta.get("marks")
    if marks:
        s_ms, e_ms = s * 1000, e * 1000
        i = -1
        for j in range(len(marks) - 1):
            if marks[j][1] <= s_ms + 40 and marks[j + 1][0] >= e_ms - 40:
                i = j
                break
        if i < 0:
            for j in range(len(marks)):
                if marks[j][1] <= s_ms + 40:
                    i = j
        idx = min(len(text), meta["offset"] + i + 1)
        prev = text[idx - 1] if idx > 0 else ""
        return idx, text[max(0, idx - 8):idx + 10], prev in PUNCT, "marks"
    # 解说/总结无逐字时间戳：按本 part 的时间比例估算（不能用整段文本长度）
    seg_text = meta.get("part_text", text)
    dur = max(meta["duration"] / 1000, 0.001)
    local = min(len(seg_text), round(s / dur * len(seg_text)))
    pos = meta["offset"] + local
    # 按时间比例估算会偏 1–2 字；标点判定用 ±2 字窗口，避免把标点后停顿误报为非标点
    near_punct = any(ch in PUNCT for ch in text[max(0, pos - 2):pos + 3])
    return pos, text[max(0, pos - 8):pos + 10], near_punct, "estimate"


def make_clips(cand: dict, out_dir: Path) -> dict:
    src = cand["path"]
    stem = f"c{cand['rank']:02d}"
    before = out_dir / (stem + "_before.mp3")
    after = out_dir / (stem + "_after.mp3")
    good = {}

    if cand["type"] == "boundary":
        # 段首静音：原音 = 文件开头 2.4s；剪后 = 从静音结束后开始
        span = 2.4
        if run([FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
                "-t", f"{span:.3f}", "-i", src, "-c:a", "libmp3lame",
                "-b:a", "64k", str(before)]):
            good["before"] = before.name
        st = max(0.0, cand["end"] - KEEP_SEC)
        if run([FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
                "-ss", f"{st:.3f}", "-t", f"{span - st:.3f}", "-i", src,
                "-c:a", "libmp3lame", "-b:a", "64k", str(after)]):
            good["after"] = after.name
        return good

    dur = cand["duration"] / 1000
    a = max(0.0, cand["start"] - CTX_SEC)
    b = min(dur, cand["end"] + CTX_SEC)

    if run([FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
            "-ss", f"{a:.3f}", "-t", f"{b - a:.3f}", "-i", src,
            "-c:a", "libmp3lame", "-b:a", "64k", str(before)]):
        good["before"] = before.name

    second_start = cand["end"] - KEEP_SEC
    if second_start < b and run([
        FFMPEG, "-y", "-hide_banner", "-loglevel", "error", "-i", src,
        "-filter_complex",
        f"[0:a]atrim=start={a:.3f}:end={cand['start']:.3f},asetpts=PTS-STARTPTS[x];"
        f"[0:a]atrim=start={second_start:.3f}:end={b:.3f},asetpts=PTS-STARTPTS[y];"
        f"[x][y]concat=n=2:v=0:a=1[o]",
        "-map", "[o]", "-c:a", "libmp3lame", "-b:a", "64k", str(after),
    ]):
        good["after"] = after.name
    return good


def waveform(path: Path, width: int = 360, height: int = 34) -> str:
    """从 MP3 解码出能量包络，返回内联 SVG（静音段一眼可见）。"""
    r = subprocess.run(
        [FFMPEG, "-v", "error", "-i", str(path), "-f", "s16le", "-ac", "1", "-ar", "8000", "-"],
        capture_output=True)
    if r.returncode:
        return ""
    import array
    a = array.array("h")
    a.frombytes(r.stdout[:len(r.stdout) // 2 * 2])
    bins = 90
    step = max(1, len(a) // bins)
    vals = []
    for i in range(bins):
        ch = a[i * step:(i + 1) * step]
        vals.append((sum(v * v for v in ch) / len(ch)) ** 0.5 if ch else 0)
    peak = max(vals) or 1
    bw = width / bins
    bars = []
    for i, v in enumerate(vals):
        h = max(2.0, v / peak * (height - 4))
        col = "#bbb" if v < peak * 0.04 else "#333"
        bars.append(f'<rect x="{i * bw:.1f}" y="{height - h:.1f}" width="{bw - 0.5:.1f}" '
                    f'height="{h:.1f}" fill="{col}"/>')
    return (f'<svg width="{width}" height="{height}" style="vertical-align:middle">'
            f'<rect width="{width}" height="{height}" fill="#fff"/>'
            + "".join(bars) + "</svg>")


def make_ab_clip(before: Path, after: Path, out: Path) -> bool:
    """把原音与剪后拼成一个文件，中间加 0.5s 提示音，一次点击听完对比。"""
    beep = out.parent / "_beep.wav"
    if not beep.exists():
        if not run([FFMPEG, "-y", "-v", "error", "-f", "lavfi", "-i",
                    "sine=frequency=880:duration=0.5", "-ar", "16000",
                    "-c:a", "pcm_s16le", str(beep)]):
            return False
    return run([
        FFMPEG, "-y", "-v", "error",
        "-i", str(before), "-i", str(beep), "-i", str(after),
        "-filter_complex",
        "[0:a]aformat=sample_rates=16000:channel_layouts=mono[a];"
        "[1:a]aformat=sample_rates=16000:channel_layouts=mono,volume=0.25[b];"
        "[2:a]aformat=sample_rates=16000:channel_layouts=mono[c];"
        "[a][b][c]concat=n=3:v=0:a=1[o]",
        "-map", "[o]", "-c:a", "libmp3lame", "-b:a", "64k", str(out),
    ])


def render_html(cands: list[dict], clips: dict, out_dir: Path, scope: str) -> None:
    rows = []
    for i, c in enumerate(cands, 1):
        g = clips.get(c["rank"], {})
        players = []
        if "ab" in g:
            players.append(f'<button onclick="play(\'{g["ab"]}\')">▶ 一次听对比</button>')
        if "before" in g:
            players.append(f'<button onclick="play(\'{g["before"]}\')">单听原音</button>')
        if "after" in g:
            players.append(f'<button onclick="play(\'{g["after"]}\')">单听剪后</button>')
        wf = ""
        if "before" in g:
            wf += waveform(out_dir / g["before"])
        if "after" in g:
            wf += "<br>" + waveform(out_dir / g["after"])
        rows.append(
            "<tr><td>#{rank}</td><td>{title}<br><small>{corpus} · {kind}{li}</small></td>"
            "<td>{ms} ms</td><td>{pos:.2f}–{end:.2f}s</td><td>{punct}</td>"
            "<td>{ctx}</td><td>{wf}</td><td>{players}</td></tr>".format(
                rank=i, title=html.escape(c["title"]),
                corpus=CORPUS_LABEL.get(c["corpus"], c["corpus"]),
                kind=c["kind"], li=(f" 第{c['li'] + 1}行" if c["kind"] == "line" else ""),
                ms=c["ms"], pos=c["start"], end=c["end"],
                punct="标点后" if c["at_punct"] else '<b style="color:#c00">非标点</b>',
                ctx=html.escape(c["context"]), wf=wf, players=" ".join(players),
            ))
    doc = """<!doctype html><meta charset="utf-8"><title>停顿试听</title>
<style>body{font:14px/1.6 system-ui;background:#fafafa;color:#222;margin:24px}
table{border-collapse:collapse;width:100%;background:#fff}th,td{border:1px solid #ddd;padding:6px 9px;text-align:left}
th{background:#eee}small{color:#777}button{cursor:pointer;padding:3px 9px;margin-right:4px}
#bar{position:sticky;top:0;background:#fff;padding:8px 0;border-bottom:1px solid #ccc}</style>
<div id="bar"><b>停顿试听 v2（__SCOPE__）</b> · 上下两条波形：原音 / 剪后（灰=静音）。「一次听对比」= 原音 → 提示音 → 剪后，共一次点击。<br><audio id="a" controls></audio> <span id="lab" style="color:#c00"></span></div>
<table><tr><th>#</th><th>篇目</th><th>停顿</th><th>位置</th><th>前字</th><th>上下文</th><th>波形（上原音/下剪后）</th><th>试听</th></tr>
__ROWS__</table><script>
var a=document.getElementById('a');
function play(f){a.src=f;a.play()}
</script>"""
    doc = (doc.replace("__SCOPE__", CORPUS_LABEL.get(scope, scope))
              .replace("__KEEP__", str(int(KEEP_SEC * 1000)))
              .replace("__ROWS__", "\n".join(rows)))
    (out_dir / "index.html").write_text(doc, encoding="utf-8")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--corpus", default="primaryProse", choices=list(CORPUS_FILES) + ["all"])
    ap.add_argument("--top", type=int, default=12, help="生成试听片段的候选数")
    ap.add_argument("--no-clips", action="store_true")
    ap.add_argument("--min-ms", type=int, default=300, help="只列出 >= 该毫秒的内部停顿")
    ap.add_argument("--kind", default="all", choices=["all", "line", "vern"],
                    help="报告/试听聚焦的段类型（扫描始终覆盖全部）")
    args = ap.parse_args()

    parts = collect_parts(args.corpus)
    print(f"扫描 {len(parts)} 个音频片段（{CORPUS_LABEL.get(args.corpus, args.corpus)}）…", flush=True)
    with ThreadPoolExecutor(max_workers=8) as pool:
        silences = list(pool.map(lambda p: detect_silences(Path(p["path"])), parts))

    cands = []
    for meta, sil in zip(parts, silences):
        dur = meta["duration"] / 1000
        for s, e in sil:
            kind = "leading" if s <= LEAD_TOL else (
                "trailing" if e >= dur - LEAD_TOL else "internal")
            if kind != "internal" or (e - s) * 1000 < args.min_ms:
                continue
            idx, ctx, at_punct, how = locate(meta, s, e)
            cands.append({
                "id": meta["id"], "title": meta["title"], "corpus": meta["corpus"],
                "kind": meta["kind"], "li": meta["li"], "file": meta["file"],
                "path": meta["path"], "duration": meta["duration"],
                "type": kind, "start": round(s, 3), "end": round(e, 3),
                "ms": round((e - s) * 1000), "char": idx,
                "context": ctx, "at_punct": at_punct, "locate": how,
            })
    # part 边界静音：前端对 vern 段无 marks，audioStartMs 返回 0，
    # 因此分段解说每段开头的 340–400ms 静音会原样播放，属「无标点停顿」。
    for meta, sil in zip(parts, silences):
        if meta["kind"] != "vern" or meta["pi"] == 0 or not sil:
            continue
        lead_end = sil[0][1] if sil[0][0] <= LEAD_TOL else 0
        if lead_end * 1000 < args.min_ms:
            continue
        text = meta["text"]
        pos = meta["offset"]
        prev = text[pos - 1] if pos > 0 else ""
        cands.append({
            "id": meta["id"], "title": meta["title"], "corpus": meta["corpus"],
            "kind": meta["kind"], "li": meta["li"], "file": meta["file"],
            "path": meta["path"], "duration": meta["duration"],
            "type": "boundary", "start": 0.0, "end": round(lead_end, 3),
            "ms": round(lead_end * 1000), "char": pos,
            "context": text[max(0, pos - 8):pos + 10],
            "at_punct": prev in PUNCT, "locate": "estimate",
        })

    cands.sort(key=lambda c: -c["ms"])
    for i, c in enumerate(cands, 1):
        c["rank"] = i
    (DATA / "pause_scan.json").write_text(
        json.dumps(cands, ensure_ascii=False, indent=2), encoding="utf-8")
    shown = [c for c in cands if args.kind == "all" or c["kind"] == args.kind]

    buckets = Counter()
    for c in cands:
        ms = c["ms"]
        b = ("300-500" if ms < 500 else "500-800" if ms < 800 else
             "800-1200" if ms < 1200 else "1200-2000" if ms < 2000 else "2000+")
        buckets[(b, "正文" if c["kind"] == "line" else "解说/题注")] += 1

    lines = [
        "# 音频停顿扫描报告",
        "",
        f"生成时间：{datetime.date.today().isoformat()} · 范围：{CORPUS_LABEL.get(args.corpus, args.corpus)}",
        "",
        f"脚本：`data/scan_pauses.py`，ffmpeg `silencedetect` 阈值 {NOISE} / 持续 ≥{MIN_SEC}s。",
        f"扫描 {len(parts)} 个音频片段，内部停顿 {len(cands)} 处（≥{args.min_ms}ms；不含文件首尾静音）。",
        "",
        "## 分布",
        "",
        "| 时长 | 正文 | 解说/题注 |",
        "| --- | ---: | ---: |",
    ]
    for b in ["300-500", "500-800", "800-1200", "1200-2000", "2000+"]:
        lines.append(f"| {b} ms | {buckets[(b, '正文')]} | {buckets[(b, '解说/题注')]} |")
    lines += ["", f"## 最长停顿（前 40；聚焦 {args.kind}）", "",
              "| # | 篇目 | 段 | 类型 | 毫秒 | 位置 | 前字 | 上下文 | 定位 |",
              "| ---: | --- | --- | --- | ---: | --- | --- | --- | --- |"]
    for c in shown[:40]:
        lines.append(
            f"| {c['rank']} | {c['id']} {c['title']} | {c['kind']}{c['li'] + 1 if c['kind'] == 'line' else ''} "
            f"| {c['type']} | {c['ms']} | {c['start']:.2f}–{c['end']:.2f}s "
            f"| {'标点后' if c['at_punct'] else '非标点'} | {c['context']} | {c['locate']} |")
    lines += ["", f"完整数据：`data/pause_scan.json`（{len(cands)} 条，含 part 边界静音）。", ""]

    clips: dict[int, dict] = {}
    if not args.no_clips and shown:
        stamp = datetime.date.today().strftime("%Y%m%d") + "-v2"
        out_dir = BASE / "audio-candidates" / f"pause-audit-{stamp}"
        out_dir.mkdir(parents=True, exist_ok=True)
        for f in out_dir.glob("c*_*.mp3"):
            f.unlink()
        for c in shown[:args.top]:
            g = make_clips(c, out_dir)
            if "before" in g and "after" in g:
                ab = out_dir / f"c{c['rank']:02d}_ab.mp3"
                if make_ab_clip(out_dir / g["before"], out_dir / g["after"], ab):
                    g["ab"] = ab.name
            clips[c["rank"]] = g
        render_html(shown[:args.top], clips, out_dir, args.corpus)
        lines += ["## 试听", "",
                  f"前 {min(args.top, len(shown))} 处的最长停顿已生成原音/剪后片段与审核页："
                  f"`audio-candidates/pause-audit-{stamp}/index.html`。",
                  "每段前后各留约 1 秒声音；「一次听对比」把原音与剪后拼成一个文件、中间加提示音，点一次即可连续听完。"
                  "波形上条=原音、下条=剪后（灰色为静音）。剪后把停顿压到 60ms；未改动原音频。", ""]

    (DATA / "PAUSE_SCAN.md").write_text("\n".join(lines), encoding="utf-8")
    print(f"pauses={len(cands)} (internal + part boundary), shown={len(shown)}; top10:", flush=True)
    for c in shown[:10]:
        print(f"  #{c['rank']} {c['id']} {c['title']} {c['kind']} {c['type']} {c['ms']}ms "
              f"{c['start']:.2f}s {'标点后' if c['at_punct'] else '非标点'} {c['context']}")
    if clips:
        print(f"审核页：{out_dir / 'index.html'}")


if __name__ == "__main__":
    main()
