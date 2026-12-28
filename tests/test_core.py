"""Headless unit tests for Klipwerk core modules."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import core.history as history_mod
from core.clipboard_watcher import extract_first_url
from core.downloader import _parse_custom_args, sanitize_filename
from core.errors import friendly_error
from core.updater import parse_version


# ---------------------------------------------------------------------------
# sanitize_filename
# ---------------------------------------------------------------------------

def test_sanitize_filename_strips_reserved_chars():
    assert sanitize_filename('a\\b/c:d*e?f"g<h>i|j') == "abcdefghij"


def test_sanitize_filename_strips_traversal_and_edge_dots():
    res = sanitize_filename("..secret..file...")
    assert ".." not in res
    assert not res.startswith(".")
    assert not res.endswith(".")


def test_sanitize_filename_caps_length():
    long_name = "x" * 250
    assert len(sanitize_filename(long_name)) == 180


def test_sanitize_filename_empty():
    assert sanitize_filename("") == ""


# ---------------------------------------------------------------------------
# _parse_custom_args
# ---------------------------------------------------------------------------

def test_parse_custom_args_extracts_supported_flags():
    raw = (
        '--proxy=http://127.0.0.1:8080 '
        '--no-check-certificate '
        '--cookies=/tmp/cookies.txt '
        '--user-agent="MyAgent/1.0"'
    )
    parsed = _parse_custom_args(raw)
    assert parsed["proxy"] == "http://127.0.0.1:8080"
    assert parsed["nocheckcertificate"] is True
    assert parsed["cookiefile"] == "/tmp/cookies.txt"
    assert parsed["user_agent"] == "MyAgent/1.0"


def test_parse_custom_args_empty_and_malformed():
    assert _parse_custom_args("") == {}
    assert _parse_custom_args("--proxy='unterminated") == {}


# ---------------------------------------------------------------------------
# friendly_error
# ---------------------------------------------------------------------------

def test_friendly_error_mappings():
    cases = [
        ("ERROR: Private video", "private"),
        ("Sign in to confirm your age", "age-restricted"),
        ("The uploader has not made this video available in your country", "geo-blocked"),
        ("Unsupported URL: https://example.com", "not from a supported site"),
        ("ERROR: Video unavailable", "unavailable"),
        ("Read timed out.", "network problem"),
        ("HTTP Error 403: Forbidden", "403"),
        ("HTTP Error 429: Too Many Requests", "429"),
    ]
    for raw, expected in cases:
        msg = friendly_error(raw)
        assert expected in msg.lower()
        assert raw[:30] in msg


def test_friendly_error_passthrough_and_truncate():
    raw = "Custom unusual failure " + ("Z" * 400)
    msg = friendly_error(raw)
    assert msg.startswith("Custom unusual failure")
    assert len(msg) == 300


# ---------------------------------------------------------------------------
# parse_version
# ---------------------------------------------------------------------------

def test_parse_version_and_comparison():
    assert parse_version("2024.08.06") == (2024, 8, 6)
    assert parse_version("v2025.01.15") == (2025, 1, 15)
    assert parse_version("2025.01.15") > parse_version("2024.12.31")
    assert parse_version("2024.08.06") == parse_version("2024.8.6")


# ---------------------------------------------------------------------------
# extract_first_url
# ---------------------------------------------------------------------------

def test_extract_first_url():
    assert extract_first_url("Check out https://www.youtube.com/watch?v=dQw4w9WgXcQ today!") == (
        "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
    )
    assert extract_first_url("https://youtu.be/abc12345678") == "https://youtu.be/abc12345678"
    assert extract_first_url("no link here") is None
    assert extract_first_url("") is None


# ---------------------------------------------------------------------------
# history round-trip
# ---------------------------------------------------------------------------

def test_history_roundtrip(tmp_path, monkeypatch):
    monkeypatch.setattr(history_mod, "config_dir", lambda app_name="Klipwerk": tmp_path)

    assert history_mod.load_history() == []
    url = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
    assert history_mod.has_url(url) is False

    history_mod.add_record({
        "url": url,
        "title": "Test Video",
        "filepath": str(tmp_path / "test.mp4"),
        "quality": "1080p Full HD",
        "format": "MP4",
        "size_bytes": 12345,
    })

    items = history_mod.load_history()
    assert len(items) == 1
    assert items[0]["title"] == "Test Video"
    assert items[0]["video_id"] == "dQw4w9WgXcQ"
    assert history_mod.has_url(url) is True
    assert history_mod.has_url("https://youtu.be/dQw4w9WgXcQ") is True
    assert history_mod.has_url("https://www.youtube.com/watch?v=aaaaaaaaaaa") is False

    history_mod.clear_history()
    assert history_mod.load_history() == []


def test_find_existing_download_with_brackets(tmp_path):
    from core.downloader import find_existing_download
    vid = tmp_path / "My Video [dQw4w9WgXcQ].mp4"
    vid.write_bytes(b"data")
    assert find_existing_download(str(tmp_path), "https://www.youtube.com/watch?v=dQw4w9WgXcQ") == vid
    part = tmp_path / "Partial [abc12345678].mp4.part"
    part.write_bytes(b"partial")
    assert find_existing_download(str(tmp_path), "https://youtu.be/abc12345678") is None


def test_queue_persistence_roundtrip(tmp_path, monkeypatch):
    monkeypatch.setattr(history_mod, "config_dir", lambda app_name="Klipwerk": tmp_path)
    items = [
        {"url": "https://youtu.be/dQw4w9WgXcQ", "quality": "720p HD", "format": "MP4", "custom_title": "", "status": "paused"}
    ]
    history_mod.save_queue(items)
    loaded = history_mod.load_queue()
    assert loaded == items
