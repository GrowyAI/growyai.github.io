#!/usr/bin/env python3
"""Build parent-guide inline data and lint claim constraints.

Run from the parent-guide directory:
    python scripts/build.py

Outputs:
    data/claims-inline.js   browser-ready data (file:// friendly)
Exits non-zero on lint errors; prints warnings for items needing review.

Age model: age_min/age_max are months on a continuous 0-216 axis.
There are deliberately NO preset age bands — each claim keeps its own
interval, and the UI slices the axis at the chosen age (same model as
zh/timeline.html's segments).
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
MAX_AGE_MONTHS = 216
MAX_SENTENCES = 3
MAX_PER_DOMAIN = 10


def count_sentences(text):
    parts = re.split(r"[。！？!?]+", text)
    return sum(1 for p in parts if p.strip())


def main():
    errors = []
    warnings = []
    sources_doc = json.loads((DATA / "sources.json").read_text(encoding="utf-8"))
    claims_doc = json.loads((DATA / "claims.json").read_text(encoding="utf-8"))
    sources = {s["id"]: s for s in sources_doc["sources"]}
    claims = claims_doc["claims"]

    seen = set()
    domain_counts = {}
    for c in claims:
        cid = c.get("id", "<no id>")
        if cid in seen:
            errors.append(f"{cid}: duplicate id")
        seen.add(cid)

        n = count_sentences(c.get("zh", ""))
        if n > MAX_SENTENCES:
            errors.append(f"{cid}: {n} sentences, max {MAX_SENTENCES}")

        ids = c.get("source_ids", [])
        if not ids:
            errors.append(f"{cid}: no citation")
        for sid in ids:
            if sid not in sources:
                errors.append(f"{cid}: unknown source {sid}")

        markers = re.findall(r"\[(\d+)\]", c.get("zh", ""))
        nums = {"s" + m for m in markers}
        if nums != set(ids):
            errors.append(f"{cid}: citation markers {sorted(nums)} != source_ids {sorted(ids)}")

        if c.get("evidence") == "待核对":
            warnings.append(f"{cid}: evidence 待核对 — {c.get('checked', '')}")

        for sid in ids:
            src = sources[sid]
            if src.get("rights_tier") == "C" and c.get("quote"):
                errors.append(f"{cid}: tier C source cannot be quoted verbatim")

        lo, hi = c.get("age_min"), c.get("age_max")
        if not isinstance(lo, (int, float)) or not isinstance(hi, (int, float)):
            errors.append(f"{cid}: age_min/age_max must be numbers (months)")
        elif not (0 <= lo < hi <= MAX_AGE_MONTHS):
            errors.append(f"{cid}: invalid age range {lo}–{hi} months")

        if not c.get("age_label"):
            warnings.append(f"{cid}: missing age_label")

        domain = c.get("domain", "<none>")
        domain_counts[domain] = domain_counts.get(domain, 0) + 1

    for domain, n in sorted(domain_counts.items()):
        if n > MAX_PER_DOMAIN:
            errors.append(f"{domain}: {n} claims, max {MAX_PER_DOMAIN}")

    if errors:
        print("LINT ERRORS:")
        for e in errors:
            print(" -", e)
        sys.exit(1)

    for w in warnings:
        print("WARNING:", w)

    payload = {
        "meta": {**sources_doc["meta"], **claims_doc["meta"]},
        "sources": sources_doc["sources"],
        "claims": claims,
    }
    out = DATA / "claims-inline.js"
    out.write_text(
        "window.PARENT_GUIDE_DATA = " +
        json.dumps(payload, ensure_ascii=False, separators=(",", ":")) + ";\n",
        encoding="utf-8",
    )
    print(f"OK: {len(claims)} claims, {len(sources)} sources -> {out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
