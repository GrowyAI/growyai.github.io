# -*- coding: utf-8 -*-
"""Generate 初中必背 126 篇 audio with 亲和女声(0) / 1.0x / 16kHz.

正文：full 模式篇目逐字 <phoneme>；key 模式篇目只标重点拼音；多音字规则覆盖。
讲解：纯文本 + polyphones_vernacular.json 强制注音（全拼音讲解不自然）。

逐段字幕核对：spoken == chunk（忽略引号）；规则目标字读音必须匹配。
按篇写回 manifest（可中断续跑）。全局旧条目保持 501003 / 0.8 不变。

用法：
    python data/generate_audio_junior.py --limit 3
    python data/generate_audio_junior.py
"""
import argparse
import json
import re
import sys
import time
import uuid
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import generate_audio as G                                    # noqa: E402
import chunk_rule                                             # noqa: E402
from tencentcloud.tts.v20190823 import models                 # noqa: E402
from pypinyin import pinyin as pypinyin, Style                # noqa: E402

ROOT = HERE.parent
DATA, AUDIO = HERE, ROOT / "audio"
MANIFEST = DATA / "audio_manifest.json"
VOICE_TYPE = 0
VOICE_NAME = "亲和女声"
BASE_RATE = 1.0
SAMPLE_RATE = 16000
CHUNK_LIMIT = 140                # 新规则：<=140 整段，>140 在第100-140字窗口标点后切
CJK = re.compile(r"[\u3400-\u9fff\U00020000-\U0002ffff]")
PUNCT = "，。！？；：、,.!?;:"
QUOTES = "“”‘’"
# 腾讯云字幕/合成会丢弃扩展区生僻字；用同义常见字形占位（1:1，时长对齐不变）
DISPLAY_CHAR = {"𪩘": "巘", "𫐓": "揉", "郤": "郄"}


def load(name):
    return json.load(open(DATA / name, encoding="utf-8"))


def norm(text):
    """字幕比对只看汉字：TTS 会吞句首/句末标点与引号。"""
    return "".join(c for c in text if CJK.match(c))


def base_py(p):
    """规则拼音（zǐ）与字幕拼音（zi3）归一到同一无声调形式。"""
    key = re.sub(r"\d", "", G.pinyin_to_ssml(p or "")).lower()
    # TTS 字幕把 ü 写作 v：üe→ve、üan→van（juan→jvan 等）
    return key.replace("yue", "yve").replace("juan", "jvan") \
               .replace("quan", "qvan").replace("xuan", "xvan")


def apply_rules_to_pinyins(text, pinyins, rules):
    """规则优先覆盖语料拼音（含原本为空的重点字）。"""
    out = list(pinyins or [])
    for r in rules:
        anchor, target = r["anchor"], r["target"]
        off = anchor.find(target)
        if off < 0:
            continue
        pos = text.find(anchor)
        while pos >= 0:
            idx = pos + off
            for k in range(len(target)):
                if idx + k < len(out):
                    out[idx + k] = r["pinyin"]
            pos = text.find(anchor, pos + 1)
    return out


def auto_pinyin(text):
    chars = [c for c in text if CJK.match(c)]
    vals = [x[0] for x in pypinyin("".join(chars), style=Style.TONE, heteronym=False)]
    it = iter(vals)
    return [next(it) if CJK.match(c) else None for c in text]


def vern_pinyins(text, rules):
    """讲解：自动注音 + 规则覆盖，但只保留规则命中的少数字强制注音。"""
    pys = apply_rules_to_pinyins(text, auto_pinyin(text), rules)
    marked = set()
    for r in rules:
        off = r["anchor"].find(r["target"])
        if off < 0:
            continue
        pos = text.find(r["anchor"])
        while pos >= 0:
            marked.update(range(pos + off, pos + off + len(r["target"])))
            pos = text.find(r["anchor"], pos + 1)
    return [p if i in marked else None for i, p in enumerate(pys)]


def ssml_from_pinyins(text, pinyins, all_hanzi):
    """逐字 phoneme；all_hanzi=False 时只标有拼音的字。"""
    assert len(text) == len(pinyins), (text, pinyins)
    out = []
    for ch, py in zip(text, pinyins):
        display = DISPLAY_CHAR.get(ch, ch)
        if CJK.match(ch) and (all_hanzi or py):
            # 展示字替代生僻字时语料可能没拼音；用展示字自动补，避免 ph="5" 非法
            if not py and display != ch:
                py = auto_pinyin(display)[0]
            out.append('<phoneme alphabet="py" ph="%s">%s</phoneme>'
                       % (G.pinyin_to_ssml(py or ""), G.xml_escape(display)))
        else:
            out.append(G.xml_escape(display))
    return "<speak>" + "".join(out) + "</speak>"


