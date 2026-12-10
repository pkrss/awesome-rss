#!/usr/bin/env python3
"""Build deterministic OPML files from the JSON feed directory."""

import argparse
import json
from pathlib import Path
import sys
import xml.etree.ElementTree as ET


ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
OPML_DIR = ROOT / "opml"
OUTPUT_GROUPS = {
    "global-central-banks.opml": {"central-bank"},
    "global-financial-institutions.opml": {"financial-institution"},
    "global-meteorology.opml": {"meteorology"},
    "global-statistics-and-regulators.opml": {
        "financial-regulator",
        "statistical-office",
    },
    "all-feeds.opml": None,
}


def country_prefix(country_code):
    return "xx" if country_code is None else str(country_code).lower()


def load_feeds():
    feeds = []
    for path in sorted(DATA_DIR.glob("*.json")):
        with path.open(encoding="utf-8") as source:
            records = json.load(source)
        if not isinstance(records, list):
            raise ValueError(f"{path.relative_to(ROOT)} must contain a JSON array")
        for record in records:
            if isinstance(record, dict) and str(record.get("feed_url", "")).startswith(
                ("http://", "https://")
            ):
                feeds.append(record)
    return feeds


def make_opml(title, feeds):
    root = ET.Element("opml", version="2.0")
    head = ET.SubElement(root, "head")
    ET.SubElement(head, "title").text = title
    body = ET.SubElement(root, "body")

    categories = {}
    for feed in feeds:
        categories.setdefault(feed["category"], []).append(feed)
    for category in sorted(categories):
        group = ET.SubElement(body, "outline", text=category, title=category)
        for feed in sorted(categories[category], key=lambda item: item["name"].casefold()):
            ET.SubElement(
                group,
                "outline",
                type=feed["format"],
                text=feed["name"],
                title=feed["name"],
                xmlUrl=feed["feed_url"],
                htmlUrl=feed["homepage_url"],
            )

    ET.indent(root, space="  ")
    return '<?xml version="1.0" encoding="UTF-8"?>\n' + ET.tostring(
        root, encoding="unicode"
    ) + "\n"


def generated_files():
    feeds = load_feeds()
    files = {}
    for filename, categories in OUTPUT_GROUPS.items():
        selected = feeds if categories is None else [
            feed for feed in feeds if feed["category"] in categories
        ]
        title = filename.removesuffix(".opml").replace("-", " ").title()
        files[filename] = make_opml(title, selected)

    by_country = {}
    for feed in feeds:
        prefix = country_prefix(feed.get("country_code"))
        by_country.setdefault(prefix, []).append(feed)
    for prefix in sorted(by_country):
        filename = f"{prefix}_all.opml"
        files[filename] = make_opml(f"{prefix.upper()} All Feeds", by_country[prefix])
    return files


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check",
        action="store_true",
        help="fail if generated OPML differs from files on disk",
    )
    args = parser.parse_args()

    try:
        generated = generated_files()
    except (OSError, ValueError, json.JSONDecodeError, KeyError) as error:
        print(f"Could not build OPML: {error}", file=sys.stderr)
        return 1

    if args.check:
        stale = [
            filename
            for filename, content in generated.items()
            if not (OPML_DIR / filename).is_file()
            or (OPML_DIR / filename).read_text(encoding="utf-8") != content
        ]
        if stale:
            print(
                "Generated OPML is missing or out of date: " + ", ".join(stale),
                file=sys.stderr,
            )
            return 1
        print(f"Checked {len(generated)} OPML files.")
        return 0

    OPML_DIR.mkdir(parents=True, exist_ok=True)
    for filename, content in generated.items():
        (OPML_DIR / filename).write_text(content, encoding="utf-8")
    print(f"Built {len(generated)} OPML files in {OPML_DIR.relative_to(ROOT)}/.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
