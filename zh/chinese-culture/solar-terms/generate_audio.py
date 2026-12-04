#!/usr/bin/env python3
"""Generate the 24-term Chinese/English audio pack with Tencent Cloud TTS.

Reference implementation: zh/chinese-culture/poetry-recite/data/generate_audio.py

Speech settings
  Chinese: VoiceType 501003 (智宇), Speed -1 (0.8x), 24 kHz MP3
  English: VoiceType 501008 (WeJames), Speed -1 (0.8x), 24 kHz MP3

Dash handling
  A dash used as a separator reads badly ("East wind melts the ice – A warm
  east wind blows"). For SPEECH ONLY this script replaces:
    Chinese  —— / —  ->  。
    English  – / —    ->  .  (next letter capitalised)
  Hyphens inside words (e.g. "Egg-fighting") are never touched.
  The source data and the on-page text are left unchanged.

Usage:
    python generate_audio.py
    python generate_audio.py --ids lichun,yushui
    python generate_audio.py --force

Credentials come from the process environment or user-level Windows
environment variables. Secret values are never printed or written to disk.
"""

import argparse
import base64
import json
import re
import shutil
import subprocess
import threading
import time
import uuid
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from tencentcloud.common import credential
from tencentcloud.tts.v20190823 import tts_client, models

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "ui-data.js"
OUT = HERE / "audio"
MANIFEST_JSON = HERE / "audio_manifest.json"
MANIFEST_JS = HERE / "audio-manifest.js"

VOICES = {
    "zh": {"id": 501003, "name": "智宇"},
    "en": {"id": 501008, "name": "WeJames"},
}
SPEED = -1.0
BASE_RATE = 0.8
SAMPLE_RATE = 24000
LIMIT = {"zh": 140, "en": 120}
WORKERS = 4

_local = threading.local()


def read_credentials():
    import os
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


def get_client():
    client = getattr(_local, "client", None)
    if client is None:
        sid, skey = read_credentials()
        if not (sid and skey):
            raise SystemExit(
                "Credentials not found. Set TENCENTCLOUD_SECRET_ID / TENCENTCLOUD_SECRET_KEY first."
            )
        client = tts_client.TtsClient(credential.Credential(sid, skey), "ap-guangzhou")
        _local.client = client
    return client


def load_terms():
    raw = SOURCE.read_text(encoding="utf-8")
    data = json.loads(raw[raw.index("=") + 1:].rstrip().rstrip(";"))
    return data["terms"]


# 朗读文本专用处理：页面文字与源数据一律不动。
# 中文：源文「蛰（zhé）虫始振」会被 TTS 读成「蛰 zhe 虫始振」，拼音重复。
#   处理 = 删掉括号拼音；多音字/生僻字按注音换成同音常见字，确保读音以拼音为准。
PINYIN_BODY = r"[a-zāáǎàēéěèīíǐìōóǒòūúǔùǖǘǚǜüêńňǹ]+(?:\s+[a-zāáǎàēéěèīíǐìōóǒòūúǔùǖǘǚǜüêńňǹ]+)*"
PINYIN_PAREN = re.compile(r"（" + PINYIN_BODY + r"）")
ZH_ANNOTATED = re.compile(r"([\u4e00-\u9fff]{1,2})（(" + PINYIN_BODY + r")）")

# 生僻字：TTS 按字形读错或读不出，换成拼音对应的常见同音字
ZH_READ_AS = {
    "鴽": "如", "鵙": "菊", "鹖": "河", "鸲": "够", "溽": "入",
    "陟": "至", "蜃": "慎", "雉": "至", "蜇": "蛰", "獭": "塔",
}
# 多音字：仅当注音与常用读音不同时替换
ZH_POLYPHONE = {
    ("见", "xiàn"): "现", ("乡", "xiàng"): "向",
    ("蛤", "gé"): "革", ("靡", "mí"): "迷",
}

# 英文：页面里的拼音转写会被 WeJames 按英文自然拼读读坏。
# 朗读时替换为文中已有的英文释义，页面文字不变。
# 例外：引号内、后面跟 means / meant / in 的拼音是「某个汉字的意思」，
# 换成对应汉字，让英文音色读出汉字音而不是逐个念拼音字母。
#   “zhi” means ... → “至” means ...
EN_PINYIN_HANZI = {
    "li": "立", "jing": "惊", "zhe": "蛰", "fen": "分", "xia": "夏",
    "shu": "暑", "shǔ": "暑", "chu": "处", "he": "禾", "deng": "登",
    "xiu": "羞", "hua": "花", "dong": "冬", "zhi": "至",
}
EN_PINYIN_MEANS = re.compile(
    r'(["“])([A-Za-zāáǎàēéěèīíǐìōóǒòūúǔùǖǘǚǜü]+)(["”])(?=\s+(?:means|meant|in\b))',
    re.I,
)