def chunk_spans(text, limit=CHUNK_LIMIT):
    """新规则统一入口（data/chunk_rule.py）。limit 保留兼容参数。"""
    return chunk_rule.spans(text, hi=limit)


def synthesize(client, ssml, path):
    req = models.TextToVoiceRequest()
    req.Text = ssml
    req.SessionId = str(uuid.uuid4())
    req.VoiceType = VOICE_TYPE
    req.Codec = "mp3"
    req.SampleRate = SAMPLE_RATE
    req.Speed = 0                       # 1.0x，免费档默认
    req.Volume = 0
    req.EnableSubtitle = True
    for attempt in range(3):
        try:
            resp = client.TextToVoice(req)
            break
        except Exception as exc:
            if attempt == 2:
                raise
            print("  retry", attempt + 1, type(exc).__name__, str(exc)[:80], flush=True)
            time.sleep(2 * (attempt + 1))
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(__import__("base64").b64decode(resp.Audio))
    subs = [{"Text": s.Text, "BeginTime": s.BeginTime,
             "EndTime": s.EndTime, "Phoneme": s.Phoneme}
            for s in (resp.Subtitles or [])]
    duration = max([s["EndTime"] for s in subs] or [0])
    return subs, duration


def verify(chunk, subs, rules):
    expected = "".join(DISPLAY_CHAR.get(c, c) for c in chunk)
    spoken = "".join(s["Text"] for s in subs if s.get("Phoneme") != "SIL")
    if norm(spoken) != norm(expected):
        raise RuntimeError("字幕不符 %r != %r" % (spoken[:50], expected[:50]))
    # 规则目标字读音：按汉字位置对齐（字幕已去掉标点）
    pairs = [(s["Text"], s["Phoneme"]) for s in subs
             if s.get("Phoneme") != "SIL" and CJK.match(s["Text"])]
    chars = norm(expected)
    if len(pairs) != len(chars):
        return
    joined = "".join(chars)
    for r in rules:
        anchor, target = r["anchor"], r["target"]
        off = anchor.find(target)
        if off < 0:
            continue
        want = base_py(r["pinyin"])
        pos = joined.find(anchor)
        while pos >= 0:
            idx = pos + off
            if idx < len(pairs) and pairs[idx][0] == target and base_py(pairs[idx][1]) != want:
                raise RuntimeError("读音不符 %s 应 %s 实 %s" % (target, want, pairs[idx][1]))
            pos = joined.find(anchor, pos + 1)


def build_segment(client, text, folder, stem, pinyins=None, all_hanzi=False,
                  rules=None, with_marks=True):
    rules = rules or []
    parts, offset, total = [], 0, 0
    for pi, (a, b) in enumerate(chunk_spans(text)):
        chunk = text[a:b]
        # 纯标点/省略号分段没有可读内容，TTS 会报 InvalidText；直接跳过
        if not CJK.search(chunk):
            continue
        if pinyins is not None:
            source = apply_rules_to_pinyins(chunk, pinyins[a:b], rules)
            ssml = ssml_from_pinyins(chunk, source, all_hanzi)
        else:
            # 讲解：只标规则命中的字（避免全拼音讲解不自然 + 规则标签被吞）
            ssml = ssml_from_pinyins(chunk, vern_pinyins(chunk, rules), False)
        subs, duration = synthesize(client, ssml, folder / (stem + ("_p%d" % pi if pi else "") + ".mp3"))
        verify(chunk, subs, rules)
        expected = "".join(DISPLAY_CHAR.get(c, c) for c in chunk)
        part = {"file": "audio/%s/%s.mp3" % (folder.name, stem + ("_p%d" % pi if pi else "")),
                "duration": duration, "offset": offset}
        if with_marks:
            # 1:1 字形替换：标记按展示字对齐，位置与原文字一一对应
            part["marks"] = G.align_marks(list(expected), subs)
        parts.append(part)
        total += duration
        offset += len(chunk)
    return {"parts": parts, "duration": total}


