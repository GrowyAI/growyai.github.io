#!/usr/bin/env python3
"""Merge compact line-format annotations into a raw skeleton.

Compact annotation file: one item per line
    n|age|domain|kind|zh[|value]
  n     : sentence number (from scripts/sentences.py)
  age   : "min-max" in months, e.g. "0-3", "6-12", "8-19"
  domain: one of the codes below
  kind  : one of the codes below
  zh    : Chinese translation (plain language, faithful)
  value : OPTIONAL 6th field (Toddler onward) - necessity rating decided at annotation time:
          core   = key parent decision point, must reach cards
          useful = supportive context, optional for cards
          Omitted => defaults to "core" (keeps Baby-format files working).
          A line with no value field means the sentence was judged worth recording;
          sentences not written into the file are simply not collected (this is the
          up-front necessity filter - no post-hoc screening pass needed).
  en-slice: OPTIONAL 7th field, only for long list sentences (e.g. milestones).
          Format: "startPhrase~endPhrase" - the script slices the exact substring
          from the source sentence between these two phrases (inclusive), so each
          sub-item gets an en that truly corresponds to its Chinese. Use "||" to
          separate it from earlier fields: n|age|dom|kind|zh|value||start~end

Optional header lines at top:
    #verification: full_text
    #verified_by: ...
    #skip: reason  (marks the whole article link_only / no substantive body)

Usage:
    python scripts/annotate_compact.py <slug> <compact.txt>

Domain codes:
  MOVE=运动 HEALTH=健康 SES=社交情绪 VA=视觉与听觉 MEDIA=屏幕与媒体
  LANG=语言 SAFE=安全 COG=认知 ST=嗅觉与触觉 TOY=玩具与活动
  SLEEP=睡眠 NUTR=进食与营养 MED=就医 MISC=综合 CLOTH=服饰
Kind codes:
  DESC=发展描述 ADVICE=行动建议 MILE=里程碑 FACT=事实澄清
  TOY=玩具建议 SAFETY=安全提示 WARN=警示信号
Value codes (optional 6th field):
  core=核心(必进卡片) useful=辅助(可选)
"""
import json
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


def main():
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(2)
    slug, ann_path = sys.argv[1], sys.argv[2]

    matches = list((ROOT / "raw" / "aap").rglob(slug + ".raw.json"))
    if len(matches) != 1:
        print(f"ERROR: found {len(matches)} skeletons for {slug}")
        sys.exit(1)
    path = matches[0]
    raw = json.loads(path.read_text(encoding="utf-8"))

    lines = Path(ann_path).read_text(encoding="utf-8").splitlines()
    meta = {}
    data_lines = []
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
        raw["verification"] = "link_only"
        raw["verified_by"] = meta["skip"]
        raw["items"] = []
        path.write_text(json.dumps(raw, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"OK(skip) {path.relative_to(ROOT)}  {meta['skip']}")
        return

    from sentences import sentences
    numbered = sentences(raw["body_en"])

    items = []
    for idx, ln in enumerate(data_lines, 1):
        # Optional 7th field: en slice marker appended after "||".
        en_slice = None
        if "||" in ln:
            ln, slice_spec = ln.split("||", 1)
            if "~" not in slice_spec:
                print(f"ERROR line {idx}: bad en-slice spec {slice_spec!r} (need start~end)")
                sys.exit(1)
            en_slice = tuple(x.strip() for x in slice_spec.split("~", 1))
        parts = ln.split("|", 5)
        if len(parts) not in (5, 6):
            print(f"ERROR line {idx}: expected 5 or 6 fields, got {len(parts)}: {ln[:100]}")
            sys.exit(1)
        # 6th field is the optional value rating.
        value = "core"
        if len(parts) == 6:
            value_code = parts[5].strip()
            if value_code not in VALUE:
                print(f"ERROR line {idx}: bad value {value_code!r} (expected core/useful)")
                sys.exit(1)
            value = value_code
        ns, age, dom, kind, zh = parts[0], parts[1], parts[2], parts[3], parts[4]
        try:
            n = int(ns.strip())
        except ValueError:
            print(f"ERROR line {idx}: bad n {ns!r}")
            sys.exit(1)
        if not (1 <= n <= len(numbered)):
            print(f"ERROR line {idx}: n {n} out of 1..{len(numbered)}")
            sys.exit(1)
        if dom.strip() not in DOMAIN:
            print(f"ERROR line {idx}: bad domain {dom!r}")
            sys.exit(1)
        if kind.strip() not in KIND:
            print(f"ERROR line {idx}: bad kind {kind!r}")
            sys.exit(1)
        try:
            lo_s, hi_s = age.strip().split("-")
            lo, hi = int(lo_s), int(hi_s)
        except ValueError:
            print(f"ERROR line {idx}: bad age {age!r}")
            sys.exit(1)
        zh = zh.strip()
        if not zh:
            print(f"ERROR line {idx}: empty zh")
            sys.exit(1)
        en = numbered[n - 1]
        if en_slice:
            start, end = en_slice
            # First try within the single sentence (existing milestone behavior).
            i = en.find(start)
            j = en.find(end, i + len(start)) if i >= 0 else -1
            if i >= 0 and j >= 0:
                en = en[i:j + len(end)]
            else:
                # Cross-sentence slice: locate in the full body with LENGTH-PRESERVING
                # quote normalization only (no whitespace compression), so matched
                # indices map back to the original text and `en` stays an exact
                # body substring. Anchor near sentence n to avoid hijacking by
                # repeated phrases elsewhere.
                def _quotes(s):
                    return (s.replace("\u2019", "'").replace("\u2018", "'")
                             .replace("\u201c", '"').replace("\u201d", '"')
                             .replace("\xa0", " "))
                body_lq = _quotes(raw["body_en"])
                anchor_lq = _quotes(numbered[n - 1])
                a = body_lq.find(anchor_lq)
                lo = max(0, a - 600)
                hi = min(len(body_lq), a + len(anchor_lq) + 600)
                window = body_lq[lo:hi]
                sl, el = _quotes(start), _quotes(end)
                i2 = window.find(sl)
                j2 = window.find(el, i2 + len(sl)) if i2 >= 0 else -1
                if i2 < 0 or j2 < 0:
                    print(f"ERROR line {idx}: cross-sentence en-slice markers not found near sentence {n}: {en_slice}")
                    sys.exit(1)
                en = raw["body_en"][lo + i2:lo + j2 + len(el)]
        items.append({
            "n": n,
            "age_months": [lo, hi],
            "domain": DOMAIN[dom.strip()],
            "en": en,
            "zh": zh,
            "kind": KIND[kind.strip()],
            "value": VALUE[value],
        })

    raw["items"] = items
    if "verification" in meta:
        raw["verification"] = meta["verification"]
    else:
        raw["verification"] = "full_text"
    if "verified_by" in meta:
        raw["verified_by"] = meta["verified_by"]
    else:
        raw["verified_by"] = "curl 正文抓取 + 句子编号逐句核对"
    path.write_text(json.dumps(raw, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"OK {path.relative_to(ROOT)}  items={len(items)}")


if __name__ == "__main__":
    main()
