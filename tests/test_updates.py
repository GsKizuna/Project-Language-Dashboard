import io
import json
from pathlib import Path

import updates


def test_parse_and_compare_versions():
    assert updates.parse_version("1.2.3") == (1, 2, 3)
    assert updates.parse_version("v2.0.1") == (2, 0, 1)
    assert updates.parse_version("1.2") is None
    assert updates.compare_versions("1.2.0", "1.1.9") == 1
    assert updates.compare_versions("v1.0.0", "1.0.0") == 0
    assert updates.compare_versions("1.0.0", "1.0.1") == -1


class FakeResponse(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        self.close()
        return False


def test_release_check_reports_available_update(tmp_path: Path, monkeypatch):
    version_file = tmp_path / "VERSION"
    version_file.write_text("1.0.0\n", encoding="utf-8")

    release = {
        "tag_name": "v1.1.0",
        "html_url": "https://example.invalid/releases/v1.1.0",
    }

    def fake_urlopen(request, timeout):
        assert timeout == updates.UPDATE_CHECK_TIMEOUT_SECONDS
        return FakeResponse(json.dumps(release).encode("utf-8"))

    monkeypatch.setattr(updates, "urlopen", fake_urlopen)
    monkeypatch.delenv("DASHBOARD_UPDATE_CHECK", raising=False)

    result = updates.check_latest_release(version_file, force=True)

    assert result["state"] == "update_available"
    assert result["current_version"] == "1.0.0"
    assert result["latest_version"] == "1.1.0"
    assert result["update_available"] is True
    assert result["is_latest"] is False


def test_release_check_reports_latest_version(tmp_path: Path, monkeypatch):
    version_file = tmp_path / "VERSION"
    version_file.write_text("1.0.0\n", encoding="utf-8")

    release = {
        "tag_name": "1.0.0",
        "html_url": "https://example.invalid/releases/v1.0.0",
    }

    monkeypatch.setattr(
        updates,
        "urlopen",
        lambda request, timeout: FakeResponse(json.dumps(release).encode("utf-8")),
    )
    monkeypatch.delenv("DASHBOARD_UPDATE_CHECK", raising=False)

    result = updates.check_latest_release(version_file, force=True)

    assert result["state"] == "latest"
    assert result["is_latest"] is True
    assert result["update_available"] is False


def test_release_check_can_be_disabled(tmp_path: Path, monkeypatch):
    version_file = tmp_path / "VERSION"
    version_file.write_text("1.0.0\n", encoding="utf-8")
    monkeypatch.setenv("DASHBOARD_UPDATE_CHECK", "0")

    result = updates.check_latest_release(version_file, force=True)

    assert result["state"] == "disabled"
    assert result["enabled"] is False


def test_force_refresh_bypasses_cached_release_result(tmp_path: Path, monkeypatch):
    version_file = tmp_path / "VERSION"
    version_file.write_text("1.0.0\n", encoding="utf-8")
    monkeypatch.delenv("DASHBOARD_UPDATE_CHECK", raising=False)

    releases = [
        {"tag_name": "v1.0.0", "html_url": "https://example.invalid/releases/v1.0.0"},
        {"tag_name": "v1.1.0", "html_url": "https://example.invalid/releases/v1.1.0"},
    ]
    calls = []

    def fake_urlopen(request, timeout):
        calls.append(request.full_url)
        payload = releases[min(len(calls) - 1, len(releases) - 1)]
        return FakeResponse(json.dumps(payload).encode("utf-8"))

    monkeypatch.setattr(updates, "urlopen", fake_urlopen)

    first = updates.check_latest_release(version_file, force=True)
    cached = updates.check_latest_release(version_file, force=False)
    refreshed = updates.check_latest_release(version_file, force=True)

    assert first["state"] == "latest"
    assert cached["state"] == "latest"
    assert refreshed["state"] == "update_available"
    assert refreshed["latest_version"] == "1.1.0"
    assert len(calls) == 2
