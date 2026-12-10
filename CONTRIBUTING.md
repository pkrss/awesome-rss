# Contributing

Contributions should improve the directory of official, publicly available
institutional RSS and Atom feeds.

## Inclusion rules

- Include feeds published by the institution itself or clearly linked from its
  official website.
- Limit submissions to government agencies, central banks, meteorological
  services, national statistical offices, financial or industry regulators,
  and recognized industry associations.
- Do not submit paywalled, scraped, private, unofficial, or user-generated
  feeds.
- Do not add article text, summaries copied from feeds, logos, images, or
  other third-party content.
- Verify that the feed URL is current and publicly accessible before opening a
  pull request. If you cannot verify a URL, add a `TODO` placeholder instead
  of guessing.

## Updating the directory

1. Edit the appropriate JSON file in `data/`. Filenames use a country-code
   prefix (`US-statistics.json`, `CN-central-banks.json`). Use `XX-` for
   international or multi-country institutions (`country_code` null). Do not
   mix different countries in one file. Each feed record must include `name`,
   `region`, `country_code`, `category`, `feed_url`, `homepage_url`, `format`,
   `language`, and `notes`.
2. Keep `feed_url` as an HTTPS URL for a feed, not a page that merely lists
   feeds. Use `rss` or `atom` for `format`.
3. Generate and validate the OPML files:

   ```sh
   python scripts/validate_feeds.py
   python scripts/build_opml.py
   ```

4. Include the generated OPML changes in the same pull request.

The GitHub Actions check runs source validation and confirms that the committed
OPML files match the source data.

## Removal requests

For correction or removal requests, open an Issue or Pull Request and identify
the organization and feed URL. Do not include copyrighted articles or private
contact information in the request.
