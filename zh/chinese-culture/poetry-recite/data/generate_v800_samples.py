# -*- coding: utf-8 -*-
"""生成 800 万免费档音色对比样本（默认 1.0× 语速）。

音色：智云 101004 / 亲和女声 0 / 智萌 101015。
文本：沿用项目既有 A/B 测试文本（古诗、古文、现代文各一段）。
语速：默认 Speed=0（1.0×），播放速度由使用方自行调整。
若要复现旧版 0.7× 样本：--speed -1.5 --out v800
"""

import argparse
import base64
import json
import os
import shutil
import uuid
from pathlib import Path

from tencentcloud.common import credential
from tencentcloud.tts.v20190823 import tts_client, models

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "samples" / "v800"
BASE = ROOT / "samples"

VOICES = [
    (101004, "智云", "zhiyun", 16000, "精品 · 通用男声"),
    (0, "亲和女声", "qinhe", 16000, "基础 · 亲和女声"),
    (101015, "智萌", "zhimeng", 16000, "精品 · 男童声"),
]

BASELINE_VOICE_TYPE = 501003
BASELINE_RATE = 24000

POEM_SSML = (
    "<speak>"
    '<phoneme alphabet="py" ph="zhao1">朝</phoneme>辞白帝彩云间，'
    '千里江陵一日<phoneme alphabet="py" ph="huan2">还</phoneme>。'
    '两岸猿声啼不住，轻舟已过万<phoneme alphabet="py" ph="chong2">重</phoneme>山。'
    "</speak>"
)
POEM_PLAIN = "朝辞白帝彩云间，千里江陵一日还。两岸猿声啼不住，轻舟已过万重山。"
JUNIOR = "予独爱莲之出淤泥而不染，濯清涟而不妖，中通外直，不蔓不枝，香远益清，亭亭净植，可远观而不可亵玩焉。"
PROSE = (
    "花生的好处很多，有一样最可贵。它的果实埋在地里，不像桃子、石榴、苹果那样，"
    "把鲜红嫩绿的果实高高地挂在枝上，使人一见就生爱慕之心。"
)

TEXTS = [
    ("poem", "古诗 · 早发白帝城（多音字强制注音）", POEM_SSML, POEM_PLAIN),
    ("junior", "古文 · 爱莲说", JUNIOR, JUNIOR),
    ("prose", "现代文 · 落花生（五上）", PROSE, PROSE),
]


def _cred_from_env():
    sid = os.environ.get("TENCENTCLOUD_SECRET_ID")
    skey = os.environ.get("TENCENTCLOUD_SECRET_KEY")
    if sid and skey:
        return sid, skey
    try:
        import winreg
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment")

        def read(name):
            try:
                return winreg.QueryValueEx(key, name)[0]
            except FileNotFoundError:
                return ""

        return read("TENCENTCLOUD_SECRET_ID"), read("TENCENTCLOUD_SECRET_KEY")
    except Exception:
        return "", ""


def synthesize(client, text, voice_type, sample_rate, stem, speed):
    req = models.TextToVoiceRequest()
    req.Text = text
    req.SessionId = str(uuid.uuid4())
    req.VoiceType = voice_type
    req.Codec = "mp3"
    req.SampleRate = sample_rate
    req.Speed = speed
    req.Volume = 0
    req.EnableSubtitle = True
    resp = client.TextToVoice(req)
    audio = base64.b64decode(resp.Audio)
    (OUT / (stem + ".mp3")).write_bytes(audio)
    subs = []
    for s in (resp.Subtitles or []):
        subs.append({
            "text": s.Text,
            "begin": s.BeginTime,
            "end": s.EndTime,
            "phoneme": s.Phoneme,
        })
    (OUT / (stem + ".json")).write_text(
        json.dumps({"subtitles": subs}, ensure_ascii=False, indent=1),
        encoding="utf-8",
    )
    duration_ms = max([s["end"] for s in subs], default=0)
    return {"bytes": len(audio), "duration_ms": duration_ms, "subtitles": len(subs)}


def meta_from_existing(stem):
    mp3 = OUT / (stem + ".mp3")
    js = OUT / (stem + ".json")
    subs = []
    if js.exists():
        subs = json.loads(js.read_text(encoding="utf-8")).get("subtitles", [])
    return {
        "bytes": mp3.stat().st_size if mp3.exists() else 0,
        "duration_ms": max([s["end"] for s in subs], default=0),
        "subtitles": len(subs),
    }


def fmt_size(n):
    return "%.1f KB" % (n / 1024)


def fmt_duration(ms):
    return "%.1fs" % (ms / 1000) if ms else "-"


