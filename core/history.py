"""Persistent download history and queue storage."""

from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from pathlib import Path

from core.settings import config_dir

MAX_HISTORY_ENTRIES = 1000


def _history_path() -> Path:
    d = config_dir()
    d.mkdir(parents=True, exist_ok=True)
    return d / "history.json"


def _queue_path() -> Path:
    d = config_dir()
    d.mkdir(parents=True, exist_ok=True)
    return d / "queue.json"


def _atomic_write_json(path: Path, payload) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    try:
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(payload, f, indent=2, ensure_ascii=False)
        os.replace(tmp, path)
    except Exception:
        try:
            with open(path, "w", encoding="utf-8") as f:
                json.dump(payload, f, indent=2, ensure_ascii=False)
            if tmp.exists():
                tmp.unlink(missing_ok=True)
        except Exception:
            pass


def _extract_id(url: str) -> str | None:
    import re
    if not url:
        return None
    m = re.search(
        r"(?:youtu\.be/|youtube\.com/(?:watch\?v=|embed/|shorts/|v/))([a-zA-Z0-9_-]{11})",
        url,
    )
    return m.group(1) if m else None


def _normalize_url(url: str) -> str:
    return (url or "").strip().rstrip("/").lower()


def load_history() -> list[dict]:
    """Load completed download records (newest first)."""
    path = _history_path()
    if not path.exists():
        return []
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        if isinstance(data, list):
            return data[:MAX_HISTORY_ENTRIES]
    except Exception:
        pass
    return []


def add_record(record: dict) -> dict:
    """Append a completed download record, keeping the most recent 1000 entries."""
    url = str(record.get("url", "")).strip()
    entry = {
        "url": url,
        "title": str(record.get("title") or url or "Video"),
        "filepath": str(record.get("filepath", "")),
        "quality": str(record.get("quality", "")),
        "format": str(record.get("format", "")),
        "size_bytes": int(record.get("size_bytes") or 0),
        "completed_at": str(
            record.get("completed_at")
            or datetime.now(timezone.utc).isoformat(timespec="seconds")
        ),
        "video_id": record.get("video_id") or _extract_id(url) or "",
    }
    records = load_history()
    records.insert(0, entry)
    records = records[:MAX_HISTORY_ENTRIES]
    _atomic_write_json(_history_path(), records)
    return entry


def clear_history() -> None:
    """Delete all stored download history."""
    _atomic_write_json(_history_path(), [])


def has_url(url: str) -> bool:
    """Return True if *url* (or its derived video_id) is already in history."""
    target_norm = _normalize_url(url)
    target_id = _extract_id(url)
    for rec in load_history():
        rec_url = _normalize_url(rec.get("url", ""))
        if target_norm and rec_url == target_norm:
            return True
        if target_id:
            rec_id = rec.get("video_id") or _extract_id(rec.get("url", ""))
            if rec_id and rec_id == target_id:
                return True
    return False


def load_queue() -> list[dict]:
    """Load persisted queue items."""
    path = _queue_path()
    if not path.exists():
        return []
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        if isinstance(data, list):
            return [item for item in data if isinstance(item, dict) and item.get("url")]
    except Exception:
        pass
    return []


def save_queue(items: list[dict]) -> None:
    """Persist the current queue state to disk atomically."""
    _atomic_write_json(_queue_path(), items)
