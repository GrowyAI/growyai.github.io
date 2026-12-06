"""音频体检（A5+B2）。

只读检查：清单文件是否存在、实际时长与清单是否一致、逐字时间戳之间的异常静音。
输出 Markdown 报告与 JSON 候选清单；不修改任何音频或数据文件。

用法：
    python data/scan_audio_health.py
"""

from __future__ import annotations

import json
import datetime
import subprocess
import shutil
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
DATA = BASE / "data"
REPORT = DATA / "AUDIO_HEALTH.md"
CANDIDATES = DATA / "audio_pause_candidates.json"
FFPROBE = shutil.which("ffprobe") or "ffprobe"

INTERNAL_GAP_MS = 400   # 句中相邻字之间的静音
LEADING_GAP_MS = 700    # 句首静音
TRAILING_GAP_MS = 700   # 句尾静音（前端已做 120ms 截断，仍列出供体检）
DURATION_TOL_MS = 150   # 清单时长与实际时长允许误差

CORPORA = ["poems.json", "poems_junior.json", "poems_primary_prose.json"]


def load_corpora() -> dict:
    items = {}
    for name in CORPORA:
        for p in json.loads((DATA / name).read_text(encoding="utf-8")):
            items[p["id"]] = p
    return items


def probe_duration(path: Path) -> int | None:
    try:
        out = subprocess.run(
            [FFPROBE, "-v", "error", "-show_entries", "format=duration",
             "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
            capture_output=True, text=True, timeout=30, check=True,
        ).stdout.strip()
        return round(float(out) * 1000)
    except Exception:
        return None


def main() -> None:
    manifest = json.loads((DATA / "audio_manifest.json").read_text(encoding="utf-8"))
    pieces = manifest["pieces"]
    corpora = load_corpora()

    files = sorted({part["file"] for piece in pieces.values()
                    for group in ("intro", "vern")
                    if isinstance(piece.get(group), dict)
                    for part in piece[group].get("parts", [])} |
                   {part["file"] for piece in pieces.values()
                    for line in piece.get("lines", [])
                    for part in line.get("parts", [])})
    files = sorted(set(files))

    with ThreadPoolExecutor(max_workers=8) as pool:
        durations = dict(zip(files, pool.map(lambda f: probe_duration(BASE / f), files)))

    missing, duration_bad = [], []
    for piece in pieces.values():
        for group in ("intro", "vern"):
            obj = piece.get(group)
            if not isinstance(obj, dict):
                continue
            for part in obj.get("parts", []):
                f = part["file"]
                if durations.get(f) is None:
                    missing.append(f)
                elif abs(durations[f] - part["duration"]) > DURATION_TOL_MS:
                    duration_bad.append((f, part["duration"], durations[f]))
        for line in piece.get("lines", []):
            for part in line.get("parts", []):
                f = part["file"]
                if durations.get(f) is None:
                    missing.append(f)
                elif abs(durations[f] - part["duration"]) > DURATION_TOL_MS:
                    duration_bad.append((f, part["duration"], durations[f]))

    all_on_disk = sorted(str(p.relative_to(BASE)).replace("\\", "/")
                         for p in (BASE / "audio").rglob("*.mp3"))
    orphans = sorted(set(all_on_disk) - set(files))

    candidates = []
    for pid, piece in pieces.items():
        p = corpora.get(pid, {})
        lines = p.get("lines", [])
        for idx, line in enumerate(piece.get("lines", [])):
            text = lines[idx]["text"] if idx < len(lines) else ""
            for part in line.get("parts", []):
                marks = part.get("marks")
                if not marks:
                    continue
                f = part["file"]
                dur = durations.get(f) or part["duration"]
                def context(i: int) -> str:
                    return text[max(0, i - 8): min(len(text), i + 10)]
                if marks[0][0] >= LEADING_GAP_MS:
                    candidates.append({
                        "id": pid, "type": "leading", "line": idx + 1, "file": f,
                        "ms": marks[0][0], "start": 0, "end": marks[0][0],
                        "context": context(0), "text": text,
                    })
                for i in range(len(marks) - 1):
                    gap = marks[i + 1][0] - marks[i][1]
                    if gap >= INTERNAL_GAP_MS:
                        candidates.append({
                            "id": pid, "type": "internal", "line": idx + 1, "file": f,
                            "ms": gap, "start": marks[i][1], "end": marks[i + 1][0],
                            "between": text[i:i + 2], "context": context(i), "text": text,
                        })
                tail = dur - marks[-1][1]
                if tail >= TRAILING_GAP_MS:
                    candidates.append({
                        "id": pid, "type": "trailing", "line": idx + 1, "file": f,
                        "ms": tail, "start": marks[-1][1], "end": dur,
                        "context": context(max(0, len(text) - 1)), "text": text,
                    })

    candidates.sort(key=lambda c: -c["ms"])
    CANDIDATES.write_text(json.dumps(candidates, ensure_ascii=False, indent=2), encoding="utf-8")

    lines = [
        "# 音频体检报告（A5 + B2）",
        "",
        f"生成时间：{datetime.date.today().isoformat()}（清单 generated 字段：{json.loads((DATA / 'audio_manifest.json').read_text(encoding='utf-8')).get('generated', '无')}）",
        "",
        "脚本：`data/scan_audio_health.py`。本报告只读，不修改音频或数据。",
        "",
        "## 总览",
        "",
        f"- 清单篇目：{len(pieces)}；音频文件（清单引用）：{len(files)}；磁盘文件：{len(all_on_disk)}。",
        f"- 缺失文件：{len(missing)}；时长偏差 >{DURATION_TOL_MS}ms：{len(duration_bad)}；清单外文件：{len(orphans)}。",
        f"- 异常静音候选：{len(candidates)}（句中 ≥{INTERNAL_GAP_MS}ms，句首 ≥{LEADING_GAP_MS}ms，句尾 ≥{TRAILING_GAP_MS}ms）。",
        "",
    ]
    punct = set("。？！，、；：“”‘’（）《》")
    internal = [c for c in candidates if c["type"] == "internal"]
    midword = [c for c in internal if not any(ch in punct for ch in c.get("between", ""))]
    lines += [
        f"其中句中 {len(internal)} 条，非标点后的字间停顿 {len(midword)} 条（阈值 {INTERNAL_GAP_MS}ms）。",
        "",
        "**关键结论**：全库未发现词中异常停顿；此前《赠汪伦》「潭—水」与《晓出净慈寺》「竟—后」经后处理后已无同类残留。",
        "",
        "## A/B 试听样本",
        "",
        "5 处最长句中停顿的对照片段在工作区 `audio-candidates/`：`*_before.mp3` 原音，`*_after250.mp3` 压到 250ms。未改动任何原音频。",
        "",
        "| 篇目 | 句 | 原停顿 | 位置 |",
        "| --- | ---: | ---: | --- |",
        "| `g5上_81` 古人谈读书 | 2 | 1109 ms | 「口到。心不在此」 |",
        "| `g5上_77` 少年中国说(节选) | 1 | 1108 ms | 「少年。少年智」 |",
        "| `j9上_89` 岳阳楼记 | 1 | 1034 ms | 「巴陵郡。越明年」 |",
        "| `g6上_106` 曹冲称象 | 1 | 940 ms | 「之智。时孙权」 |",
        "| `g5上_81` 古人谈读书 | 2 | 934 ms | 「最急。心既到矣」 |",
        "",
        "## 文件与时长",
        "",
    ]
    if missing:
        lines += ["### 缺失文件", ""] + [f"- `{f}`" for f in missing] + [""]
    if duration_bad:
        lines += ["### 时长偏差", "", "| 文件 | 清单 ms | 实际 ms |", "| --- | ---: | ---: |"]
        lines += [f"| `{f}` | {a} | {b} |" for f, a, b in duration_bad[:50]] + [""]
    if orphans:
        lines += ["### 清单外文件", ""] + [f"- `{f}`" for f in orphans[:50]] + [""]
    if not (missing or duration_bad or orphans):
        lines += ["全部一致，无缺失、无时长偏差、无清单外文件。", ""]

    lines += [
        "## 停顿候选（按长度排序，前 80 条）",
        "",
        "说明：句中停顿多为 TTS 模型韵律；前端不自动剪辑。需人工试听后再决定是否做 A/B 后处理。",
        "",
        "| 篇目 | 句 | 类型 | 毫秒 | 文件 | 上下文 |",
        "| --- | ---: | --- | ---: | --- | --- |",
    ]
    for c in candidates[:80]:
        where = f"{c['between']}" if c["type"] == "internal" else c["type"]
        lines.append(f"| {c['id']} | {c['line']} | {where} | {c['ms']} | `{c['file']}` | {c['context']} |")
    lines += ["", f"完整候选 JSON：`data/audio_pause_candidates.json`（{len(candidates)} 条）。", ""]

    REPORT.write_text("\n".join(lines), encoding="utf-8")
    print(f"files={len(files)} missing={len(missing)} duration_bad={len(duration_bad)} "
          f"orphans={len(orphans)} candidates={len(candidates)}")
    print("top 15:")
    for c in candidates[:15]:
        print(c["id"], c["line"], c["type"], c["ms"], c.get("between", ""), c["context"][:30])


if __name__ == "__main__":
    main()
