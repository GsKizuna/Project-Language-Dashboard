from __future__ import annotations

# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at https://mozilla.org/MPL/2.0/.

import json
import logging
import os
import re
import threading
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

GITHUB_REPOSITORY = "GsKizuna/Project-Language-Dashboard"
GITHUB_LATEST_RELEASE_API = (
    f"https://api.github.com/repos/{GITHUB_REPOSITORY}/releases/latest"
)
GITHUB_RELEASES_URL = f"https://github.com/{GITHUB_REPOSITORY}/releases"

UPDATE_CHECK_TIMEOUT_SECONDS = 3
UPDATE_CACHE_SECONDS = 6 * 60 * 60
UPDATE_ERROR_CACHE_SECONDS = 15 * 60

_VERSION_RE = re.compile(r"^[vV]?(\d+)\.(\d+)\.(\d+)(?:[-+].*)?$")
_CACHE_LOCK = threading.Lock()
_CACHE_PAYLOAD: dict | None = None
_CACHE_EXPIRES_AT = 0.0


def update_check_enabled() -> bool:
    value = os.environ.get("DASHBOARD_UPDATE_CHECK", "1").strip().lower()
    return value not in {"0", "false", "no", "off"}


def read_local_version(version_path: Path) -> str:
    try:
        value = version_path.read_text(encoding="utf-8").strip()
    except OSError:
        return "0.0.0"
    return value or "0.0.0"


def parse_version(value: str) -> tuple[int, int, int] | None:
    match = _VERSION_RE.fullmatch(str(value or "").strip())
    if not match:
        return None
    return tuple(int(part) for part in match.groups())


def normalized_version(value: str) -> str | None:
    parsed = parse_version(value)
    if parsed is None:
        return None
    return ".".join(str(part) for part in parsed)


def compare_versions(left: str, right: str) -> int | None:
    left_version = parse_version(left)
    right_version = parse_version(right)
    if left_version is None or right_version is None:
        return None
    return (left_version > right_version) - (left_version < right_version)


def _unavailable_payload(current_version: str, *, enabled: bool = True) -> dict:
    return {
        "enabled": enabled,
        "current_version": current_version,
        "latest_version": None,
        "state": "unavailable" if enabled else "disabled",
        "update_available": False,
        "is_latest": None,
        "release_url": GITHUB_RELEASES_URL,
        "checked_at": None,
    }


def _fetch_latest_release(current_version: str) -> dict:
    request = Request(
        GITHUB_LATEST_RELEASE_API,
        headers={
            "Accept": "application/vnd.github+json",
            "User-Agent": f"Project-Language-Dashboard/{current_version}",
        },
    )

    with urlopen(request, timeout=UPDATE_CHECK_TIMEOUT_SECONDS) as response:
        payload = json.load(response)

    latest_version = normalized_version(str(payload.get("tag_name", "")))
    current_normalized = normalized_version(current_version)
    if latest_version is None or current_normalized is None:
        raise ValueError("Unsupported release version format")

    comparison = compare_versions(latest_version, current_normalized)
    if comparison is None:
        raise ValueError("Unable to compare release versions")

    if comparison > 0:
        state = "update_available"
    elif comparison == 0:
        state = "latest"
    else:
        state = "ahead"

    release_url = str(payload.get("html_url") or "").strip()
    if not release_url:
        release_url = GITHUB_RELEASES_URL

    return {
        "enabled": True,
        "current_version": current_normalized,
        "latest_version": latest_version,
        "state": state,
        "update_available": state == "update_available",
        "is_latest": state == "latest",
        "release_url": release_url,
        "checked_at": datetime.now(timezone.utc).isoformat(),
    }


def check_latest_release(version_path: Path, *, force: bool = False) -> dict:
    """Return the local/latest release status without raising network errors.

    Successful checks are cached for six hours. Failed checks are cached for
    fifteen minutes so an unavailable GitHub API never prevents the dashboard
    from starting or continuously retries in the background.
    """
    global _CACHE_PAYLOAD, _CACHE_EXPIRES_AT

    current_version = normalized_version(read_local_version(version_path)) or "0.0.0"
    if not update_check_enabled():
        return _unavailable_payload(current_version, enabled=False)

    now = time.monotonic()
    with _CACHE_LOCK:
        if not force and _CACHE_PAYLOAD is not None and now < _CACHE_EXPIRES_AT:
            return dict(_CACHE_PAYLOAD)

        try:
            result = _fetch_latest_release(current_version)
            ttl = UPDATE_CACHE_SECONDS
        except (HTTPError, URLError, TimeoutError, OSError, ValueError, json.JSONDecodeError) as exc:
            logging.getLogger(__name__).info("Release check unavailable: %s", exc)
            result = _unavailable_payload(current_version)
            ttl = UPDATE_ERROR_CACHE_SECONDS

        _CACHE_PAYLOAD = dict(result)
        _CACHE_EXPIRES_AT = now + ttl
        return dict(result)
