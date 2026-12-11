# awesome-rss

An open directory of publicly available RSS and Atom feeds published by
official government agencies, central banks, meteorological services, national
statistical offices, financial and industry regulators, and recognized
industry associations. The structured files in `data/` are the source of truth;
the OPML files in `opml/` are generated from them.

Only official, public institutional feeds are in scope. This project lists
plain-text organization names, public feed and homepage URLs, and basic
metadata. It does not host or redistribute feed articles or full-text content.

Browse and search the directory on the official website:
[https://awesome-rss.pkrss.com/](https://awesome-rss.pkrss.com/).

## Browse the feeds

- [All feeds](opml/all-feeds.opml)
- [Central banks](opml/global-central-banks.opml)
- [Financial institutions](opml/global-financial-institutions.opml)
- [Meteorology](opml/global-meteorology.opml)
- [Statistics and regulators](opml/global-statistics-and-regulators.opml)

Country aggregates (all categories for one country) are generated as
`opml/{cc}_all.opml`, for example [US](opml/us_all.opml), [CN](opml/cn_all.opml),
and [international / `xx`](opml/xx_all.opml).

Import an OPML file into an RSS reader to subscribe to its listed feeds.
Records with a `TODO` feed URL are research placeholders and are omitted from
generated OPML files.

## Contributing

Read [CONTRIBUTING.md](CONTRIBUTING.md) before proposing a feed. Add or update
records in lowercase country-prefixed `data/{cc}-*.json` files (`xx-` for
international), then run:

```sh
python scripts/validate_feeds.py
python scripts/build_opml.py
```

Commit the source-data changes and generated OPML together. Pull requests run
the same source checks and verify that generated files are up to date.

## Legal and compliance

The repository's metadata and directory structure are dedicated to the public
domain under [CC0 1.0](LICENSE). This dedication applies only to the material
in this repository; it does not apply to linked websites or feed content.

No articles, full-text content, or third-party logos or trademarks are hosted
or redistributed here—only plain-text names, public feed URLs, and basic
metadata. All trademarks, feed contents, and copyrights remain the property of
their respective organizations. Listing a feed does not imply endorsement or
affiliation.

To request correction or removal of a listing, open a GitHub Issue or submit a
Pull Request identifying the affected organization and URL. We will review
requests promptly and remove or correct a listing when appropriate.
