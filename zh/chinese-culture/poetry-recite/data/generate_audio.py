# -*- coding: utf-8 -*-
"""Generate TTS audio + per-character timing for the poetry-recite app.

Usage:
    python generate_audio.py            # 8-piece pilot
    python generate_audio.py --primary  # all 123 primary poems (intro + lines + vernacular)
    python generate_audio.py --all      # all primary + junior poems + primary prose
    python generate_audio.py --ids p5上_0  # one prose piece (intro + lines only)

Credentials are read from user-level environment variables (setx) or the
process environment. Secret values are never printed or written to disk.
"""

import argparse
import base64
import json
import re
import unicodedata
import uuid
from pathlib import Path

from tencentcloud.common import credential
from tencentcloud.tts.v20190823 import tts_client, models

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
AUDIO = ROOT / "audio"
VOICE_TYPE = 501003          # 智宇，用户试听选定
VOICE_NAME = "智宇"
BASE_RATE = 0.8              # TTS Speed=-1 = 0.8x；前端用 playbackRate 再调三档
SAMPLE_RATE = 24000
CHUNK_LIMIT = 140            # TextToVoice 单次上限 150 汉字，留余量

PILOT_IDS = [
    "g1上_0", "g1下_7", "g1上_2", "g2上_16", "g3上_39",
    "j7下_25", "j9上_89", "j7下_24",
]

TONE_MARKS = {
    "\u0304": 1, "\u0301": 2, "\u030c": 3, "\u0300": 4,
}


def pinyin_to_ssml(pinyin):
    """带调拼音 zhao1 / huan2 / chong2，供 SSML phoneme 的 ph 属性使用。"""
    decomposed = unicodedata.normalize("NFD", pinyin.strip())
    tone = 5
    out = []
    for ch in decomposed:
        if ch in TONE_MARKS:
            tone = TONE_MARKS[ch]
        else:
            out.append(ch)
    # NFD 会把 ü/ǜ 拆成 u + U+0308；腾讯 py 音素只接受 v。
    text = ("".join(out).replace("u\u0308", "v").replace("\u0308", "")
            .replace("ü", "v").replace("ê", "e"))
    return text + str(tone)


def load_rules():
    """Rules are scoped by poem id so duplicate titles cannot cross-apply."""
    rules = json.load(open(DATA / "polyphones.json", encoding="utf-8"))
    by_id = {}
    for r in rules:
        by_id.setdefault(r["id"], []).append(r)
    return by_id


def load_vernacular_rules():
    """Global polyphone rules for vernacular/summary audio (not id-scoped)."""
    path = DATA / "polyphones_vernacular.json"
    return json.load(open(path, encoding="utf-8")) if path.exists() else []