def en_pinyin_repl(match):
    hanzi = EN_PINYIN_HANZI.get(match.group(2).lower())
    return match.group(1) + hanzi + match.group(3) if hanzi else match.group(0)


EN_SPEECH_FIX = [
    ("such as Guàn Guàn Ròu (stewed meat in a jar)",
     "such as stewed meat in a jar"),
    ("eating pears (Lí)", "eating pears"),
    ("“Lí” sounds like “to leave,”",
     "the Chinese word for pears sounds like “to leave,”"),
    ("Chinese toon (xiāng chūn)", "Chinese toon"),
    ("The character “至” (zhì) means", "This name means"),
    ("Eat Cí Ba – In southern China, people eat sweet sticky rice balls called Cí Ba.",
     "Eat sweet sticky rice balls – In southern China, people enjoy a sweet, sticky rice treat."),
    ("called “Shao Xian Cao” (grass jelly)", "called grass jelly"),
    ("Tie Qiu Biao (fattening up in autumn)", "Fattening up in autumn"),
    ("This is called “Tie Qiu Biao.”", "This is called “fattening up in autumn.”"),
    ("Ken Qiu (biting autumn)", "Biting autumn"),
    ("called “Ken Qiu.”", "called “biting autumn.”"),
    ("small plain sticky rice balls (Tangyuan)", "small plain sweet rice balls"),
    ("they called it “Dong Zhi” (Winter's Extreme).",
     "they called it “Winter's Extreme.”"),
    ("Eat dumplings or Tangyuan –", "Eat dumplings or sweet rice balls –"),
    ("called Tangyuan, which", "called sweet rice balls, which"),
    ("soft and sticky “Nian Gao” (rice cakes)", "soft and sticky rice cakes"),
    ("Ban Xia starts to grow – Ban Xia is a medicinal herb",
     "A medicinal herb starts to grow – This herb prefers"),
    ("named “Ban Xia” (meaning “half-summer”)",
     "named for growing in the middle of summer"),
]


def normalize_speech(text, lang):
    """Source text -> speech text. Separators, pinyin and transliterations only."""
    text = re.sub(r"\s+", " ", text).strip()
    if lang == "zh":
        text = text.replace("——", "。").replace("—", "。")

        def zh_repl(match):
            hanzi, pinyin = match.group(1), match.group(2)
            return "".join(
                ZH_POLYPHONE.get((ch, pinyin), ZH_READ_AS.get(ch, ch))
                for ch in hanzi
            )

        text = ZH_ANNOTATED.sub(zh_repl, text)
        return PINYIN_PAREN.sub("", text)

    for src, dst in EN_SPEECH_FIX:
        text = text.replace(src, dst)
    text = EN_PINYIN_MEANS.sub(en_pinyin_repl, text)

    def repl(match):
        tail = match.group(1) or ""
        if tail and tail[0].islower():
            tail = tail[0].upper() + tail[1:]
        return ". " + tail

    return re.sub(r"\s*[–—]\s*(\S*)", repl, text)


def chunk_text(text, lang):
    limit = LIMIT[lang]
    text = text.strip()
    if not text:
        return [""]

    if lang == "zh":
        marks = "，。！？；：、"
        segments = []
        buf = ""
        for ch in text:
            buf += ch
            if ch in marks and len(buf) >= limit // 2:
                segments.append(buf)
                buf = ""
        if buf:
            segments.append(buf)
        chunks = []
        cur = ""
        for seg in segments:
            while cur and len(cur) + len(seg) > limit:
                chunks.append(cur)
                cur = ""
            while len(seg) > limit:
                chunks.append(seg[:limit])
                seg = seg[limit:]
            cur += seg
        if cur:
            chunks.append(cur)
        return chunks

    sentences = re.split(r"(?<=[.!?])\s+", text)
    chunks = []
    cur = ""
    for sentence in sentences:
        sentence = sentence.strip()
        while len(sentence) > limit:
            if cur:
                chunks.append(cur)
                cur = ""
            cut = sentence.rfind(" ", 0, limit)
            if cut <= 0:
                cut = limit
            chunks.append(sentence[:cut].strip())
            sentence = sentence[cut:].strip()
        if not sentence:
            continue
        if cur and len(cur) + 1 + len(sentence) <= limit:
            cur += " " + sentence
        else:
            if cur:
                chunks.append(cur)
            cur = sentence
    if cur:
        chunks.append(cur)
    return chunks or [""]


