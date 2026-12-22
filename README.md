# news-watch

[![tests](https://github.com/Ravishankerchaturvedi/news-watch/actions/workflows/tests.yml/badge.svg)](https://github.com/Ravishankerchaturvedi/news-watch/actions/workflows/tests.yml) ![python](https://img.shields.io/badge/python-3.10%2B-blue) ![license](https://img.shields.io/badge/license-MIT-green) ![dependencies](https://img.shields.io/badge/dependencies-none-brightgreen)

**Watch public RSS and Atom feeds for a brand or topic, with publication dates and a source URL for every match.**

Part #07 of the Influence Engine parts series (Watch step).

## Problem

News monitoring that returns a keyword hit without its date or article URL is hard for a person or agent to trust. `news-watch` reads public RSS/Atom feeds, matches a topic in the title or summary, and returns compact JSON with dated, citable items.

## Install

```bash
pip install git+https://github.com/Ravishankerchaturvedi/news-watch
```

Use it as a Hermes skill:

```bash
hermes skills install https://raw.githubusercontent.com/Ravishankerchaturvedi/news-watch/main/skills/news-watch/SKILL.md
```

## Quickstart

```bash
news-watch space --limit 2
```

Real output from a public-feed run on 2026-12-18:

```json
{
  "status": "ok",
  "topic": "space",
  "run_date": "2026-12-18",
  "feeds": ["https://feeds.bbci.co.uk/news/rss.xml", "https://www.nasa.gov/rss/dyn/breaking_news.rss"],
  "matches": [
    {"title": "NASA Leaders, Gene Kranz to Discuss Moon Base Mission Control", "published": "2026-12-17T23:11:51Z", "source_url": "https://www.nasa.gov/news-release/nasa-leaders-gene-kranz-to-discuss-moon-base-mission-control/"},
    {"title": "Curiosity Blog, Sols 5097–5103: Flaky Layers and a Sprinkling of Dark Pebbles", "published": "2026-12-17T22:05:52Z", "source_url": "https://science.nasa.gov/blog/curiosity-blog-sols-5097-5103-flaky-layers-and-a-sprinkling-of-dark-pebbles/"}
  ],
  "errors": []
}
```

The output above is shortened for readability; the CLI also includes each item’s feed URL and summary. To exercise the stable non-success codes without network access:

```bash
news-watch nothing --feed examples/empty-feed.xml
news-watch topic --feed examples/does-not-exist.xml
```

## Three real public examples

These outputs were run on 2026-12-18 against the default BBC News and NASA feeds. They contain no private contact data:

- `examples/climate.json` — a climate topic matched a BBC article.
- `examples/technology.json` — a technology topic matched a NASA article.
- `examples/space.json` — a space topic matched two NASA articles.

## How it works

- Fetches each supplied feed with Python’s standard library and a descriptive user agent.
- Parses RSS 2, RSS 1 and Atom entries without third-party dependencies.
- Matches the topic case-insensitively against the title and summary.
- Sorts matches by the feed’s published timestamp and limits the result count.
- Keeps the article URL, feed URL, publication timestamp and a bounded summary together.

## Use it with AI agents

Agents can pass one or more public feed URLs with repeated `--feed` flags and cite `source_url` for every item. Exit code `0` means at least one match; `1` means feeds were read but no item matched; `2` means no match was possible because a feed failed. Invalid usage is returned as a JSON usage error. JSON is printed on every path.

## Limits

- RSS and Atom feeds must be publicly reachable; there is no login, browser automation or CAPTCHA handling.
- Matching is literal substring matching, not semantic search, deduplication or sentiment analysis.
- A feed’s own date and article link are reported as supplied; the tool does not fact-check or archive an article.
- Each feed response is capped at two megabytes and each request times out after fifteen seconds.

## About

Built by Ravi Shanker Chaturvedi at RAD Media, Mumbai. news-watch comes from the public-source monitoring step of our influence research workflow; we build AI systems for growing businesses. Questions, bugs or a custom build: open an issue.
