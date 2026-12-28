"""Version checker and updater for yt-dlp.

Frozen builds use Approach A (standalone yt-dlp binary stored in
<config_dir>/bin/yt-dlp[.exe]) so updates work without a system Python.
"""
from __future__ import annotations

import json
import os
import platform
import shutil
import subprocess
import sys
import threading
import urllib.request
from pathlib import Path
from typing import Callable

from core.settings import config_dir

PYPI_URL = "https://pypi.org/pypi/yt-dlp/json"
GITHUB_LATEST_URL = "https://api.github.com/repos/yt-dlp/yt-dlp/releases/latest"
_IS_FROZEN = getattr(sys, "frozen", False)


def get_ytdlp_binary_path() -> Path:
    """Return the path where the self-updated standalone yt-dlp binary lives."""
    name = "yt-dlp.exe" if sys.platform == "win32" else "yt-dlp"
    return config_dir() / "bin" / name


def find_ytdlp_binary() -> Path | None:
    """Return the standalone yt-dlp binary path if present, else None."""
    p = get_ytdlp_binary_path()
    return p if p.is_file() else None


def _get_binary_asset_name() -> str:
    if sys.platform == "win32":
        return "yt-dlp.exe"
    arch = platform.machine().lower()
    if "aarch64" in arch or "arm64" in arch:
        return "yt-dlp_linux_aarch64"
    return "yt-dlp_linux"


def parse_version(v_str: str) -> tuple[int, ...]:
    parts = []
    for chunk in v_str.split("."):
        digits = "".join(c for c in chunk if c.isdigit())
        if digits:
            parts.append(int(digits))
    return tuple(parts)


def get_installed_version() -> str:
    bin_path = find_ytdlp_binary()
    if bin_path is not None:
        try:
            cflags = getattr(subprocess, "CREATE_NO_WINDOW", 0) if sys.platform == "win32" else 0
            out = subprocess.check_output(
                [str(bin_path), "--version"],
                stderr=subprocess.DEVNULL,
                timeout=5,
                creationflags=cflags,
            )
            ver = out.decode("utf-8", "ignore").strip()
            if ver:
                return ver
        except Exception:
            pass
    try:
        import yt_dlp.version
        return yt_dlp.version.__version__
    except Exception:
        return "unknown"


def _fetch_latest_github() -> dict:
    req = urllib.request.Request(
        GITHUB_LATEST_URL,
        headers={
            "User-Agent": "Klipwerk/1.1",
            "Accept": "application/vnd.github+json",
        },
    )
    with urllib.request.urlopen(req, timeout=8) as resp:
        return json.load(resp)


def _fetch_latest() -> str:
    if _IS_FROZEN or find_ytdlp_binary() is not None:
        try:
            release = _fetch_latest_github()
            tag = str(release.get("tag_name", "")).lstrip("v").strip()
            if tag:
                return tag
        except Exception:
            pass
    req = urllib.request.Request(PYPI_URL, headers={"User-Agent": "Klipwerk/1.1"})
    with urllib.request.urlopen(req, timeout=6) as resp:
        data = json.load(resp)
    return data["info"]["version"]


def _download_standalone_binary() -> str:
    """Download the latest standalone yt-dlp binary into <config>/bin atomically."""
    release = _fetch_latest_github()
    asset_name = _get_binary_asset_name()
    download_url = ""
    for asset in release.get("assets", []):
        if asset.get("name") == asset_name:
            download_url = asset.get("browser_download_url", "")
            break
    if not download_url:
        raise RuntimeError(f"Asset {asset_name} not found in latest yt-dlp release.")

    dest = get_ytdlp_binary_path()
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(dest.suffix + ".tmp")

    req = urllib.request.Request(download_url, headers={"User-Agent": "Klipwerk/1.1"})
    try:
        with urllib.request.urlopen(req, timeout=120) as resp, open(tmp, "wb") as f_out:
            shutil.copyfileobj(resp, f_out, length=65_536)
        if sys.platform != "win32":
            tmp.chmod(0o755)
        os.replace(tmp, dest)
    except Exception:
        tmp.unlink(missing_ok=True)
        raise

    return get_installed_version()


def _find_pip_python() -> list[str] | None:
    if not _IS_FROZEN:
        return [sys.executable, "-m", "pip"]

    for name in ("python", "python3", "py"):
        path = shutil.which(name)
        if path:
            try:
                cflags = getattr(subprocess, "CREATE_NO_WINDOW", 0) if sys.platform == "win32" else 0
                subprocess.check_call(
                    [path, "-c", "import pip"],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    timeout=5,
                    creationflags=cflags,
                )
                return [path, "-m", "pip"]
            except Exception:
                continue

    return None


def check_update_async(
    callback: Callable[[str, str, bool], None]
) -> None:
    """
    Fire-and-forget version check.
    Calls callback(current, latest, update_available) on the background thread.
    The caller must route the result back to the main thread via a queue.
    """
    def _run():
        try:
            current = get_installed_version()
            latest = _fetch_latest()
            if current != "unknown":
                cur_tuple = parse_version(current)
                lat_tuple = parse_version(latest)
                needs = lat_tuple > cur_tuple
            else:
                needs = False
            callback(current, latest, needs)
        except Exception:
            pass  # silently ignore network errors

    threading.Thread(target=_run, daemon=True, name="ytdlp-update-check").start()


def update_ytdlp_async(
    on_done: Callable[[bool, str], None]
) -> None:
    """
    Upgrade yt-dlp in a background thread and call on_done(success, new_version_or_error).

    In frozen builds, downloads the standalone yt-dlp release binary into
    <config_dir>/bin/ (no system Python required). On Windows, falls back to
    `yt-dlp.exe -U` if a binary is already present and the GitHub download fails.
    """
    def _run():
        if _IS_FROZEN:
            try:
                new_ver = _download_standalone_binary()
                on_done(True, new_ver)
                return
            except Exception as dl_exc:
                # Windows fallback: self-update an existing standalone binary
                existing = find_ytdlp_binary()
                if sys.platform == "win32" and existing is not None:
                    try:
                        cflags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
                        subprocess.check_call(
                            [str(existing), "-U"],
                            stdout=subprocess.DEVNULL,
                            stderr=subprocess.DEVNULL,
                            timeout=120,
                            creationflags=cflags,
                        )
                        on_done(True, get_installed_version())
                        return
                    except Exception:
                        pass
                on_done(False, str(dl_exc))
                return

        pip_cmd = _find_pip_python()
        if pip_cmd is None:
            on_done(
                False,
                "No system Python found. Install Python from python.org to enable updates."
            )
            return
        try:
            cflags = getattr(subprocess, "CREATE_NO_WINDOW", 0) if sys.platform == "win32" else 0
            subprocess.check_call(
                pip_cmd + ["install", "-U", "yt-dlp", "-q"],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                creationflags=cflags,
            )
            new_ver = get_installed_version()
            on_done(True, new_ver)
        except Exception as exc:
            on_done(False, str(exc))

    threading.Thread(target=_run, daemon=True, name="ytdlp-updater").start()