def synthesize(job):
    """One TTS chunk -> one MP3; skip existing files unless --force."""
    path = job["abs"]
    if path.exists() and not job["force"]:
        return job, False
    path.parent.mkdir(parents=True, exist_ok=True)
    error = None
    for attempt in range(4):
        try:
            req = models.TextToVoiceRequest()
            req.Text = job["text"]
            req.SessionId = str(uuid.uuid4())
            req.VoiceType = VOICES[job["lang"]]["id"]
            req.Codec = "mp3"
            req.SampleRate = SAMPLE_RATE
            req.Speed = SPEED
            req.Volume = 0
            req.EnableSubtitle = False
            resp = get_client().TextToVoice(req)
            path.write_bytes(base64.b64decode(resp.Audio))
            return job, True
        except Exception as exc:  # transient API / network errors
            error = exc
            if attempt < 3:
                time.sleep(1.5 * (attempt + 1) + (uuid.uuid4().int % 7) / 10)
    raise RuntimeError("TTS failed for " + str(path) + ": " + repr(error))


def concat_mp3(parts, out):
    if len(parts) == 1:
        shutil.copyfile(parts[0], out)
        return
    list_file = out.with_name(out.stem + ".concat.txt")
    list_file.write_text(
        "".join("file '" + str(p).replace("'", "'\\''") + "'\n" for p in parts),
        encoding="utf-8",
    )
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise SystemExit("ffmpeg not found; needed to join TTS chunks.")
    subprocess.run(
        [ffmpeg, "-y", "-f", "concat", "-safe", "0", "-i", str(list_file),
         "-c", "copy", str(out)],
        check=True, capture_output=True,
    )
    list_file.unlink(missing_ok=True)


def duration_of(path):
    probe = shutil.which("ffprobe")
    if not probe:
        return 0.0
    result = subprocess.run(
        [probe, "-v", "error", "-show_entries", "format=duration",
         "-of", "default=nw=1:nk=1", str(path)],
        capture_output=True, text=True,
    )
    try:
        return round(float(result.stdout.strip()), 3)
    except ValueError:
        return 0.0


def build_jobs(terms, wanted, force):
    jobs = []
    plan = {"terms": {}, "full": {}}
    for term in terms:
        tid = term["id"]
        if wanted and tid not in wanted:
            continue
        entry = {
            "id": tid,
            "order": term["order"],
            "nameZh": term["name_zh"],
            "nameEn": term["name_en"],
            "season": term["season"],
            "units": [],
            "vocabulary": [],
            "full": {},
        }
        for ui, unit in enumerate(term["units"]):
            item = {
                "type": unit["type"],
                "label": unit["label"],
                "sourceText": {"zh": unit.get("zh"), "en": unit.get("en")},
                "audio": {},
            }
            for lang in ("zh", "en"):
                source = unit.get(lang) or ""
                speech = normalize_speech(source, lang)
                parts = []
                for pi, chunk in enumerate(chunk_text(speech, lang)):
                    rel = "audio/%s/%02d_%s_%s_p%d.mp3" % (tid, ui, unit["type"], lang, pi)
                    job = {
                        "abs": HERE / rel,
                        "rel": rel,
                        "text": chunk,
                        "lang": lang,
                        "force": force,
                    }
                    jobs.append(job)
                    parts.append({"file": rel, "text": chunk})
                item["audio"][lang] = {
                    "sourceText": source,
                    "speechText": speech,
                    "parts": parts,
                }
            entry["units"].append(item)

        for vi, word in enumerate(term["vocabulary"]):
            word_item = {"zh": word["zh"], "en": word["en"], "audio": {}}
            for lang in ("zh", "en"):
                source = word[lang]
                speech = normalize_speech(source, lang)
                rel = "audio/%s/vocab%02d_%s.mp3" % (tid, vi, lang)
                jobs.append({
                    "abs": HERE / rel, "rel": rel, "text": speech,
                    "lang": lang, "force": force,
                })
                word_item["audio"][lang] = {
                    "sourceText": source,
                    "speechText": speech,
                    "parts": [{"file": rel, "text": speech}],
                }
            entry["vocabulary"].append(word_item)

        for lang in ("zh", "en"):
            rel = "audio/%s/full_%s.mp3" % (tid, lang)
            files = []
            for unit in entry["units"]:
                for part in unit["audio"][lang]["parts"]:
                    files.append(HERE / part["file"])
            plan["full"][rel] = files
            entry["full"][lang] = {"file": rel, "parts": [p["file"] for p in unit_parts(entry, lang)]}
        plan["terms"][tid] = entry
    return jobs, plan


