"""Generate A/B voice samples with Tencent Cloud TTS.

Credentials are read from the user-level Windows environment (setx) or the
process environment. Secret values are never printed or written to disk.
"""

import base64
import json
import os
import uuid
from pathlib import Path

from tencentcloud.common import credential
from tencentcloud.tts.v20190823 import tts_client, models

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "samples"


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


VOICES = [
    (501000, "智斌", "zhibin"),
    (501003, "智宇", "zhiyu"),
    (501002, "智菊", "zhiju"),
    (601013, "爱小伊", "aixiaoyi"),
]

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
    "花生底用处固然很多；但有一样是很可贵的。这小小的豆不像那好看的苹果、桃子、石榴，"
    "把他们底果实悬在枝上，鲜红嫩绿的颜色，令人一望而发生羡慕底心。"
)
POLY_PLAIN = "少小离家老大回，乡音无改鬓毛衰。"
POLY_FIXED = (
    "<speak>少小离家老大回，乡音无改鬓毛"
    '<phoneme alphabet="py" ph="cui1">衰</phoneme>。</speak>'
)

TEXTS = [
    ("poem", "小学古诗 · 早发白帝城（多音字已强制注音）", POEM_SSML),
    ("junior", "初中古文 · 爱莲说", JUNIOR),
    ("prose", "小学高年级白话 · 落花生（五上）", PROSE),
]


def synthesize(client, text, voice_type, stem):
    req = models.TextToVoiceRequest()
    req.Text = text
    req.SessionId = str(uuid.uuid4())
    req.VoiceType = voice_type
    req.Codec = "mp3"
    req.SampleRate = 24000
    req.Speed = -1.5          # about 0.7x, matching the app default
    req.Volume = 0
    req.EnableSubtitle = True
    resp = client.TextToVoice(req)
    audio = base64.b64decode(resp.Audio)
    mp3 = OUT / (stem + ".mp3")
    mp3.write_bytes(audio)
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
    return len(audio), len(subs)


def render_index(rows):
    parts = [
        "<!doctype html><html lang='zh-CN'><head><meta charset='utf-8'>",
        "<meta name='viewport' content='width=device-width,initial-scale=1'>",
        "<title>音色试听样本</title><style>",
        "body{background:#faf8f5;color:#2e2a26;font-family:system-ui,-apple-system,'Microsoft YaHei',sans-serif;",
        "max-width:860px;margin:0 auto;padding:24px 18px 60px;line-height:1.6}",
        "h1{font-size:22px;margin:0 0 4px}", "p.sub{color:#7b7168;font-size:13px;margin:0 0 24px}",
        "h2{font-size:16px;margin:28px 0 6px;padding-bottom:6px;border-bottom:1px solid #e6ded3}",
        "p.text{font-size:14px;color:#5b534b;margin:0 0 12px}",
        "div.row{display:flex;align-items:center;gap:14px;padding:8px 0;border-bottom:1px solid #f0eae2}",
        "div.name{width:88px;flex:none;font-size:14px;font-weight:600}", "audio{flex:1;height:36px}",
        "code{background:#f0eae2;padding:1px 5px;border-radius:4px;font-size:12px}",
        "</style></head><body><h1>音色试听样本</h1>",
        "<p class='sub'>腾讯云 TTS · 语速约 0.7× · 24kHz MP3 · 共 13 条。多音字句已用 SSML 强制读音：朝 zhāo、还 huán、重 chóng。</p>",
    ]
    current = None
    for group, name, text, voice_name, stem in rows:
        if group != current:
            current = group
            plain = {"poem": POEM_PLAIN, "poem_plain": POEM_PLAIN,
                     "polyphone": POLY_PLAIN}.get(group, text)
            parts.append("<h2>" + name + "</h2><p class='text'>" + plain + "</p>")
        parts.append("<div class='row'><div class='name'>" + voice_name +
                     "</div><audio controls preload='none' src='" + stem + ".mp3'></audio></div>")
    parts.append("</body></html>")
    (OUT / "index.html").write_text("".join(parts), encoding="utf-8")


def main():
    sid, skey = _cred_from_env()
    if not sid or not skey:
        raise SystemExit("Credentials not found. Set TENCENTCLOUD_SECRET_ID / TENCENTCLOUD_SECRET_KEY first.")
    OUT.mkdir(exist_ok=True)
    client = tts_client.TtsClient(credential.Credential(sid, skey), "ap-guangzhou")
    rows = []
    for key, name, text in TEXTS:
        for vt, vname, slug in VOICES:
            stem = key + "_" + slug
            size, nsub = synthesize(client, text, vt, stem)
            rows.append((key, name, text, vname, stem))
            print("OK", stem, "voice", vt, "bytes", size, "subtitles", nsub)
    size, nsub = synthesize(client, POEM_PLAIN, 501000, "poem_zhibin_plain")
    rows.append(("poem_plain", "小学古诗 · 早发白帝城（未注音，对照）", POEM_PLAIN, "智斌（对照）", "poem_zhibin_plain"))
    print("OK poem_zhibin_plain bytes", size, "subtitles", nsub)
    for stem, label, text in [
        ("polyphone_cuiplain", "默认读音", POLY_PLAIN),
        ("polyphone_cuifixed", "强制 cuī", POLY_FIXED),
    ]:
        size, nsub = synthesize(client, text, 501000, stem)
        rows.append(("polyphone", "多音字 A/B · 回乡偶书「衰」", POLY_PLAIN, label, stem))
        print("OK", stem, "bytes", size, "subtitles", nsub)
    render_index(rows)
    print("index", OUT / "index.html")


if __name__ == "__main__":
    main()
