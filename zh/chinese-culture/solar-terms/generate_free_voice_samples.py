#!/usr/bin/env python3
"""Final A/B samples for the shortlisted Tencent Cloud TTS free-tier voices.

Three shortlisted voices, one new English sentence at default speed:
  - From this day on, the cold winter steps back, and the warm spring officially begins.

Speech settings: Speed 0 (default), mp3, 16 kHz, PrimaryLanguage 2=en.
Credentials come from process/user env. Secret values are never printed.
"""

import base64
import shutil
import subprocess
import sys
import uuid
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from generate_audio import chunk_text, read_credentials  # noqa: E402

from tencentcloud.common import credential  # noqa: E402
from tencentcloud.tts.v20190823 import tts_client, models  # noqa: E402

OUT = HERE / "voice-samples-free"
PARTS = OUT / "_parts"

VOICES = [
    (101004, "智云 101004 · 通用男声", "zhiyun", 16000),
    (0, "基础 0 · 亲和女声", "base0", 16000),
    (101015, "智萌 101015 · 男童声", "zhimeng", 16000),
]
EXAMPLES = [
    ("英文一句", "en", "From this day on, the cold winter steps back, and the "
     "warm spring officially begins.", 2, "01_en"),
]


def get_client():
    sid, skey = read_credentials()
    if not (sid and skey):
        raise SystemExit("Credentials not found.")
    return tts_client.TtsClient(credential.Credential(sid, skey), "ap-guangzhou")


def clean():
    OUT.mkdir(exist_ok=True)
    PARTS.mkdir(exist_ok=True)
    for path in list(OUT.glob("*.mp3")) + list(PARTS.glob("*.mp3")):
        path.unlink()


def concat(parts, out):
    if len(parts) == 1:
        shutil.copyfile(parts[0], out)
        return
    list_file = out.with_name(out.stem + ".concat.txt")
    list_file.write_text(
        "".join("file '" + str(p).replace("'", "'\\''") + "'\n" for p in parts),
        encoding="utf-8",
    )
    subprocess.run(
        [shutil.which("ffmpeg") or "ffmpeg", "-y", "-f", "concat", "-safe", "0",
         "-i", str(list_file), "-c", "copy", str(out)],
        check=True, capture_output=True,
    )
    list_file.unlink(missing_ok=True)


def synth(job):
    path = PARTS / job["name"]
    req = models.TextToVoiceRequest()
    req.Text = job["text"]
    req.SessionId = str(uuid.uuid4())
    req.VoiceType = job["vt"]
    req.Codec = "mp3"
    req.SampleRate = job["rate"]
    req.Speed = 0
    req.Volume = 0
    req.EnableSubtitle = False
    req.PrimaryLanguage = job["lang_id"]
    resp = get_client().TextToVoice(req)
    data = base64.b64decode(resp.Audio)
    path.write_bytes(data)
    return job["name"], len(data)


def build_jobs():
    jobs, rows = [], []
    for vt, label, slug, rate in VOICES:
        for kind, short, text, lang_id, stem in EXAMPLES:
            lang = "en" if short == "en" else "zh"
            chunks = chunk_text(text, lang)
            parts = []
            for pi, chunk in enumerate(chunks):
                name = "%s_%s_p%d.mp3" % (slug, short, pi)
                jobs.append({"name": name, "text": chunk, "vt": vt,
                             "rate": rate, "lang_id": lang_id})
                parts.append(PARTS / name)
            rows.append({
                "vt": vt, "label": label, "kind": kind, "short": short,
                "text": text, "file": "%s_%s.mp3" % (slug, short),
                "parts": parts, "rate": rate,
            })
    return jobs, rows


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def render(rows):
    parts = [
        "<!doctype html><html lang='zh-CN'><head><meta charset='utf-8'>",
        "<meta name='viewport' content='width=device-width,initial-scale=1'>",
        "<title>免费音色终选试听 · 二十四节气</title><style>",
        "body{background:#faf8f5;color:#2e2a26;font-family:system-ui,-apple-system,'Microsoft YaHei',sans-serif;",
        "max-width:920px;margin:0 auto;padding:24px 18px 60px;line-height:1.6}",
        "h1{font-size:22px;margin:0 0 4px}p.sub{color:#7b7168;font-size:13px;margin:0 0 22px}",
        "h2{font-size:17px;margin:30px 0 4px;padding-bottom:6px;border-bottom:1px solid #e6ded3}",
        "p.text{font-size:14px;color:#5b534b;margin:6px 0 12px}",
        "div.row{display:flex;align-items:center;gap:14px;padding:8px 0;border-bottom:1px solid #f0eae2}",
        "div.name{width:220px;flex:none;font-size:14px;font-weight:600}",
        "div.name small{display:block;font-weight:400;color:#8a8076;font-size:12px}",
        "audio{flex:1;min-width:0;height:36px}",
        "@media(max-width:640px){div.row{display:block;padding:10px 0}div.name{width:auto;margin-bottom:6px}audio{width:100%}}",
        ".note{font-size:12px;color:#8a8076;margin-top:26px}",
        "</style></head><body><h1>免费音色终选试听 · 3 个精选音色</h1>",
        "<p class='sub'>免费资源包 800 万字符 · 默认语速 · 16kHz MP3 · 新英文一句</p>",
    ]
    for kind, short, text, lang_id, stem in EXAMPLES:
        parts.append("<h2>" + esc(kind) + "</h2>")
        parts.append("<p class='text'>" + esc(text) + "</p>")
        for r in rows:
            if r["short"] != short:
                continue
            detail = "VoiceType %s · PrimaryLanguage %s" % (r["vt"], lang_id)
            parts.append("<div class='row'><div class='name'>" + esc(r["label"]) +
                         "<small>" + detail + "</small></div><audio controls preload='none' src='" +
                         esc(r["file"]) + "'></audio></div>")
    parts.append("<p class='note'>默认语速（Speed 0）。全部来自基础 / 精品免费音色包，"
                 "大模型音色当前不可用。</p>")
    parts.append("</body></html>")
    (OUT / "index.html").write_text("".join(parts), encoding="utf-8")


def main():
    clean()
    jobs, rows = build_jobs()
    get_client()
    done = 0
    with ThreadPoolExecutor(max_workers=4) as pool:
        futures = [pool.submit(synth, j) for j in jobs]
        for future in as_completed(futures):
            name, size = future.result()
            done += 1
            if done % 4 == 0:
                print("synth", done, "/", len(jobs), name, flush=True)
    for r in rows:
        concat(r["parts"], OUT / r["file"])
    render(rows)
    print("samples", OUT / "index.html", flush=True)
    print("generated", len(jobs), "chunks;", len(rows), "comparison rows", flush=True)


if __name__ == "__main__":
    main()