def parse_parts(spec):
    """--parts 规格：逗号分隔 intro / line<N> / vern / all。"""
    if not spec:
        return None
    wanted = set()
    for tok in spec.split(","):
        tok = tok.strip()
        if tok in ("intro", "vern"):
            wanted.add(tok)
        elif re.fullmatch(r"line\d+", tok):
            wanted.add(tok)
        elif tok == "all":
            wanted.add("all")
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


def prune_part_files(piece, old_files, root=ROOT):
    """删除被新切分替换掉的旧 part mp3（只删本段不再引用的）。"""
    used = part_files(piece)
    for rel in sorted(old_files - used):
        path = root / rel
        if path.exists():
            path.unlink()
            print("  prune", rel)


def dry_run_parts(p, piece, wanted):
    """只打印将重做哪些段、切点如何变，不发 TTS、不写文件。"""
    pid = p["id"]
    print("DRY %s %s" % (pid, p.get("title") or ""))
    for key in sorted(wanted):
        if key in ("all", "intro"):
            continue
        if key == "vern":
            text = p.get("vernacular") or ""
            seg = (piece or {}).get("vern")
        else:
            i = int(key[4:])
            if i >= len(p["lines"]):
                print("  %s 不存在" % key)
                continue
            text = p["lines"][i]["text"]
            seg = ((piece or {}).get("lines") or [])[i] if piece and i < len(piece["lines"]) else None
        old = len(seg.get("parts") or []) if seg else 0
        spans = chunk_rule.spans(text)
        print("  %-8s %4d字  part %d→%d  切点=%s" %
              (key, len(text), old, len(spans),
               ",".join("%d(%s)" % (e, text[e - 1]) for a, e in spans[:-1]) or "无"))


