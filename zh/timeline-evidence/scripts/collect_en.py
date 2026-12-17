#!/usr/bin/env python3
"""Stage 1 collection: record ENGLISH ONLY, no translation.

Compact annotation file (one item per line):
    n|age|domain|kind|value||startPhrase~endPhrase
  n     : sentence number (anchor for locating the slice, from scripts/sentences.py)
  age   : "min-max" months
  domain: domain code (see below)
  kind  : kind code
  value : core | useful
  startPhrase~endPhrase : REQUIRED. The English evidence block is sliced from
          body_en between these two phrases (inclusive). The block MUST be a
          self-contained conclusion/advice readable on its own — this is the
          whole point of stage 1: decide the exact English at collection time.

No Chinese field. Output items carry en + metadata, with zh="".

Usage:
    python scripts/collect_en.py <slug> <compact.txt>

Domain codes:
  MOVE=运动 HEALTH=健康 SES=社交情绪 VA=视觉与听觉 MEDIA=屏幕与媒体
  LANG=语言 SAFE=安全 COG=认知 ST=嗅觉与触觉 TOY=玩具与活动
  SLEEP=睡眠 NUTR=进食与营养 MED=就医 MISC=综合 CLOTH=服饰
Kind codes:
  DESC=发展描述 ADVICE=行动建议 MILE=里程碑 FACT=事实澄清
  TOY=玩具建议 SAFETY=安全提示 WARN=警示信号
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

DOMAIN = {
    "MOVE": "运动", "HEALTH": "健康", "SES": "社交情绪", "VA": "视觉与听觉",
    "MEDIA": "屏幕与媒体", "LANG": "语言", "SAFE": "安全", "COG": "认知",
    "ST": "嗅觉与触觉", "TOY": "玩具与活动", "SLEEP": "睡眠",
    "NUTR": "进食与营养", "MED": "就医", "MISC": "综合", "CLOTH": "服饰",
}
KIND = {
    "DESC": "发展描述", "ADVICE": "行动建议", "MILE": "里程碑",
    "FACT": "事实澄清", "TOY": "玩具建议", "SAFETY": "安全提示", "WARN": "警示信号",
}
VALUE = {"core": "核心", "useful": "辅助"}

# Heuristics: an evidence block starting with these is often a context-dependent
# fragment (not self-contained). Warn, do not block — some are legitimately fine.
FRAGMENT_STARTS = (
    "however", "but ", "yet ", "also ", "and ", "or ", "they ", "them ", "their ",
    "he ", "she ", "it ", "its ", "this ", "that ", "these ", "those ", "which ",
    "because ", "so ", "then ", "instead ", "as a result",
)


def quotes_lq(s):
    """Length-preserving normalization so indices map back to source.
    Newlines between list items become spaces; zero-width chars become spaces.
    """
    return (s.replace("\u2019", "'").replace("\u2018", "'")
             .replace("\u201c", '"').replace("\u201d", '"')
             .replace("\xa0", " ").replace("\n", " ").replace("\r", " ")
             .replace("\u200b", " ").replace("\u200c", " ").replace("\u200d", " "))


def main():
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(2)
    slug, ann_path = sys.argv[1], sys.argv[2]

    # Stage-1 data goes to raw/en/<stage>/..., never touching the old raw/aap tree.
    matches = list((ROOT / "raw" / "aap").rglob(slug + ".raw.json"))
    if len(matches) != 1:
        print(f"ERROR: found {len(matches)} source skeletons for {slug}")
        sys.exit(1)
    src = matches[0]
    raw = json.loads(src.read_text(encoding="utf-8"))
    body = raw["body_en"]

    lines = Path(ann_path).read_text(encoding="utf-8").splitlines()
    meta, data_lines = {}, []
    for ln in lines:
        ln = ln.strip()
        if not ln:
            continue
        if ln.startswith("#"):
            if ":" in ln:
                k, v = ln[1:].split(":", 1)
                meta[k.strip()] = v.strip()
            continue
        data_lines.append(ln)

    if "skip" in meta:
        out = {
            "slug": slug, "url": raw.get("url"), "module": raw.get("module"),
            "body_en": body, "verification": "link_only",
            "verified_by": meta["skip"], "items": [],
        }
        dest = ROOT / "raw" / "en" / "preschool" / src.parent.name / (slug + ".raw.json")
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"OK(skip) {dest.relative_to(ROOT)}")
        return

    from sentences import sentences
    numbered = sentences(body)
    body_lq = quotes_lq(body)

    items = []
    warns = []
    for idx, ln in enumerate(data_lines, 1):
        # format: n|age|domain|kind|value||start~end
        if "||" not in ln:
            print(f"ERROR line {idx}: missing '||start~end' (stage-1 requires explicit en bounds): {ln[:100]}")
            sys.exit(1)
        head, spec = ln.split("||", 1)
        if "~" not in spec:
            print(f"ERROR line {idx}: bad slice spec {spec!r} (need start~end)")
            sys.exit(1)
        start, end = (x.strip() for x in spec.split("~", 1))
        parts = head.split("|", 4)
        if len(parts) != 5:
            print(f"ERROR line {idx}: expected 5 fields before '||', got {len(parts)}: {head[:100]}")
            sys.exit(1)
        ns, age, dom, kind, val = parts
        try:
            n = int(ns.strip())
        except ValueError:
            print(f"ERROR line {idx}: bad n {ns!r}")
            sys.exit(1)
        if not (1 <= n <= len(numbered)):
            print(f"ERROR line {idx}: n {n} out of range")
            sys.exit(1)
        if dom.strip() not in DOMAIN:
            print(f"ERROR line {idx}: bad domain {dom!r}")
            sys.exit(1)
        if kind.strip() not in KIND:
            print(f"ERROR line {idx}: bad kind {kind!r}")
            sys.exit(1)
        if val.strip() not in VALUE:
            print(f"ERROR line {idx}: bad value {val!r}")
            sys.exit(1)
        try:
            lo_s, hi_s = age.strip().split("-")
            lo, hi = int(lo_s), int(hi_s)
        except ValueError:
            print(f"ERROR line {idx}: bad age {age!r}")
            sys.exit(1)

        # Locate the block. Prefer anchor near sentence n; if the anchor itself
        # can't be found (layout chars differ), fall back to locating `start`
        # directly in the full body.
        sl, el = quotes_lq(start), quotes_lq(end)
        anchor_lq = quotes_lq(numbered[n - 1])
        a = body_lq.find(anchor_lq)
        if a >= 0:
            lo_w = max(0, a - 2500)
            hi_w = min(len(body_lq), a + len(anchor_lq) + 2500)
            window = body_lq[lo_w:hi_w]
            i = window.find(sl)
            j = window.find(el, i + len(sl)) if i >= 0 else -1
            base = lo_w
        else:
            base = body_lq.find(sl)
            i = 0 if base >= 0 else -1
            j = body_lq.find(el, base + len(sl)) if base >= 0 else -1
            window = body_lq
        if (base < 0 or i < 0 or j < 0) and anchor_lq and sl in anchor_lq:
            # Fallback: if `start` is a prefix of the anchor sentence, the intent
            # is "take the whole sentence". Return the full sentence, avoiding
            # false failures from overlapping start/end phrases on short lines.
            i0 = body_lq.find(anchor_lq)
            if i0 >= 0:
                en = body[i0: i0 + len(anchor_lq)]
                en = re.sub(r"\s+", " ", en.replace("\u200b", "").replace("\xa0", " ")).strip()
                items.append({
                    "n": n, "age_months": [lo, hi], "domain": DOMAIN[dom.strip()],
                    "en": en, "zh": "", "kind": KIND[kind.strip()], "value": VALUE[val.strip()],
                })
                continue
        if base < 0 or i < 0 or j < 0:
            print(f"ERROR line {idx}: start/end not found near sentence {n}: {start!r}~{end!r}")
            sys.exit(1)
        en = body[base + i: base + j + len(el)]
        # Clean layout artifacts (newlines / zero-width) into single spaces so
        # the stored en is a clean, readable sentence. Validation still checks
        # it against the original body via normalization.
        en = re.sub(r"\s+", " ", en.replace("\u200b", "").replace("\xa0", " ")).strip()

        # Self-contained heuristics (warn only).
        first = en.strip().lower()
        if first.startswith(FRAGMENT_STARTS) or first.startswith("that's ") or first.startswith("that is "):
            warns.append((idx, "fragment-start", en[:70]))
        wc = len(en.split())
        if wc < 6:
            warns.append((idx, f"short({wc}w)", en[:70]))

        items.append({
            "n": n,
            "age_months": [lo, hi],
            "domain": DOMAIN[dom.strip()],
            "en": en,
            "zh": "",
            "kind": KIND[kind.strip()],
            "value": VALUE[val.strip()],
        })

    dest = ROOT / "raw" / "en" / "preschool" / src.parent.name / (slug + ".raw.json")
    dest.parent.mkdir(parents=True, exist_ok=True)
    out = {
        "slug": slug, "url": raw.get("url"), "module": raw.get("module"),
        "body_en": body, "verification": "stage1_en_only",
        "verified_by": meta.get("verified_by", "人工逐句圈定完整英文结论"),
        "items": items,
    }
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"OK {dest.relative_to(ROOT)}  items={len(items)}  warns={len(warns)}")
    for idx, why, frag in warns:
        print(f"   WARN line {idx} [{why}]: {frag}")


if __name__ == "__main__":
    main()
