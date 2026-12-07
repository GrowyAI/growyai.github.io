# -*- coding: utf-8 -*-
"""正文 part 边界静音 A/B 试听：只生成 samples，不改原音频。

对每个有多 part 的正文自然段，取 part0 尾部 + part1 头部各约 1 秒做 A/B：
- before = 原音（-t 1s 尾 + 1s 头，原样拼接）
- after  = 尾部裁到 last mark end - 60ms，头部裁到 first mark start + 60ms
- AB = before + 0.5s 提示音 + after，一次点击听完

用法：
    python data/trim_boundary_demo.py
    python data/trim_boundary_demo.py --top 16
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
from scan_pauses import run, waveform, make_ab_clip, FFMPEG  # noqa: E402

MANIFEST = HERE / "audio_manifest.json"
OUT = ROOT / "audio-candidates" / "boundary-trim-20261206"
KEEP = 0.06
CTX = 1.0


def collect():
    m = json.load(open(MANIFEST, encoding="utf-8"))
    rows = []
    for pid, p in m["pieces"].items():
        for li, seg in enumerate(p.get("lines") or []):
            parts = seg.get("parts") or []
            for pi in range(len(parts) - 1):
                a, b = parts[pi], parts[pi + 1]
                ma, mb = a.get("marks") or [], b.get("marks") or []
                if not ma or not mb:
                    continue
                tail = a["duration"] - ma[-1][1]
                head = mb[0][0]
                rows.append(dict(pid=pid, li=li, pi=pi, tail=tail, head=head,
                                 gap=tail + head, pa=a["file"], pb=b["file"],
                                 path_a=str(ROOT / a["file"]),
                                 path_b=str(ROOT / b["file"]),
                                 a_end=ma[-1][1], b_start=mb[0][0],
                                 a_dur=a["duration"], b_dur=b["duration"]))
    rows.sort(key=lambda r: -r["gap"])
    return rows


def make_pair(r, out: Path, idx: int) -> dict:
    """用 atrim 逐样本精确定位（-ss 快进在 mp3 上不准）。"""
    stem = "b%02d" % idx
    raw, after = out / (stem + "_raw.mp3"), out / (stem + "_after.mp3")
    a_end = r["a_end"] / 1000          # a 最后一个字结束
    b_start = r["b_start"] / 1000      # b 第一个字开始
    a_start = max(0.0, a_end - CTX / 2)          # a 取末字前 0.5s
    b_end = min(r["b_dur"] / 1000, b_start + CTX / 2)  # b 取首字后 0.5s
    a_cut_end = a_end + KEEP                      # a 尾留 60ms
    b_cut_start = max(0.0, b_start - KEEP)        # b 头留 60ms

    cmd = [FFMPEG, "-y", "-v", "error", "-i", r["path_a"], "-i", r["path_b"]]
    # raw = a[a_start:文件尾] + b[文件头:b_end]（原样，保留边界静音）
    raw_filter = (
        f"[0:a]atrim=start={a_start:.4f}:end={r['a_dur'] / 1000:.4f},asetpts=PTS-STARTPTS[x];"
        f"[1:a]atrim=start=0:end={b_end:.4f},asetpts=PTS-STARTPTS[y];"
        "[x][y]concat=n=2:v=0:a=1[o]")
    ok1 = run(cmd + ["-filter_complex", raw_filter, "-map", "[o]",
                     "-c:a", "libmp3lame", "-b:a", "64k", str(raw)])
    # after = a[a_start:a_cut_end] + b[b_cut_start:b_end]（静音压到 60+60ms）
    after_filter = (
        f"[0:a]atrim=start={a_start:.4f}:end={a_cut_end:.4f},asetpts=PTS-STARTPTS[x];"
        f"[1:a]atrim=start={b_cut_start:.4f}:end={b_end:.4f},asetpts=PTS-STARTPTS[y];"
        "[x][y]concat=n=2:v=0:a=1[o]")
    ok2 = run(cmd + ["-filter_complex", after_filter, "-map", "[o]",
                     "-c:a", "libmp3lame", "-b:a", "64k", str(after)])
    if not (ok1 and ok2):
        return {}
    ab = out / (stem + "_ab.mp3")
    make_ab_clip(raw, after, ab)
    return dict(before=raw.name, after=after.name, ab=ab.name,
                wf_before=waveform(raw), wf_after=waveform(after))


def render(rows, clips, out):
    trs = []
    for i, r in enumerate(rows, 1):
        c = clips.get(i, {})
        if not c:
            continue
        trs.append(f"""<tr>
<td>{i}</td><td>{r['pid']}<br>line{r['li']} part{r['pi']}</td>
<td>{r['gap']:.0f}ms<br>(尾{r['tail']:.0f}+头{r['head']:.0f})</td>
<td>{c['wf_before']}<br><audio controls preload='none' src='{c['before']}'></audio></td>
<td>{c['wf_after']}<br><audio controls preload='none' src='{c['after']}'></audio></td>
<td><audio controls preload='none' src='{c['ab']}'></audio><br><small>原音→提示音→剪后</small></td>
</tr>""")
    html = """<!doctype html><html lang="zh"><meta charset="utf-8">
<title>正文 part 边界静音 A/B</title>
<style>body{font-family:system-ui;background:#fafafa;color:#222;padding:24px;max-width:1200px;margin:auto}
table{border-collapse:collapse;width:100%%;font-size:13px}td,th{border:1px solid #ddd;padding:8px;vertical-align:top}
th{background:#eee}audio{width:180px;height:30px}small{color:#666}h1{font-size:20px}p{color:#555}</style>
<h1>正文 part 边界静音 A/B 试听</h1>
<p>每个样本取切点前约 1 秒 + 后约 1 秒。剪后版本把前段尾部静音、后段头部静音各压到 60ms。
第三列 AB = 原音 → 提示音 → 剪后，一次点击听完对比。波形灰色为静音。按拼接空白从大到小排序。</p>
<table><tr><th>#</th><th>位置</th><th>空白</th><th>原音</th><th>剪后</th><th>一次听对比</th></tr>
__ROWS__</table></html>""".replace("__ROWS__", "\n".join(trs))
    (out / "审核页面.html").write_text(html, encoding="utf-8")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--top", type=int, default=24)
    args = ap.parse_args()
    rows = collect()
    # 燕子那条（用户点名）必定入列
    yan = [r for r in rows if r["pid"] == "pP_燕子"]
    rows = rows[:args.top]
    for r in yan:
        if r not in rows:
            rows.append(r)
    OUT.mkdir(parents=True, exist_ok=True)
    clips = {}
    for i, r in enumerate(rows, 1):
        clips[i] = make_pair(r, OUT, i)
        print("OK %2d/%d %s line%d part%d gap%.0fms" %
              (i, len(rows), r["pid"], r["li"], r["pi"], r["gap"]), flush=True)
    render(rows, clips, OUT)
    print("页面:", OUT / "审核页面.html")


if __name__ == "__main__":
    main()
