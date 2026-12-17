#!/usr/bin/env python3
"""Build data/landmarks-inline.js from data/landmarks.json.

landmarks.json is the single source of truth. The generated inline JS keeps
the page usable from file:// without fetch(), and adds a lowercase search blob.
Do not edit the generated file by hand.
"""
import csv
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "data" / "landmarks.json"
OUTPUT = HERE / "data" / "landmarks-inline.js"
RIGHTS_CSV = HERE / "data" / "commercial-rights.csv"

REQUIRED = (
    "id", "order", "category", "level", "name_zh", "name_en",
    "location_zh", "location_en", "era_zh", "era_en",
    "intro_zh", "intro_en", "sources", "facts", "image",
)
SOURCE_REQUIRED = ("id", "label_zh", "label_en", "url", "accessed_on")
FACT_REQUIRED = ("key", "zh", "en", "source_ids")
IMAGE_REQUIRED = (
    "thumb", "alt_zh", "alt_en", "commons_file", "author",
    "license", "license_url", "page_url", "original_url",
    "verified_on", "modified",
)


def main():
    items = json.loads(SOURCE.read_text(encoding="utf-8"))

    if len(items) < 1:
        raise RuntimeError("No items in dataset")
    ids = [item["id"] for item in items]
    orders = [item["order"] for item in items]
    if len(set(ids)) != len(ids):
        raise RuntimeError("Duplicate landmark id")
    if sorted(orders) != list(range(1, len(items) + 1)):
        raise RuntimeError("order must be unique and cover 1..N")

    out = []
    for item in items:
        missing = [key for key in REQUIRED if key not in item]
        if missing:
            raise RuntimeError(f"{item.get('id')}: missing {missing}")
        # Level 1 is the public-facing core; level 2 items stay in the data
        # (and in the rights ledger) but are hidden from lists and search.
        if item["level"] not in (1, 2):
            raise RuntimeError(f"{item['id']}: level must be 1 or 2")
        missing_image = [key for key in IMAGE_REQUIRED if key not in item["image"]]
        if missing_image:
            raise RuntimeError(f"{item['id']}: image missing {missing_image}")
        # Commercial-readiness evidence. Every image must carry a rights
        # record with a valid status, so adding an item without checking its
        # licence is impossible to do silently.
        rights = item["image"].get("rights")
        if not isinstance(rights, dict):
            raise RuntimeError(f"{item['id']}: image.rights missing")
        rights_required = (
            "status", "basis", "attribution_required", "share_alike",
            "commercial_ok", "verified_on", "note",
        )
        missing_rights = [key for key in rights_required if key not in rights]
        if missing_rights:
            raise RuntimeError(f"{item['id']}: rights missing {missing_rights}")
        if rights["status"] not in ("clear", "attribution", "review"):
            raise RuntimeError(f"{item['id']}: bad rights.status {rights['status']}")
        if rights["status"] == "review" and rights["commercial_ok"]:
            raise RuntimeError(f"{item['id']}: review item must not be commercial_ok")
        if not (HERE / item["image"]["thumb"]).is_file():
            raise RuntimeError(f"{item['id']}: missing thumbnail {item['image']['thumb']}")
        # Optional full-view image (used by the scrollable detail view for
        # very long / very wide paintings). If declared, it must exist.
        full = item["image"].get("full")
        if full and not (HERE / full).is_file():
            raise RuntimeError(f"{item['id']}: missing full image {full}")
        source_ids = set()
        for source in item["sources"]:
            missing_source = [key for key in SOURCE_REQUIRED if key not in source]
            if missing_source:
                raise RuntimeError(f"{item['id']}: source missing {missing_source}")
            source_ids.add(source["id"])
        if not item["facts"]:
            raise RuntimeError(f"{item['id']}: facts is empty")
        for fact in item["facts"]:
            missing_fact = [key for key in FACT_REQUIRED if key not in fact]
            if missing_fact:
                raise RuntimeError(f"{item['id']}: fact missing {missing_fact}")
            if not fact["source_ids"] or not set(fact["source_ids"]) <= source_ids:
                raise RuntimeError(f"{item['id']}: fact has invalid source_ids")

        # Optional per-category fields are included in search when present.
        optional_fields = (
            "dynasty_zh", "dynasty_en", "artist_zh", "artist_en",
            "medium_zh", "medium_en", "collection_zh", "collection_en",
        )
        values = [
            item["id"], item["category"], item["name_zh"], item["name_en"],
            item["location_zh"], item["location_en"],
            item["era_zh"], item["era_en"],
            item["intro_zh"], item["intro_en"],
            item["image"]["author"], item["image"]["license"],
        ]
        values.extend(str(item[field]) for field in optional_fields if field in item)
        search_blob = " ".join(str(value) for value in values).lower()

        out.append({**item, "search": search_blob})

    # Categories are derived from data, in first-appearance order, so the UI
    # can render tabs without hard-coding them.
    categories = []
    for item in out:
        if item["category"] not in categories:
            categories.append(item["category"])

    payload = {
        "generatedFrom": "data/landmarks.json",
        "itemCount": len(out),
        "categories": categories,
        "items": out,
    }
    OUTPUT.write_text(
        "/* Generated by build_data.py — do not edit by hand. */\n"
        "window.OUR_CHINA_DATA = "
        + json.dumps(payload, ensure_ascii=False, indent=2)
        + ";\n",
        encoding="utf-8",
    )
    # Commercial-readiness ledger, regenerated on every build so a future
    # printable edition can filter to cleared items in one place.
    with RIGHTS_CSV.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.writer(handle)
        writer.writerow([
            "id", "name_zh", "name_en", "category", "level", "status", "basis",
            "commercial_ok", "attribution_required", "share_alike",
            "licence_url", "page_url", "verified_on", "note",
        ])
        for item in out:
            image, rights = item["image"], item["image"]["rights"]
            writer.writerow([
                item["id"], item["name_zh"], item["name_en"], item["category"],
                item["level"],
                rights["status"], rights["basis"],
                "yes" if rights["commercial_ok"] else "no",
                "yes" if rights["attribution_required"] else "no",
                "yes" if rights["share_alike"] else "no",
                image.get("license_url", ""), image.get("page_url", ""),
                rights["verified_on"], rights["note"],
            ])
    usable = sum(1 for item in out if item["image"]["rights"]["commercial_ok"])
    print(f"wrote {OUTPUT} ({len(out)} items, categories: {', '.join(categories)})")
    print(f"wrote {RIGHTS_CSV} ({usable}/{len(out)} commercially usable)")


if __name__ == "__main__":
    main()
