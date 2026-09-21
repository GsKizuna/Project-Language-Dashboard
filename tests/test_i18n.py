import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
LANG_DIR = ROOT / "lang"


def load_language(code: str) -> dict:
    return json.loads((LANG_DIR / f"{code}.json").read_text(encoding="utf-8"))


def test_bundled_languages_have_valid_metadata_and_strings():
    for code in ("fr", "en", "es", "de"):
        data = load_language(code)

        assert data["meta"]["code"] == code
        assert data["meta"]["native_name"]
        assert data["meta"]["direction"] in {"ltr", "rtl"}
        assert isinstance(data["strings"], dict)
        assert data["strings"]["title"] == "Project Language Dashboard"


def test_bundled_languages_include_footer_strings():
    required = {
        "footerCopyright",
        "footerPoweredBy",
        "footerGithub",
        "footerPresentation",
        "versionChecking",
        "versionLatest",
        "versionUpdateAvailable",
        "versionAhead",
        "versionUnavailable",
        "versionDisabled",
        "versionOpenRelease",
        "versionRefreshButton",
        "versionRefreshRunning",
        "versionRefreshTitle",
        "versionRefreshDisabled",
    }

    for code in ("fr", "en", "es", "de"):
        strings = load_language(code)["strings"]
        assert required <= set(strings)


def test_dashboard_footer_configuration():
    config = json.loads(
        (ROOT / "dashboard-config.json").read_text(encoding="utf-8")
    )
    footer = config["footer"]

    # Branding and year are intentionally not user-configurable.
    assert set(footer) == {"mode"}
    assert footer["mode"] in {"copyright", "powered_by"}


def test_fixed_branding_and_automatic_year_are_in_backend_source():
    app_source = (ROOT / "app.py").read_text(encoding="utf-8")

    assert 'BRANDING_AUTHOR = "Damien James Ramon"' in app_source
    assert 'BRANDING_PROFILE_URL = "https://github.com/GsKizuna"' in app_source
    assert (
        'BRANDING_PRESENTATION_URL = "http://stargate.galactique.free.fr/"'
        in app_source
    )
    assert "year = datetime.now().year" in app_source


def test_footer_copyright_mentions_mpl():
    for code in ("fr", "en", "es", "de"):
        data = load_language(code)
        assert "MPL-2.0" in data["strings"]["footerCopyright"]


def test_branding_is_centralized_in_backend_runtime_code():
    branding_values = (
        "Damien James Ramon",
        "https://github.com/GsKizuna",
        "http://stargate.galactique.free.fr/",
    )

    app_source = (ROOT / "app.py").read_text(encoding="utf-8")
    frontend_source = (ROOT / "static" / "app.js").read_text(encoding="utf-8")
    template_source = (ROOT / "templates" / "index.html").read_text(encoding="utf-8")

    for value in branding_values:
        assert app_source.count(value) == 1
        assert value not in frontend_source
        assert value not in template_source


def test_footer_links_are_injected_from_backend_config():
    app_source = (ROOT / "app.py").read_text(encoding="utf-8")
    frontend_source = (ROOT / "static" / "app.js").read_text(encoding="utf-8")
    template_source = (ROOT / "templates" / "index.html").read_text(encoding="utf-8")

    assert 'footer=dashboard_public_config()["footer"]' in app_source
    assert 'href="{{ footer.profile_url }}"' in template_source
    assert 'href="{{ footer.presentation_url }}"' in template_source

    # The official values stay centralized in app.py only.
    assert "https://github.com/GsKizuna" not in frontend_source
    assert "http://stargate.galactique.free.fr/" not in frontend_source
    assert "https://github.com/GsKizuna" not in template_source
    assert "http://stargate.galactique.free.fr/" not in template_source

    # The frontend can reuse the server-rendered href if /api/config fails.
    assert 'footer.profile_url || els.footerGithubLink?.getAttribute("href")' in frontend_source
    assert (
        'footer.presentation_url || els.footerPresentationLink?.getAttribute("href")'
        in frontend_source
    )


def test_manual_update_check_is_wired_to_force_cache_refresh():
    app_source = (ROOT / "app.py").read_text(encoding="utf-8")
    frontend_source = (ROOT / "static" / "app.js").read_text(encoding="utf-8")
    template_source = (ROOT / "templates" / "index.html").read_text(encoding="utf-8")

    assert 'request.args.get("force", "")' in app_source
    assert 'check_latest_release(VERSION_PATH, force=force)' in app_source
    assert 'id="updateCheckBtn"' in template_source
    assert '"/api/version?force=1"' in frontend_source
    assert 'checkForUpdates({ force: true })' in frontend_source
