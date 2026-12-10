# -*- coding: utf-8 -*-
"""高中必背 70 篇：只生成正文音频（亲和女声 0 / 1.0x / 16kHz）。

口径（用户 2026-12-05 确认）：剩余音频只做必背古诗文原文；
不做题注、解说、总结；经典课文不做。
2026-12-10：讲解音频通路已接好，但默认不生成；需显式 --with-vern。
讲解走 polyphones_vernacular.json 的重点注音，不在 UI 显示。

复用 generate_audio_junior 的 SSML / 字幕核对 / 分段逻辑。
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
MANIFEST = HERE / "audio_manifest.json"


def load(name):
    return json.load(open(HERE / name, encoding="utf-8"))


def build_primary_line(client, text, pinyins, folder, stem):
    """旧智宇音色重建单行（小学《黄鹤楼送孟浩然之广陵》错音修复用）。"""
    parts, offset, total = [], 0, 0
    for pi, (a, b) in enumerate(J.chunk_spans(text)):
        chunk = text[a:b]
        ssml = J.ssml_from_pinyins(chunk, J.apply_rules_to_pinyins(chunk, pinyins[a:b], []), True)
        subs, duration = G.synthesize(client, ssml, folder / (stem + ("_p%d" % pi if pi else "") + ".mp3"))
        J.verify(chunk, subs, [])
        parts.append({
            "file": "audio/%s/%s.mp3" % (folder.name, stem + ("_p%d" % pi if pi else "")),
            "duration": duration, "offset": offset,
            "marks": G.align_marks(list(chunk), subs),
        })
        total += duration
        offset += len(chunk)
    return {"parts": parts, "duration": total}


def repair_lines():
    """只重做拼音错标涉及的正文行，不碰题注与解说。"""
    manifest = json.load(open(MANIFEST, encoding="utf-8"))
    client = G.make_client()
    by_id = {}
    for r in load("polyphones.json"):
        by_id.setdefault(r["id"], []).append(r)

    fixes = [
        ("poems_junior.json", "j7上_17", [0]),
        ("poems_junior.json", "j8上_40", [1]),
        ("poems_junior.json", "j8上_49", [0]),
        ("poems_junior.json", "j9上_90", [1]),
        ("poems_junior.json", "j9上_96", [0]),
        ("poems_junior.json", "j9上_106", [0]),
    ]
    for fname, pid, line_ids in fixes:
        poem = next(p for p in load(fname) if p["id"] == pid)
        piece = manifest["pieces"][pid]
        rules = by_id.get(pid, [])
        for li in line_ids:
            line = poem["lines"][li]
            src = J.apply_rules_to_pinyins(line["text"], line["pinyin"], rules)
            piece["lines"][li] = J.build_segment(
                client, line["text"], ROOT / "audio" / pid, "line%d" % li,
                src, poem.get("pinyinMode") != "key", rules)
            print("REPAIR", pid, "line", li, poem["title"], flush=True)

    # 小学旧音频（智宇音色）大模型包已耗尽，不动音频；页面拼音数据已修正。
    json.dump(manifest, open(MANIFEST, "w", encoding="utf-8"),
              ensure_ascii=False, separators=(",", ":"))


def senior_files_ok(piece):
    if not piece or piece.get("voice") != J.VOICE_TYPE:
        return False
    lines = piece.get("lines") or []
    if not lines:
        return False
    for seg in lines:
        for part in seg.get("parts") or []:
            if not (ROOT / part["file"]).exists():
                return False
    return True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repair", action="store_true", help="只重做错音行")
    ap.add_argument("--limit", type=int)
    ap.add_argument("--ids", help="逗号分隔 id")
    ap.add_argument("--parts", help="只重生成指定正文段：line<N> / all（须配合 --ids）")
    ap.add_argument("--dry-run", action="store_true", help="只预览切分，不调用 TTS")
    ap.add_argument("--with-vern", action="store_true", help="同时生成讲解音频（默认关闭）")
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()
    if args.repair:
        repair_lines()
        return

    manifest = json.load(open(MANIFEST, encoding="utf-8"))
    manifest.setdefault("pieces", {})
    hidden = set(load("hidden_ids.json"))
    poems = [p for p in load("poems_senior.json") if p["id"] not in hidden]
    if args.ids:
        wanted = set(args.ids.split(","))
        poems = [p for p in poems if p["id"] in wanted]
    if args.limit:
        poems = poems[:args.limit]

    wanted = J.parse_parts(args.parts)
    if wanted and "all" in wanted:
        all_lines = {"line%d" % i for i in range(len(poems[0]["lines"]))} if poems else set()
        if args.dry_run:
            for p in poems:
                J.dry_run_parts(p, manifest["pieces"].get(p["id"]), all_lines)
            return
        args.force = True
        wanted = None
    if wanted:
        if not args.ids:
            raise SystemExit("--parts 须配合 --ids 指定篇目")
        bad = sorted(k for k in wanted if k != "vern" and not k.startswith("line"))
        if bad:
            raise SystemExit("高中必背只有正文段与 vern：%s" % bad)
        for p in poems:
            J.dry_run_parts(p, manifest["pieces"].get(p["id"]),
                            {k for k in wanted if k.startswith("line")})
        if args.dry_run:
            return
        client = G.make_client()
        by_id = {}
        for r in load("polyphones.json"):
            by_id.setdefault(r["id"], []).append(r)
        vern_rules = load("polyphones_vernacular.json")
        failed = []
        for p in poems:
            pid = p["id"]
            piece = manifest["pieces"].get(pid)
            if not piece:
                print("SKIP 无 manifest 条目", pid, flush=True)
                continue
            old_files = J.part_files(piece)
            rules = by_id.get(pid, [])
            try:
                new_piece = dict(piece)
                lines = list(new_piece.get("lines") or [])
                for key in sorted(wanted):
                    if key == "vern":
                        vern = p.get("vernacular") or ""
                        if not vern:
                            raise ValueError("该篇无讲解文本")
                        new_piece["vern"] = J.build_segment(
                            client, vern, ROOT / "audio" / pid, "vern",
                            rules=vern_rules, with_marks=False)
                        continue
                    i = int(key[4:])
                    if i >= len(p["lines"]):
                        raise ValueError("line%d 不存在（共 %d 段）" % (i, len(p["lines"])))
                    line = p["lines"][i]
                    src = J.apply_rules_to_pinyins(line["text"], line["pinyin"], rules)
                    while len(lines) <= i:
                        lines.append(None)
                    lines[i] = J.build_segment(
                        client, line["text"], ROOT / "audio" / pid, "line%d" % i,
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

    todo = [p for p in poems if args.force or not senior_files_ok(manifest["pieces"].get(p["id"]))]
    print("待生成 %d / 选定 %d（已完成 %d）" %
          (len(todo), len(poems), len(poems) - len(todo)), flush=True)

    client = G.make_client()
    by_id = {}
    for r in load("polyphones.json"):
        by_id.setdefault(r["id"], []).append(r)
    vern_rules = load("polyphones_vernacular.json") if args.with_vern else []
    failed = []
    for n, p in enumerate(todo, 1):
        pid = p["id"]
        rules = by_id.get(pid, [])
        try:
            lines = []
            for li, line in enumerate(p["lines"]):
                src = J.apply_rules_to_pinyins(line["text"], line["pinyin"], rules)
                lines.append(J.build_segment(
                    client, line["text"], ROOT / "audio" / pid, "line%d" % li,
                    src, p.get("pinyinMode") != "key", rules))
            piece = {
                "voice": J.VOICE_TYPE, "voiceName": J.VOICE_NAME,
                "baseRate": J.BASE_RATE, "sampleRate": J.SAMPLE_RATE,
                "lines": lines,
            }
            vern = p.get("vernacular") or ""
            if args.with_vern and vern:
                piece["vern"] = J.build_segment(
                    client, vern, ROOT / "audio" / pid, "vern",
                    rules=vern_rules, with_marks=False)
            manifest["pieces"][pid] = piece
            json.dump(manifest, open(MANIFEST, "w", encoding="utf-8"),
                      ensure_ascii=False, separators=(",", ":"))
            print("OK %3d/%d %s %s lines=%d vern=%s" %
                  (n, len(todo), pid, p["title"], len(lines), bool(vern)), flush=True)
        except Exception as exc:
            failed.append((pid, str(exc)))
            print("FAIL", pid, p["title"], type(exc).__name__, str(exc)[:160], flush=True)
    print("完成，失败 %d 篇" % len(failed), flush=True)
    for pid, err in failed:
        print("  ", pid, err, flush=True)


if __name__ == "__main__":
    main()