def unit_parts(entry, lang):
    parts = []
    for unit in entry["units"]:
        parts.extend(unit["audio"][lang]["parts"])
    return parts


def finalize(plan):
    for entry in plan["terms"].values():
        for unit in entry["units"]:
            for lang in ("zh", "en"):
                block = unit["audio"][lang]
                total = 0.0
                for part in block["parts"]:
                    part["duration"] = duration_of(HERE / part["file"])
                    total += part["duration"]
                block["duration"] = round(total, 3)
        for word in entry["vocabulary"]:
            for lang in ("zh", "en"):
                block = word["audio"][lang]
                part = block["parts"][0]
                part["duration"] = duration_of(HERE / part["file"])
                block["duration"] = part["duration"]
        for lang in ("zh", "en"):
            block = entry["full"][lang]
            block["duration"] = duration_of(HERE / block["file"])

    return {
        "version": 1,
        "source": "zh/chinese-culture/solar-terms/ui-data.js",
        "voices": VOICES,
        "speed": SPEED,
        "baseRate": BASE_RATE,
        "sampleRate": SAMPLE_RATE,
        "dashToPeriod": True,
        "note": "Dash separators are replaced by periods for speech only; page text is unchanged.",
        "terms": plan["terms"],
    }


def render_preview(manifest):
    rows = [
        "<!doctype html><html lang='zh-CN'><head><meta charset='utf-8'>",
        "<meta name='viewport' content='width=device-width,initial-scale=1'>",
        "<title>二十四节气 · 语音包试听</title><style>",
        "body{margin:0;background:#faf8f5;color:#2e2a26;font-family:system-ui,-apple-system,'Microsoft YaHei',sans-serif;line-height:1.6}",
        ".wrap{max-width:860px;margin:0 auto;padding:24px 18px 60px}",
        "h1{font-size:22px;margin:0 0 4px}p.sub{color:#7b7168;font-size:13px;margin:0 0 20px}",
        ".controls{display:flex;flex-wrap:wrap;gap:12px;align-items:center;margin-bottom:18px}",
        "select{font:inherit;padding:7px 10px;border:1px solid #e0d6ca;border-radius:10px;background:#fff}",
        ".seg{display:inline-flex;background:#efe8de;border-radius:10px;padding:3px}",
        ".seg button{border:0;background:none;font:inherit;font-size:14px;padding:5px 14px;border-radius:8px;cursor:pointer;color:#6b6055}",
        ".seg button.active{background:#fff;color:#2e2a26;box-shadow:0 1px 4px rgba(0,0,0,.08)}",
        ".card{background:#fff;border:1px solid #e6ded3;border-radius:14px;padding:12px 14px;margin:10px 0}",
        ".card h3{margin:0 0 4px;font-size:15px}",
        ".card p{margin:0 0 8px;font-size:14px;color:#5b534b}",
        ".card audio{display:block;width:100%;height:36px;margin-top:4px}",
        "h2{font-size:16px;margin:24px 0 8px;padding-bottom:6px;border-bottom:1px solid #e6ded3}",
        ".note{font-size:12px;color:#8a8076;margin-top:24px}",
        "</style></head><body><div class='wrap'>",
        "<h1>二十四节气 · 语音包试听</h1>",
        "<p class='sub'>中文 智宇 501003 · 英文 WeJames 501008 · 语速 0.8× · 24kHz MP3</p>",
        "<div class='controls'><label>节气 <select id='termSel'></select></label>",
        "<div class='seg' id='langSeg'><button type='button' data-lang='zh' class='active'>中文</button>",
        "<button type='button' data-lang='en'>English</button></div></div>",
        "<h2>整篇朗读</h2><div id='full'></div>",
        "<h2>正文单元</h2><div id='units'></div>",
        "<h2>词汇表</h2><div id='vocab'></div>",
        "<p class='note'>朗读时把破折号分隔符替换为句号，页面文字不变；单词内部的连字符不受影响。</p>",
        "</div><script src='../audio-manifest.js'></script><script>",
        "var M=window.SOLAR_TERM_AUDIO, sel=document.getElementById('termSel'), lang='zh';",
        "Object.keys(M.terms).sort(function(a,b){return M.terms[a].order-M.terms[b].order}).forEach(function(id){",
        "var t=M.terms[id],o=document.createElement('option');o.value=id;",
        "o.textContent=t.order+'. '+t.nameZh+' / '+t.nameEn;sel.appendChild(o);});",
        "function src(f){return '../'+f;}",
        "function audioEl(f){return \"<audio controls preload='none' src='\"+src(f)+\"'\";}",
        "function render(){",
        "var t=M.terms[sel.value],out=[];",
        "out.push(\"<div class='card'><h3>整篇 · \"+(lang==='zh'?'中文':'English')+\"</h3>\"+audioEl(t.full[lang].file)+\"></audio></div>\");",
        "t.units.forEach(function(u){",
        "var b=u.audio[lang],p=b.parts.map(function(x){return audioEl(x.file)+'></audio>';}).join('');",
        "out.push(\"<div class='card'><h3>\"+u.label[lang]+\"</h3><p>\"+(u.sourceText[lang]||'')+\"</p>\"+p+\"</div>\");});",
        "document.getElementById('units').innerHTML=out.slice(1).join('');",
        "document.getElementById('full').innerHTML=out[0];",
        "var vout=[];t.vocabulary.forEach(function(w){",
        "vout.push(\"<div class='card'><h3>\"+w.zh+\" / \"+w.en+\"</h3>\"+audioEl(w.audio[lang].parts[0].file)+\"></audio></div>\");});",
        "document.getElementById('vocab').innerHTML=vout.join('');}",
        "sel.addEventListener('change',render);",
        "document.querySelectorAll('#langSeg button').forEach(function(b){",
        "b.addEventListener('click',function(){lang=b.dataset.lang;",
        "document.querySelectorAll('#langSeg button').forEach(function(x){x.classList.toggle('active',x===b);});render();});});",
        "render();</script></body></html>",
    ]
    (OUT / "index.html").write_text("".join(rows), encoding="utf-8")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ids", help="comma separated term ids to (re)generate")
    ap.add_argument("--force", action="store_true", help="overwrite existing MP3s")
    args = ap.parse_args()
    wanted = set(x.strip() for x in args.ids.split(",") if x.strip()) if args.ids else None

    terms = load_terms()
    if wanted:
        unknown = wanted - set(t["id"] for t in terms)
        if unknown:
            raise SystemExit("Unknown ids: " + ", ".join(sorted(unknown)))
    OUT.mkdir(exist_ok=True)
    jobs, plan = build_jobs(terms, wanted, args.force)
    print("jobs", len(jobs), "terms", len(plan["terms"]), flush=True)

    done = 0
    errors = []
    with ThreadPoolExecutor(max_workers=WORKERS) as pool:
        futures = [pool.submit(synthesize, job) for job in jobs]
        for future in as_completed(futures):
            job, created = future.result()
            done += 1
            if created and done % 25 == 0:
                print("synthesized", done, "/", len(jobs), flush=True)

    # In a partial run reuse the manifest entries for untouched terms.
    manifest = {}
    if MANIFEST_JSON.exists() and wanted:
        try:
            manifest = json.loads(MANIFEST_JSON.read_text(encoding="utf-8"))
        except (ValueError, OSError):
            manifest = {}
    for rel, files in plan["full"].items():
        if not args.force and (HERE / rel).exists() and wanted:
            continue
        concat_mp3(files, HERE / rel)

    merged = finalize(plan)
    if wanted and manifest.get("terms"):
        merged["terms"] = dict(manifest["terms"], **merged["terms"])
        merged["terms"] = dict(sorted(
            merged["terms"].items(), key=lambda kv: kv[1]["order"]
        ))
    MANIFEST_JSON.write_text(
        json.dumps(merged, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    MANIFEST_JS.write_text(
        "window.SOLAR_TERM_AUDIO = " +
        json.dumps(merged, ensure_ascii=False, separators=(",", ":")) + ";\n",
        encoding="utf-8",
    )
    render_preview(merged)
    print("manifest", MANIFEST_JSON.name, "terms", len(merged["terms"]), flush=True)
    print("preview", OUT / "index.html", flush=True)
    if errors:
        print("errors", len(errors), flush=True)


if __name__ == "__main__":
    main()