def xml_escape(text):
    return (text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


def apply_ssml(text, rules):
    """锚点词里定位目标字，全文所有出现都插 <phoneme>。

    先在原文上收集位置再一次性拼装，避免前一个标签把锚点打断，
    导致同一锚点的第二个字（如「单于」的「于」）或后续出现漏注。
    """
    marks = {}
    for r in rules:
        anchor, target = r.get("anchor", ""), r.get("target", "")
        off = anchor.find(target)
        if off < 0:
            continue
        pos = text.find(anchor)
        while pos >= 0:
            for k in range(len(target)):
                marks[pos + off + k] = r["pinyin"]
            pos = text.find(anchor, pos + 1)
    if not marks:
        return xml_escape(text)
    out = []
    for i, ch in enumerate(text):
        if i in marks:
            ph = pinyin_to_ssml(marks[i])
            out.append('<phoneme alphabet="py" ph="' + ph + '">' + xml_escape(ch) + "</phoneme>")
        else:
            out.append(xml_escape(ch))
    return "".join(out)


def chunk_text(text, limit=CHUNK_LIMIT):
    """按标点切成 <=limit 字的片段，标点留在前一片段末尾。"""
    chunks = []
    buf = ""
    for ch in text:
        buf += ch
        if len(buf) >= limit and ch in "，。！？；：,.!?;:":
            chunks.append(buf)
            buf = ""
        elif len(buf) >= limit:
            chunks.append(buf)
            buf = ""
    if buf:
        chunks.append(buf)
    return chunks or [""]


def align_marks(chars, subtitles):
    """把 TTS 时间戳映射到展示文本。

    腾讯云字幕会省略引号「“”“」等符号，不能按序号硬对齐；
    这里按字幕文字逐字匹配，缺失字符在前后两个时间戳之间均匀插值。
    """
    usable = [s for s in (subtitles or []) if s.get("Text") and s.get("Phoneme") != "SIL"]
    marks = []
    last_end = 0
    si = 0
    pending = []
    for ch in chars:
        if si < len(usable) and usable[si]["Text"] == ch:
            b = usable[si].get("BeginTime", 0)
            e = usable[si].get("EndTime", 0)
            if pending:
                span = max(0, b - last_end)
                step = span / (len(pending) + 1)
                for k in range(len(pending)):
                    marks.append([int(last_end + step * k), int(last_end + step * (k + 1))])
                pending = []
            marks.append([b, e])
            last_end = e
            si += 1
        else:
            pending.append(ch)
    for _ in pending:
        marks.append([last_end, last_end + 200])
        last_end += 200
    if not marks:
        last = 0
        for _ in chars:
            marks.append([last, last + 200])
            last += 200
    return marks


def make_client():
    sid = None
    skey = None
    import os
    sid = os.environ.get("TENCENTCLOUD_SECRET_ID")
    skey = os.environ.get("TENCENTCLOUD_SECRET_KEY")
    if not (sid and skey):
        try:
            import winreg
            key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment")
            def read(name):
                try:
                    return winreg.QueryValueEx(key, name)[0]
                except FileNotFoundError:
                    return ""
            sid, skey = read("TENCENTCLOUD_SECRET_ID"), read("TENCENTCLOUD_SECRET_KEY")
        except Exception:
            pass
    if not (sid and skey):
        raise SystemExit("Credentials not found. Set TENCENTCLOUD_SECRET_ID / TENCENTCLOUD_SECRET_KEY first.")
    return tts_client.TtsClient(credential.Credential(sid, skey), "ap-guangzhou")


def synthesize(client, ssml, path):
    # 腾讯云 TTS 只有包在 <speak> 里才把 <phoneme> 当 SSML 解析；
    # 裸标签会被当成文字逐字读出来（听感就是"乱码"）。
    if not ssml.lstrip().startswith("<speak>"):
        ssml = "<speak>" + ssml + "</speak>"
    req = models.TextToVoiceRequest()
    req.Text = ssml
    req.SessionId = str(uuid.uuid4())
    req.VoiceType = VOICE_TYPE
    req.Codec = "mp3"
    req.SampleRate = SAMPLE_RATE
    req.Speed = -1.0          # 腾讯云：-2=0.6x，-1=0.8x，0=1.0x
    req.Volume = 0
    req.EnableSubtitle = True
    resp = client.TextToVoice(req)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(base64.b64decode(resp.Audio))
    subs = [{
        "Text": s.Text, "BeginTime": s.BeginTime, "EndTime": s.EndTime,
        "Phoneme": s.Phoneme,
    } for s in (resp.Subtitles or [])]
    duration = max([s["EndTime"] for s in subs] or [0])
    return subs, duration


def build_segment(client, text, folder, stem, rules=None, with_marks=True):
    """一个逻辑片段（题注/正文句/解说）→ 若干 part。"""
    parts = []
    offset = 0
    total_duration = 0
    for pi, chunk in enumerate(chunk_text(text)):
        ssml = apply_ssml(chunk, rules or [])
        file_name = stem + ("_p" + str(pi) if pi else "") + ".mp3"
        subs, duration = synthesize(client, ssml, folder / file_name)
        spoken = "".join(s["Text"] for s in subs if s.get("Phoneme") != "SIL")
        # 腾讯云字幕不返回中文引号，比对时忽略，避免误报
        normalize = lambda s: "".join(c for c in s if c not in "“”‘’")
        if normalize(spoken) != normalize(chunk):
            print("WARN 字幕与文本不一致（SSML 可能被当纯文本朗读）:", folder.name, file_name,
                  repr(spoken[:60]), "!=", repr(chunk[:60]))
        part = {
            "file": "audio/" + folder.name + "/" + file_name,
            "duration": duration,
            "offset": offset,
        }
        if with_marks:
            part["marks"] = align_marks(list(chunk), subs)
        parts.append(part)
        total_duration += duration
        offset += len(chunk)
    return {"parts": parts, "duration": total_duration}


def parse_parts(spec):
    """--parts：逗号分隔 intro / line<N> / vern / all。"""
    if not spec:
        return None
    wanted = set()
    for tok in spec.split(","):
        tok = tok.strip()
        if tok in ("intro", "vern", "all"):
            wanted.add(tok)
        elif re.fullmatch(r"line\d+", tok):
            wanted.add(tok)
        else:
            raise ValueError("非法 --parts 项：%r（可用 intro / line<N> / vern / all）" % tok)
    return wanted


def part_files(piece):
    segs = [piece.get("intro")] + list(piece.get("lines") or []) + [piece.get("vern")]
    out = set()
    for seg in segs:
        for part in (seg or {}).get("parts") or []:
            out.add(part["file"])
    return out


def prune_part_files(piece, old_files):
    used = part_files(piece)
    for rel in sorted(old_files - used):
        path = ROOT / rel
        if path.exists():
            path.unlink()
            print("  prune", rel)


def all_poems():
    items = []
    for name in ["poems.json", "poems_junior.json", "poems_primary_prose.json"]:
        for p in json.load(open(DATA / name, encoding="utf-8")):
            # 只有小学古诗生成解说音频；课文不生成解说。
            items.append((p, name == "poems.json"))
    return items


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--all", action="store_true", help="generate all primary + junior poems")
    ap.add_argument("--primary", action="store_true", help="generate all 123 primary poems only")
    ap.add_argument("--ids", help="comma separated piece ids to (re)generate; merged into existing manifest")
    ap.add_argument("--parts", help="只重生成指定段：intro / line<N> / vern / all（须配合 --ids）")
    ap.add_argument("--dry-run", action="store_true", help="只预览将重做哪些段，不调用 TTS")
    args = ap.parse_args()

    out = DATA / "audio_manifest.json"
    # Always merge into the existing manifest: a primary-only or pilot run must
    # not silently drop audio entries generated for other corpora.
    if out.exists():
        manifest = json.load(open(out, encoding="utf-8"))
    else:
        manifest = {"version": 1, "pieces": {}}
    manifest.setdefault("pieces", {})

    try:
        wanted_parts = parse_parts(args.parts)
    except ValueError as exc:
        raise SystemExit(str(exc))
    if wanted_parts and not args.ids:
        raise SystemExit("--parts 须配合 --ids 指定篇目")

    rules_by_id = load_rules()
    vern_rules = load_vernacular_rules()
    items = all_poems()
    if args.ids:
        wanted = set(x.strip() for x in args.ids.split(",") if x.strip())
        known = set(p["id"] for p, _ in items)
        missing = wanted - known
        if missing:
            raise SystemExit("Unknown ids: " + ", ".join(sorted(missing)))
        items = [(p, is_primary) for p, is_primary in items if p["id"] in wanted]
    elif args.primary:
        items = [(p, is_primary) for p, is_primary in items if is_primary]
    elif not args.all:
        items = [(p, is_primary) for p, is_primary in items if p["id"] in PILOT_IDS]

    if wanted_parts:
        client = None
        old_files = {}
        for p, is_primary in items:
            pid = p["id"]
            piece = manifest["pieces"].get(pid)
            if not piece:
                print("SKIP 无 manifest 条目", pid)
                continue
            old_files[pid] = part_files(piece)
            keys = set(wanted_parts)
            if "all" in keys:
                keys = {"intro", "vern"} | {"line%d" % i for i in range(len(p["lines"]))}
            for key in sorted(keys):
                if key == "intro":
                    text = "，".join(x for x in
                                    [p["title"], p.get("dynasty"), p.get("author") or "佚名"] if x) + "。"
                    rules = rules_by_id.get(pid, [])
                    old = len((piece.get("intro") or {}).get("parts") or [])
                    marks = False
                elif key == "vern":
                    text = p.get("vernacular") or ""
                    rules = vern_rules
                    old = len((piece.get("vern") or {}).get("parts") or [])
                    marks = False
                else:
                    i = int(key[4:])
                    if i >= len(p["lines"]):
                        print("  %s %s 不存在" % (pid, key))
                        continue
                    text = p["lines"][i]["text"]
                    rules = rules_by_id.get(pid, [])
                    old = len(((piece.get("lines") or [])[i] or {}).get("parts") or [])
                    marks = True
                if args.dry_run:
                    print("DRY %s %s %s %d字 part %d→%d" % (
                        pid, p["title"], key, len(text), old, len(chunk_text(text))))
                    continue
                if client is None:
                    client = make_client()
                seg = build_segment(client, text, AUDIO / pid, key, rules, with_marks=marks)
                if key == "intro":
                    piece["intro"] = seg
                elif key == "vern":
                    piece["vern"] = seg
                else:
                    lines = list(piece.get("lines") or [])
                    while len(lines) <= i:
                        lines.append(None)
                    lines[i] = seg
                    piece["lines"] = lines
                manifest["pieces"][pid] = piece
                print("PART-OK", pid, p["title"], key, flush=True)
        if not args.dry_run:
            for p, _ in items:
                piece = manifest["pieces"].get(p["id"])
                if piece and p["id"] in old_files:
                    prune_part_files(piece, old_files[p["id"]])
            with open(out, "w", encoding="utf-8") as f:
                json.dump(manifest, f, ensure_ascii=False, separators=(",", ":"))
            print("wrote", out, "pieces", len(manifest["pieces"]))
        return

    if args.dry_run:
        for p, _ in items:
            print("DRY %s %s 全文重生成" % (p["id"], p["title"]))
        return

    client = make_client()
    manifest["voice"] = VOICE_TYPE
    manifest["voiceName"] = VOICE_NAME
    manifest["baseRate"] = BASE_RATE
    for p, is_primary in items:
        folder = AUDIO / p["id"]
        piece = {}
        intro = "，".join(x for x in [p["title"], p.get("dynasty"), p.get("author") or "佚名"] if x) + "。"
        rules = rules_by_id.get(p["id"], [])
        piece["intro"] = build_segment(client, intro, folder, "intro", rules, with_marks=False)
        lines = []
        for li, line in enumerate(p["lines"]):
            lines.append(build_segment(client, line["text"], folder, "line" + str(li), rules))
        piece["lines"] = lines
        vern = p.get("vernacular") or ""
        if is_primary and vern:
            piece["vern"] = build_segment(client, vern, folder, "vern",
                                          vern_rules, with_marks=False)
        manifest["pieces"][p["id"]] = piece
        print("OK", p["id"], p["title"], "lines", len(lines), "vern", bool(vern))

    with open(out, "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, separators=(",", ":"))
    print("wrote", out, "pieces", len(manifest["pieces"]))


if __name__ == "__main__":
    main()