def piece_files_ok(piece):
    if not piece or piece.get("voice") != VOICE_TYPE:
        return False
    segs = [piece.get("intro")] + list(piece.get("lines") or [])
    if piece.get("vern"):
        segs.append(piece["vern"])
    for seg in segs:
        if not seg or not seg.get("parts"):
            return False
        for part in seg["parts"]:
            if not (ROOT / part["file"]).exists():
                return False
    return True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, help="只处理前 N 篇（试点）")
    ap.add_argument("--ids", help="逗号分隔 id")
    ap.add_argument("--parts", help="只重生成指定段：intro / line<N> / vern / all（须配合 --ids）")
    ap.add_argument("--dry-run", action="store_true", help="只预览切分，不调用 TTS")
    ap.add_argument("--force", action="store_true", help="忽略已完成条目重新生成")
    args = ap.parse_args()

    manifest = json.load(open(MANIFEST, encoding="utf-8"))
    manifest.setdefault("pieces", {})
    by_id = {}
    for r in load("polyphones.json"):
        by_id.setdefault(r["id"], []).append(r)
    vern_rules = load("polyphones_vernacular.json")
    poems = load("poems_junior.json")
    if args.ids:
        wanted = set(args.ids.split(","))
        poems = [p for p in poems if p["id"] in wanted]
    if args.limit:
        poems = poems[:args.limit]

    wanted = parse_parts(args.parts)
    if wanted and "all" in wanted:
        all_lines = {"line%d" % i for i in range(len(poems[0]["lines"]))} if poems else set()
        if args.dry_run:
            for p in poems:
                dry_run_parts(p, manifest["pieces"].get(p["id"]),
                              all_lines | {"intro", "vern"})
            return
        args.force = True
        wanted = None
    if wanted:
        if not args.ids:
            raise SystemExit("--parts 须配合 --ids 指定篇目")
        for p in poems:
            dry_run_parts(p, manifest["pieces"].get(p["id"]), wanted)
        if args.dry_run:
            return
        client = G.make_client()
        if wanted:
            failed = []
            for p in poems:
                pid = p["id"]
                piece = manifest["pieces"].get(pid)
                if not piece:
                    print("SKIP 无 manifest 条目", pid, flush=True)
                    continue
                old_files = part_files(piece)
                rules = by_id.get(pid, [])
                try:
                    new_piece = dict(piece)
                    intro = p["title"] + "，" + p["dynasty"] + "，" + (p["author"] or "佚名") + "。"
                    intro_py = (p["titlePinyin"] + [None] + p["dynastyPinyin"] + [None] +
                                p["authorPinyin"] + [None])
                    for key in wanted:
                        if key == "intro":
                            src = apply_rules_to_pinyins(intro, intro_py, rules)
                            new_piece["intro"] = build_segment(
                                client, intro, AUDIO / pid, "intro", src, False, rules, False)
                        elif key == "vern":
                            vern = p.get("vernacular") or ""
                            if not vern:
                                continue
                            new_piece["vern"] = build_segment(
                                client, vern, AUDIO / pid, "vern",
                                vern_pinyins(vern, vern_rules), False,
                                rules=vern_rules, with_marks=False)
                        else:
                            i = int(key[4:])
                            if i >= len(p["lines"]):
                                raise ValueError("line%d 不存在（共 %d 段）" % (i, len(p["lines"])))
                            line = p["lines"][i]
                            src = apply_rules_to_pinyins(line["text"], line["pinyin"], rules)
                            lines = list(new_piece.get("lines") or [])
                            while len(lines) <= i:
                                lines.append(None)
                            lines[i] = build_segment(
                                client, line["text"], AUDIO / pid, "line%d" % i,
                                src, p.get("pinyinMode") != "key", rules)
                            new_piece["lines"] = lines
                    manifest["pieces"][pid] = new_piece
                    json.dump(manifest, open(MANIFEST, "w", encoding="utf-8"),
                              ensure_ascii=False, separators=(",", ":"))
                    prune_part_files(new_piece, old_files)
                    print("PART-OK", pid, p["title"], sorted(wanted), flush=True)
                except Exception as exc:
                    failed.append((pid, str(exc)))
                    print("PART-FAIL", pid, type(exc).__name__, str(exc)[:160], flush=True)
            print("段级完成，失败 %d 篇" % len(failed), flush=True)
            for pid, err in failed:
                print("  ", pid, err, flush=True)
            return

    client = G.make_client()
    todo = [p for p in poems if args.force or not piece_files_ok(manifest["pieces"].get(p["id"]))]
    print("待生成 %d 篇 / 选定 %d 篇；已完成 %d 篇" %
          (len(todo), len(poems), len(poems) - len(todo)), flush=True)
    failed = []
    for n, p in enumerate(todo, 1):
        pid = p["id"]
        folder = AUDIO / pid
        rules = by_id.get(pid, [])
        try:
            intro = p["title"] + "，" + p["dynasty"] + "，" + (p["author"] or "佚名") + "。"
            intro_py = (p["titlePinyin"] + [None] + p["dynastyPinyin"] + [None] +
                        p["authorPinyin"] + [None])
            assert len(intro) == len(intro_py), (pid, intro, intro_py)
            # 整段先算好拼音再切片，避免规则锚点跨越分段边界漏注
            intro_src = apply_rules_to_pinyins(intro, intro_py, rules)
            line_srcs = [apply_rules_to_pinyins(l["text"], l["pinyin"], rules)
                         for l in p["lines"]]
            piece = {
                "voice": VOICE_TYPE, "voiceName": VOICE_NAME, "baseRate": BASE_RATE,
                "sampleRate": SAMPLE_RATE,
                "intro": build_segment(client, intro, folder, "intro", intro_src, False, rules, False),
                "lines": [build_segment(client, l["text"], folder, "line%d" % i,
                                        src, p.get("pinyinMode") != "key", rules)
                          for i, l in enumerate(p["lines"]) for src in [line_srcs[i]]],
            }
            vern = p.get("vernacular") or ""
            if vern:
                piece["vern"] = build_segment(client, vern, folder, "vern",
                                              vern_pinyins(vern, vern_rules), False,
                                              rules=vern_rules, with_marks=False)
            manifest["pieces"][pid] = piece
            json.dump(manifest, open(MANIFEST, "w", encoding="utf-8"),
                      ensure_ascii=False, separators=(",", ":"))
            print("OK %3d/%d %s %s lines=%d vern=%s" %
                  (n, len(todo), pid, p["title"], len(piece["lines"]), bool(vern)), flush=True)
        except Exception as exc:
            failed.append((pid, str(exc)))
            print("FAIL", pid, p["title"], type(exc).__name__, str(exc)[:160], flush=True)
            # 不写回失败条目；下次可续跑
    print("完成，失败 %d 篇" % len(failed), flush=True)
    for pid, err in failed:
        print("  ", pid, err, flush=True)


if __name__ == "__main__":
    main()
