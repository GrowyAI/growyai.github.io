# -*- coding: utf-8 -*-
"""Generate 小学经典课文 11 篇 audio with 亲和女声(0) / 1.0x / 16kHz.

正文：语料逐字/重点拼音 + 多音字规则；总结：纯文本 + vernacular 规则。
落花生 p5上_0 已有智宇正文音频（用户指定不改动），本脚本只补总结音频，
并给该段写 voice/baseRate 供前端按段归一化语速。

逐段字幕核对：spoken == chunk（忽略标点/引号）。

用法：
    python data/generate_audio_primary_prose.py --limit 1
    python data/generate_audio_primary_prose.py
"""
import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import generate_audio as G                                    # noqa: E402
import generate_audio_junior as J                             # noqa: E402

ROOT = HERE.parent
DATA, AUDIO = HERE, ROOT / "audio"
MANIFEST = DATA / "audio_manifest.json"
VOICE_TYPE = J.VOICE_TYPE
VOICE_NAME = J.VOICE_NAME
BASE_RATE = J.BASE_RATE
SAMPLE_RATE = J.SAMPLE_RATE


def load(name):
    return json.load(open(DATA / name, encoding="utf-8"))


def intro_text(p):
    """小学经典没有朝代；题注 = 标题，作者。"""
    title, author = p.get("title") or "", p.get("author") or ""
    return title + "，" + author + "。" if author else title + "。"


def build_intro(client, p, folder, rules):
    text = intro_text(p)
    # 题注拼音语料不全（部分篇目 authorPinyin 带空位/长度不符），自动注音 + 规则覆盖
    src = J.apply_rules_to_pinyins(text, J.auto_pinyin(text), rules)
    return J.build_segment(client, text, folder, "intro", src, False, rules, False)


