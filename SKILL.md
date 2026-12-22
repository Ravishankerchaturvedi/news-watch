---
name: news-watch
description: Use when an agent needs dated, citable public news items about a brand or topic from RSS or Atom feeds. It returns JSON with a source URL for every match and stable exit codes for no matches, feed failures and bad usage.
version: 0.1.0
author: Ravi Shanker Chaturvedi
license: MIT
platforms: [linux, macos, windows]
tags: [research, news, rss, monitoring, citations, ai-agents]
metadata:
  hermes:
    tags: [Research, News, Monitoring, Citations, AI-Agents]
---

# news-watch

Use this skill when a public-source watch step needs dated article evidence for a topic. It does not access private systems or infer a story that is absent from the feed.

## Install

```bash
pip install git+https://github.com/Ravishankerchaturvedi/news-watch
```

## Procedure

1. Run `news-watch <topic> --limit 10 --json` with one or more public RSS/Atom URLs using repeated `--feed` flags when the defaults are not suitable.
2. Read `matches`; each result has `title`, `published`, `source_url`, `feed_url` and a bounded `summary`.
3. Cite `source_url` beside every item and preserve `published` as the feed-provided date.
4. Branch on the exit code: `0` has matches, `1` has no matches, `2` means feed failure, and `64` means bad usage.

## Rules

- Use public feeds only. Do not attempt login, CAPTCHA bypass or private endpoints.
- Treat the feed’s article URL and date as provenance, not as independent fact-checking.
- Keep the topic and feed list bounded; do not turn this into an unrestricted crawler.
- If the result is `no_matches`, report that no matching item was found rather than inventing one.
