# -*- coding: utf-8 -*-
"""Manually trim a TTS pause from one generated line and re-align its marks.

Usage:
    python data/trim_audio_pause.py

Each FIX entry names a piece id, line index and the [start, end) millisecond
window to remove. The audio is re-encoded (MP3 frame boundaries are not sample
accurate), the manifest marks after the cut are shifted, and the mark spanning
the cut is re-anchored to the cut point. Re-running is guarded by a check that
the cut window still contains the pause.
"""
import json
import shutil
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
AUDIO = ROOT / "audio"

# 暮江吟（四上）第二句：TTS 在「可怜」和「九月初三夜」之间插入约 230ms 静音。
# 640ms 处已基本无声，855ms 仍为静音，870ms 才进入「九」的发音。
FIXES = [
    {
        "id": "g4上_51",
        "line": 1,
        "start_ms": 640,
        "end_ms": 855,
        "reason": "可怜后面的多余停顿",
    },
]


def probe_ms(path):
    out = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(path),
    ], text=True)
    return round(float(out.strip()) * 1000)


def assert_silent(src, start_ms, end_ms):
    """Guard against accidentally cutting speech if the file was regenerated."""
    pcm = subprocess.run([
        "ffmpeg", "-v", "error", "-i", str(src), "-ac", "1", "-ar", "24000",
        "-af", "atrim=start=%f:end=%f" % (start_ms / 1000, end_ms / 1000),
        "-f", "s16le", "-",
    ], capture_output=True, check=True).stdout
    import array
    samples = array.array("h")
    samples.frombytes(pcm[:len(pcm) // 2 * 2])
    peak = max((abs(s) for s in samples), default=0) / 32768
    if peak > 0.03:
        raise SystemExit("Refusing to cut %s: peak %.3f in %d-%dms" %
                         (src, peak, start_ms, end_ms))


def shift_marks(marks, start, end):
    cut = end - start
    # 只延长紧挨裁剪点的前一个拼音，避免高亮提前跳到下一字
    prev = max((i for i, (_, e) in enumerate(marks) if e <= start), default=-1)
    out = []
    for i, (b, e) in enumerate(marks):
        if e <= start:
            if i == prev and start - e <= 100:
                e = start
            out.append([b, e])
        elif b >= end:
            out.append([b - cut, e - cut])
        else:
            # 跨越裁剪窗口的字：起点锚定到裁剪点，终点前移
            out.append([start, max(start, e - cut)])
    return out


def main():
    manifest_path = DATA / "audio_manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    backup_dir = Path(tempfile.mkdtemp(prefix="poetry-audio-backup-"))

    for fix in FIXES:
        piece = manifest["pieces"][fix["id"]]
        seg = piece["lines"][fix["line"]]
        if len(seg["parts"]) != 1:
            raise SystemExit("Multi-part line not supported: " + fix["id"])
        part = seg["parts"][0]
        src = ROOT / part["file"]
        start, end = fix["start_ms"], fix["end_ms"]
        old_duration = part["duration"]
        assert_silent(src, start, end)

        backup = backup_dir / src.name
        shutil.copy2(src, backup)
        tmp = src.with_name(src.stem + ".trim.tmp.mp3")
        # atrim 选择的是「保留」区间，所以要保留裁剪点前后两段再拼接
        subprocess.run([
            "ffmpeg", "-y", "-v", "error", "-i", str(src),
            "-filter_complex",
            "[0:a]atrim=end=%f,asetpts=PTS-STARTPTS[a];"
            "[0:a]atrim=start=%f,asetpts=PTS-STARTPTS[b];"
            "[a][b]concat=n=2:v=0:a=1[out]" %
                (start / 1000, end / 1000),
            "-map", "[out]",
            "-ac", "1", "-ar", "24000", "-b:a", "64k", str(tmp),
        ], check=True)
        tmp.replace(src)

        part["marks"] = shift_marks(part["marks"], start, end)
        part["duration"] = old_duration - (end - start)
        seg["duration"] = part["duration"]
        print("TRIM", fix["id"], "line", fix["line"], "%d-%dms" % (start, end),
              "duration", old_duration, "->", part["duration"],
              "backup", backup)

    manifest_path.write_text(
        json.dumps(manifest, ensure_ascii=False, separators=(",", ":")),
        encoding="utf-8",
    )
    print("wrote", manifest_path)


if __name__ == "__main__":
    main()
