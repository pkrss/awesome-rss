#!/usr/bin/env python3
"""Validate feed source records and optionally check live feed documents."""

import argparse
import json
from pathlib import Path
import re
import sys
from urllib.error import URLError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen
import xml.etree.ElementTree as ET


ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
REQUIRED_FIELDS = {
    "name",
    "region",
    "country_code",
    "category",
    "feed_url",
    "homepage_url",
    "format",
    "language",
    "notes",
}
TODO_PREFIX = "TODO:"
# Lowercase ISO alpha-2 prefix, or xx for international / multi-country.
FILENAME_RE = re.compile(r"^([a-z]{2})-[a-z0-9-]+\.json$")


def valid_web_url(value):
    try:
        parsed = urlsplit(value)
        return parsed.scheme == "https" and bool(parsed.hostname)
    except (TypeError, ValueError):
        return False


def is_todo(value):
    return isinstance(value, str) and value.startswith(TODO_PREFIX)


def expected_country_code(prefix):
    return None if prefix == "xx" else prefix.upper()


def check_live_feed(url):
    request = Request(url, headers={"User-Agent": "awesome-rss-feed-validator/1.0"})
    with urlopen(request, timeout=15) as response:
        document = response.read(2_000_001)
    if len(document) > 2_000_000:
        raise ValueError("feed document exceeds 2 MB")
    root = ET.fromstring(document)
    local_name = root.tag.rsplit("}", 1)[-1].lower()
    if local_name not in {"rss", "feed", "rdf"}:
        raise ValueError(f"unexpected XML root element: {local_name}")


def validate(check_urls=False):
    errors = []
    seen_urls = set()
    records_count = 0

    for path in sorted(DATA_DIR.glob("*.json")):
        match = FILENAME_RE.fullmatch(path.name)
        if not match:
            errors.append(
                f"{path.name}: filename must be {{lowercase-iso|xx}}-{{category}}.json"
            )
            continue
        file_prefix = match.group(1)
        file_country = expected_country_code(file_prefix)

        try:
            records = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as error:
            errors.append(f"{path.name}: cannot read JSON: {error}")
            continue
        if not isinstance(records, list):
            errors.append(f"{path.name}: expected a JSON array")
            continue

        for index, record in enumerate(records, start=1):
            location = f"{path.name}[{index}]"
            records_count += 1
            if not isinstance(record, dict):
                errors.append(f"{location}: expected an object")
                continue
            missing = REQUIRED_FIELDS - record.keys()
            if missing:
                errors.append(
                    f"{location}: missing fields: {', '.join(sorted(missing))}"
                )
                continue

            for field in ("name", "region", "category", "language", "notes"):
                if not isinstance(record[field], str) or not record[field].strip():
                    errors.append(f"{location}: {field} must be a non-empty string")
            if not re.fullmatch(r"[a-z0-9-]+", str(record["category"])):
                errors.append(f"{location}: category must use lowercase words and hyphens")
            if record["country_code"] is not None and not re.fullmatch(
                r"[A-Z]{2}", str(record["country_code"])
            ):
                errors.append(f"{location}: country_code must be an ISO alpha-2 code or null")
            elif record["country_code"] != file_country:
                errors.append(
                    f"{location}: country_code must match filename prefix "
                    f"{file_prefix} (expected {file_country!r})"
                )
            if not isinstance(record["format"], str) or record["format"] not in {
                "rss",
                "atom",
            }:
                errors.append(f"{location}: format must be rss or atom")
            if not valid_web_url(record["homepage_url"]):
                errors.append(f"{location}: homepage_url must be an HTTPS URL")

            feed_url = record["feed_url"]
            if is_todo(feed_url):
                if not isinstance(record["notes"], str) or not record["notes"].startswith(
                    TODO_PREFIX
                ):
                    errors.append(f"{location}: TODO feed_url requires TODO notes")
                continue
            if not valid_web_url(feed_url):
                errors.append(f"{location}: feed_url must be an HTTPS URL or TODO placeholder")
                continue
            if feed_url in seen_urls:
                errors.append(f"{location}: duplicate feed_url: {feed_url}")
            seen_urls.add(feed_url)

            if check_urls:
                try:
                    check_live_feed(feed_url)
                except (OSError, URLError, ET.ParseError, ValueError) as error:
                    errors.append(f"{location}: live feed check failed: {error}")

    return records_count, errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check-urls",
        action="store_true",
        help="fetch each feed and verify it returns an RSS or Atom XML document",
    )
    args = parser.parse_args()
    count, errors = validate(check_urls=args.check_urls)
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    print(f"Validated {count} feed records.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
