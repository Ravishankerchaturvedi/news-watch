import json
from pathlib import Path

import pytest

from news_watch.cli import main
from news_watch.core import parse_feed, watch


FIXTURE = Path(__file__).parent / "fixtures.xml"


def test_parse_feed_keeps_date_and_source_url():
    items = parse_feed(FIXTURE.read_bytes(), "https://feeds.example.test/news.xml")
    assert items == [{
        "title": "Open standards make better tools",
        "summary": "A short public summary.",
        "published": "2026-12-17T12:00:00Z",
        "source_url": "https://news.example.test/story-1",
        "feed_url": "https://feeds.example.test/news.xml",
    }]


def test_watch_matches_title_or_summary_and_sorts():
    feeds = ["https://feeds.example.test/news.xml"]
    items, errors = watch("standards", feeds, fetch=lambda _: FIXTURE.read_bytes())
    assert errors == []
    assert items[0]["source_url"] == "https://news.example.test/story-1"


def test_cli_exit_codes(monkeypatch, capsys):
    monkeypatch.setattr("news_watch.cli.watch", lambda *args: ([], []))
    assert main(["nothing", "--feed", "https://feeds.example.test/news.xml"]) == 1
    assert json.loads(capsys.readouterr().out)["status"] == "no_matches"


def test_bad_limit_is_usage_error(capsys):
    assert main(["topic", "--limit", "0"]) == 64
    assert json.loads(capsys.readouterr().out)["status"] == "usage_error"
