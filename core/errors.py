"""Friendly error message mapping for common yt-dlp failures."""

from __future__ import annotations

_ERROR_MAP: list[tuple[tuple[str, ...], str]] = [
    (
        ("private video",),
        "This video is private — sign in with browser cookies in Settings.",
    ),
    (
        ("sign in to confirm your age", "age-restricted", "age restricted"),
        "This video is age-restricted — sign in with browser cookies in Settings.",
    ),
    (
        ("not available in your country", "in your country", "geo-restricted", "geo restricted", "geo"),
        "This video is geo-blocked in your region — try using a proxy in Settings.",
    ),
    (
        ("unsupported url",),
        "This URL is not from a supported site.",
    ),
    (
        ("video unavailable", "has been removed", "this video is no longer available"),
        "This video is unavailable or has been removed.",
    ),
    (
        ("timed out", "connection", "failed to resolve", "network is unreachable"),
        "A network problem occurred — check your internet connection and try again.",
    ),
    (
        ("http error 403", "forbidden"),
        "Access denied (HTTP 403) — try selecting browser cookies in Settings.",
    ),
    (
        ("http error 429", "too many requests"),
        "Rate limited by the site (HTTP 429) — wait a moment and try again.",
    ),
]


def friendly_error(raw: str) -> str:
    """Map a raw yt-dlp error string to a plain-language message.

    Appends the first 300 characters of the raw error in parentheses for
    debugging when a known pattern matches.
    """
    text = (raw or "").strip()
    if not text:
        return "An unknown error occurred."

    low = text.lower()
    snippet = text[:300]
    for keywords, message in _ERROR_MAP:
        if any(kw in low for kw in keywords):
            return f"{message} ({snippet})"

    return snippet