def render_index(rows_by_group, speed_label, baseline_reused=False):
    note = ("候选音色合成语速 " + speed_label + " · 新样本 16kHz MP3 · 播放速度请自行调整。"
            + ("智宇基线因大模型额度已用尽，沿用旧 0.7× 样本，仅作音色参考、不作语速对照。"
               if baseline_reused else "智宇基线同语速生成。")
            + "古诗已用 SSML 强制：朝 zhāo、还 huán、重 chóng。")
    parts = [
        "<!doctype html><html lang='zh-CN'><head><meta charset='utf-8'>",
        "<meta name='viewport' content='width=device-width,initial-scale=1'>",
        "<title>800万免费档音色对比</title><style>",
        "body{background:#faf8f5;color:#2e2a26;font-family:system-ui,-apple-system,'Microsoft YaHei',sans-serif;",
        "max-width:920px;margin:0 auto;padding:24px 18px 60px;line-height:1.6}",
        "h1{font-size:23px;margin:0 0 4px}p.sub{color:#7b7168;font-size:13px;margin:0 0 22px}",
        "h2{font-size:16px;margin:28px 0 6px;padding-bottom:6px;border-bottom:1px solid #e6ded3}",
        "p.text{font-size:14px;color:#5b534b;margin:0 0 12px}",
        "table{width:100%;border-collapse:collapse;font-size:13px}",
        "th,td{text-align:left;padding:8px 6px;border-bottom:1px solid #f0eae2;vertical-align:middle}",
        "th{color:#7b7168;font-weight:600;font-size:12px}",
        "td.name{width:150px;font-weight:600}td.meta{width:200px;color:#7b7168;white-space:nowrap}",
        "audio{width:100%;min-width:220px;height:34px}",
        "code{background:#f0eae2;padding:1px 5px;border-radius:4px;font-size:12px}",
        ".base{background:#fbf3e7}",
        "</style></head><body><h1>800万免费档音色对比</h1>",
        "<p class='sub'>" + note + "</p>",
    ]
    for group, title, plain, rows in rows_by_group:
        parts.append("<h2>" + title + "</h2><p class='text'>" + plain + "</p>")
        parts.append("<table><tr><th>音色</th><th>参数 / 大小 / 时长</th><th>试听</th></tr>")
        for name, vt, rate, label, meta, stem, is_base in rows:
            cls = " class='base'" if is_base else ""
            parts.append(
                "<tr" + cls + "><td class='name'>" + name + "<br><code>" + vt + "</code></td>"
                "<td class='meta'>" + label + " · " + str(rate) + "Hz<br>"
                + fmt_size(meta["bytes"]) + " · " + fmt_duration(meta["duration_ms"]) + "</td>"
                "<td><audio controls preload='none' src='" + stem + ".mp3'></audio></td></tr>"
            )
        parts.append("</table>")
    parts.append("</body></html>")
    (OUT / "index.html").write_text("".join(parts), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--speed", type=float, default=0.0,
                        help="TTS Speed: 0=1.0x(default), -1=0.8x, -1.5=0.7x")
    parser.add_argument("--out", default="v800_normal", help="output folder under samples/")
    parser.add_argument("--baseline", choices=("regen", "keep"), default="regen",
                        help="regenerate 智宇 at the same speed, or reuse existing samples")
    args = parser.parse_args()

    global OUT
    OUT = ROOT / "samples" / args.out

    sid, skey = _cred_from_env()
    if not sid or not skey:
        raise SystemExit("Credentials not found. Set TENCENTCLOUD_SECRET_ID / TENCENTCLOUD_SECRET_KEY first.")
    OUT.mkdir(parents=True, exist_ok=True)
    client = tts_client.TtsClient(credential.Credential(sid, skey), "ap-guangzhou")

    speed_label = "%.1f×" % (1 + args.speed * 0.2)
    if args.speed == 0:
        speed_label += "（默认）"

    rows_by_group = []
    baseline_reused = args.baseline == "keep"
    for key, title, ssml, plain in TEXTS:
        baseline_stem = key + "_zhiyu"
        baseline_name = "智宇（基线）"
        baseline_meta = None
        if args.baseline == "regen":
            try:
                baseline_meta = synthesize(
                    client, ssml, BASELINE_VOICE_TYPE, BASELINE_RATE, baseline_stem, args.speed
                )
                print("OK", baseline_stem, "voice", BASELINE_VOICE_TYPE,
                      fmt_size(baseline_meta["bytes"]), fmt_duration(baseline_meta["duration_ms"]))
            except Exception as exc:
                print("Baseline regen failed, reuse existing:", type(exc).__name__, str(exc)[:120])
                baseline_name = "智宇（旧 0.7× 基线）"
                baseline_reused = True
        if baseline_meta is None:
            for ext in ("mp3", "json"):
                src = BASE / (baseline_stem + "." + ext)
                if src.exists():
                    shutil.copy2(src, OUT / (baseline_stem + "." + ext))
            baseline_meta = meta_from_existing(baseline_stem)

        rows = [(
            baseline_name, str(BASELINE_VOICE_TYPE), BASELINE_RATE, "大模型 · 阅读男声",
            baseline_meta, baseline_stem, True,
        )]
        for voice_type, name, slug, rate, label in VOICES:
            stem = key + "_" + slug
            try:
                meta = synthesize(client, ssml, voice_type, rate, stem, args.speed)
                note = ""
            except Exception as exc:
                # 个别基础音色对 SSML 兼容不稳；失败则退回纯文本。
                print("SSML failed, retry plain:", stem, type(exc).__name__, str(exc)[:120])
                meta = synthesize(client, plain, voice_type, rate, stem, args.speed)
                note = "（纯文本）"
            print("OK", stem, "voice", voice_type, fmt_size(meta["bytes"]),
                  fmt_duration(meta["duration_ms"]), note)
            rows.append((name + note, str(voice_type), rate, label, meta, stem, False))
        rows_by_group.append((key, title, plain, rows))

    render_index(rows_by_group, speed_label, baseline_reused)
    print("index", OUT / "index.html")


if __name__ == "__main__":
    main()
