# -*- coding: utf-8 -*-
"""Regenerate one piece's TTS with a phoneme tag on every Hanzi.

The normal generator only annotates a few polyphones via polyphones.json.
This variant forces the curated per-character pinyin from poems.json (and
pypinyin for the vernacular prose) so the reviewer can hear every reading.

Usage:
    python data/regenerate_audio_full_pinyin.py \
        --out "C:/Users/kelly/WorkBuddy/2026-12-01-15-15-20/audio-candidates/g4下_64-fullpinyin"

Candidate files are written to --out; the production audio/ manifest are NOT
changed until the reviewer approves the result.
"""
import argparse
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import generate_audio as G                                    # noqa: E402
from pypinyin import pinyin, Style                            # noqa: E402

CJK = re.compile(r"[\u3400-\u9fff]")
PIECE_ID = "g4下_64"


def ssml_from(text, pinyins):
    """Each Hanzi becomes a <phoneme alphabet="py" ph="..."> tag."""
    assert len(text) == len(pinyins), (text, pinyins)
    out = []
    for ch, py in zip(text, pinyins):
        if CJK.match(ch):
            if not py:
                raise SystemExit("Missing pinyin for " + ch)
            out.append('<phoneme alphabet="py" ph="%s">%s</phoneme>' %
                       (G.pinyin_to_ssml(py), G.xml_escape(ch)))
        else:
            out.append(G.xml_escape(ch))
    return "<speak>" + "".join(out) + "</speak>"


def auto_pinyin(text):
    chars = [c for c in text if CJK.match(c)]
    vals = [p[0] for p in pinyin("".join(chars), style=Style.TONE, heteronym=False)]
    it = iter(vals)
    return [next(it) if CJK.match(c) else None for c in text]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--only", help="comma separated stems to regenerate, e.g. vern")
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    poem = next(p for p in json.load(open(HERE / "poems.json", encoding="utf-8"))
                if p["id"] == PIECE_ID)
    client = G.make_client()
    patch_path = out / "manifest.json"
    patch = (json.loads(patch_path.read_text(encoding="utf-8")) if patch_path.exists()
             else {"id": PIECE_ID, "note": "full-pinyin SSML candidate", "parts": {}})
    patch.setdefault("parts", {})
    only = set(args.only.split(",")) if args.only else None

    segments = []
    intro_text = poem["title"] + "，" + poem["dynasty"] + "，" + (poem["author"] or "佚名") + "。"
    intro_py = (poem["titlePinyin"] + [None] + poem["dynastyPinyin"] + [None] +
                poem["authorPinyin"] + [None])
    segments.append(("intro", intro_text, intro_py, False))

    for i, line in enumerate(poem["lines"]):
        segments.append(("line%d" % i, line["text"], line["pinyin"], True))

    vern = poem.get("vernacular") or ""
    if vern:
        segments.append(("vern", vern, auto_pinyin(vern), False))

    for stem, text, pys, with_marks in segments:
        if only and stem not in only:
            continue
        target = out / (stem + ".mp3")
        ssml = ssml_from(text, pys)
        subs, duration = G.synthesize(client, ssml, target)
        spoken = "".join(s["Text"] for s in subs if s.get("Phoneme") != "SIL")
        normalize = lambda s: "".join(c for c in s if c not in "“”‘’")
        if normalize(spoken) != normalize(text):
            print("WARN subtitle mismatch", stem, repr(spoken[:40]), "!=", repr(text[:40]))
        patch["parts"][stem] = {
            "file": str(target).replace("\\", "/"),
            "duration": duration,
            "text": text,
            "pinyin": [p or "" for p in pys],
        }
        if with_marks:
            patch["parts"][stem]["marks"] = G.align_marks(list(text), subs)
        print("OK", stem, target.stat().st_size, "bytes", duration, "ms")

    patch_path.write_text(
        json.dumps(patch, ensure_ascii=False, indent=2), encoding="utf-8")
    print("wrote", patch_path)


if __name__ == "__main__":
    main()
