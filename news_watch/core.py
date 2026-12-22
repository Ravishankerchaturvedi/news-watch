"""Fetch public RSS/Atom feeds and return dated, cited topic matches."""

from __future__ import annotations

import email.utils
import re
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path
from html import unescape
from typing import Callable

DEFAULT_FEEDS = [
    "https://feeds.bbci.co.uk/news/rss.xml",
    "https://www.nasa.gov/rss/dyn/breaking_news.rss",
]
USER_AGENT = "news-watch/0.1 (public RSS reader)"


def _text(element: ET.Element | None, *names: str) -> str:
    if element is None:
        return ""
    for child in list(element):
        if child.tag.rsplit("}", 1)[-1] in names and child.text:
            return unescape(re.sub(r"<[^>]+>", " ", child.text)).strip()
    return ""


def _date(value: str) -> str:
    value = value.strip()
    if not value:
        return ""
    try:
        parsed = email.utils.parsedate_to_datetime(value)
    except (TypeError, ValueError):
        try:
            parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError:
            return value
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")


def parse_feed(xml: bytes, feed_url: str) -> list[dict[str, str]]:
    """Parse RSS 2, RSS 1 and Atom entries into a common shape."""
    root = ET.fromstring(xml)
    entries = [e for e in root.iter() if e.tag.rsplit("}", 1)[-1] in ("item", "entry")]
    results = []
    for entry in entries:
        link = _text(entry, "link")
        if not link:
            for child in list(entry):
                if child.tag.rsplit("}", 1)[-1] == "link":
                    link = child.attrib.get("href", "")
                    if link:
                        break
        title = _text(entry, "title")
        summary = _text(entry, "description", "summary", "content")
        published = _text(entry, "pubDate", "published", "updated", "date")
        if title and link:
            results.append({
                "title": title,
                "summary": summary[:500],
                "published": _date(published),
                "source_url": link,
                "feed_url": feed_url,
            })
    return results


def watch(
    topic: str,
    feeds: list[str] | None = None,
    limit: int = 10,
    fetch: Callable[[str], bytes] | None = None,
) -> tuple[list[dict[str, str]], list[str]]:
    """Return matching items and feed errors; matching is case-insensitive."""
    if not topic.strip():
        raise ValueError("topic must not be empty")
    if limit < 1 or limit > 100:
        raise ValueError("limit must be between 1 and 100")
    fetch = fetch or _fetch
    needle = topic.casefold()
    matches: list[dict[str, str]] = []
    errors: list[str] = []
    for feed_url in feeds or DEFAULT_FEEDS:
        try:
            items = parse_feed(fetch(feed_url), feed_url)
        except (ET.ParseError, OSError, ValueError) as exc:
            errors.append(f"{feed_url}: {exc.__class__.__name__}")
            continue
        for item in items:
            haystack = f"{item['title']} {item['summary']}".casefold()
            if needle in haystack:
                matches.append(item)
    matches.sort(key=lambda item: item["published"], reverse=True)
    return matches[:limit], errors


def _fetch(url: str) -> bytes:
    if not url.startswith(("http://", "https://")):
        return Path(url).read_bytes()
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=15) as response:
        return response.read(2_000_000)