def piece_files_ok(piece, need_lines=True):
    if not piece:
        return False
    if need_lines and (piece.get("voice") != VOICE_TYPE or not piece.get("lines")):
        return False
    for seg in ([piece.get("intro")] + list(piece.get("lines") or [])
                + ([piece["vern"]] if piece.get("vern") else [])):
        if not seg or not seg.get("parts"):
            continue
        for part in seg["parts"]:
            if not (ROOT / part["file"]).exists():
                return False
    return True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int)
    ap.add_argument("--ids")
    ap.add_argument("--parts", help="只重生成指定段：intro / line<N> / vern / all（须配合 --ids）")
    ap.add_argument("--dry-run", action="store_true", help="只预览切分，不调用 TTS")
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()

    manifest = json.load(open(MANIFEST, encoding="utf-8"))
    manifest.setdefault("pieces", {})
    poems = load("poems_primary_prose.json")
    if args.ids:
        wanted = set(args.ids.split(","))
        poems = [p for p in poems if p["id"] in wanted]
    if args.limit:
        poems = poems[:args.limit]

    by_id = {}
    for r in load("polyphones.json"):
        by_id.setdefault(r["id"], []).append(r)
    vern_rules = load("polyphones_vernacular.json")

    wanted = J.parse_parts(args.parts)
    if wanted and "all" in wanted:
        all_lines = {"line%d" % i for i in range(len(poems[0]["lines"]))} if poems else set()
        if args.dry_run:
            for p in poems:
                J.dry_run_parts(p, manifest["pieces"].get(p["id"]),
                                all_lines | {"intro", "vern"})
            return
        args.force = True
        wanted = None
    if wanted:
        if not args.ids:
            raise SystemExit("--parts 须配合 --ids 指定篇目")
        for p in poems:
            J.dry_run_parts(p, manifest["pieces"].get(p["id"]), wanted)
        if args.dry_run:
            return
        client = G.make_client()
        failed = []
        for p in poems:
            pid = p["id"]
            piece = manifest["pieces"].get(pid)
            if not piece:
                print("SKIP 无 manifest 条目", pid, flush=True)
                continue
            old_files = J.part_files(piece)
            rules = by_id.get(pid, [])
            legacy = pid == "p5上_0"
            try:
                new_piece = dict(piece)
                for key in sorted(wanted):
                    if key == "intro":
                        if legacy:
                            continue
                        new_piece["intro"] = build_intro(client, p, AUDIO / pid, rules)
                    elif key == "vern":
                        vern = p.get("vernacular") or ""
                        if not vern:
                            continue
                        new_piece["vern"] = J.build_segment(
                            client, vern, AUDIO / pid, "vern", None, False,
                            rules=vern_rules, with_marks=False)
                        if legacy:
                            new_piece["vern"]["voice"] = VOICE_TYPE
                            new_piece["vern"]["voiceName"] = VOICE_NAME
                            new_piece["vern"]["baseRate"] = BASE_RATE
                    else:
                        i = int(key[4:])
                        if legacy or i >= len(p["lines"]):
                            raise ValueError("line%d 不在可重生成范围" % i)
                        line = p["lines"][i]
                        src = J.apply_rules_to_pinyins(line["text"], line["pinyin"], rules)
                        lines = list(new_piece.get("lines") or [])
                        while len(lines) <= i:
                            lines.append(None)
                        lines[i] = J.build_segment(
                            client, line["text"], AUDIO / pid, "line%d" % i,
                            src, p.get("pinyinMode") != "key", rules)
                        new_piece["lines"] = lines
                manifest["pieces"][pid] = new_piece
                json.dump(manifest, open(MANIFEST, "w", encoding="utf-8"),
                          ensure_ascii=False, separators=(",", ":"))
                J.prune_part_files(new_piece, old_files)
                print("PART-OK", pid, p["title"], sorted(wanted), flush=True)
            except Exception as exc:
                failed.append((pid, str(exc)))
                print("PART-FAIL", pid, type(exc).__name__, str(exc)[:160], flush=True)
        print("段级完成，失败 %d 篇" % len(failed), flush=True)
        for pid, err in failed:
            print("  ", pid, err, flush=True)
        return

    client = G.make_client()
    todo = [p for p in poems if args.force or not piece_files_ok(
        manifest["pieces"].get(p["id"]), need_lines=(p["id"] != "p5上_0"))]
    print("待生成 %d 篇 / 选定 %d 篇" % (len(todo), len(poems)), flush=True)
    failed = []
    for n, p in enumerate(todo, 1):
        pid = p["id"]
        folder = AUDIO / pid
        rules = by_id.get(pid, [])
        legacy = pid == "p5上_0"
        try:
            piece = dict(manifest["pieces"].get(pid) or {}) if legacy else {
                "voice": VOICE_TYPE, "voiceName": VOICE_NAME, "baseRate": BASE_RATE,
                "sampleRate": SAMPLE_RATE,
            }
            if not legacy:
                # 整段先算拼音再切片，避免规则锚点跨段漏注
                line_srcs = [J.apply_rules_to_pinyins(l["text"], l["pinyin"], rules)
                             for l in p["lines"]]
                piece["intro"] = build_intro(client, p, folder, rules)
                piece["lines"] = [
                    J.build_segment(client, l["text"], folder, "line%d" % i,
                                    src, p.get("pinyinMode") != "key", rules)
                    for i, (l, src) in enumerate(zip(p["lines"], line_srcs))
                ]
            vern = p.get("vernacular") or ""
            if vern:
                piece["vern"] = J.build_segment(
                    client, vern, folder, "vern", None, False,
                    rules=vern_rules, with_marks=False)
                if legacy:
                    # 旧智宇正文 0.8x + 新亲和女声总结 1.0x：段级归一化
                    piece["vern"]["voice"] = VOICE_TYPE
                    piece["vern"]["voiceName"] = VOICE_NAME
                    piece["vern"]["baseRate"] = BASE_RATE
            manifest["pieces"][pid] = piece
            json.dump(manifest, open(MANIFEST, "w", encoding="utf-8"),
                      ensure_ascii=False, separators=(",", ":"))
            print("OK %3d/%d %s %s lines=%d vern=%s legacy=%s" %
                  (n, len(todo), pid, p["title"], len(piece.get("lines") or []),
                   bool(vern), legacy), flush=True)
        except Exception as exc:
            failed.append((pid, str(exc)))
            print("FAIL", pid, p["title"], type(exc).__name__, str(exc)[:160], flush=True)
    print("完成，失败 %d 篇" % len(failed), flush=True)
    for pid, err in failed:
        print("  ", pid, err, flush=True)


if __name__ == "__main__":
    main()
