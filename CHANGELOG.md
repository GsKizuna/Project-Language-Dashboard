# Changelog

All notable public releases of Project Language Dashboard are documented here.

## 1.0.0 — 2026-09-21

First public GitHub release.

### Added

- Non-blocking GitHub release check that reports whether the local version is current or an update is available.
- Manual update-check button that bypasses the six-hour release cache on demand.
- Fixed footer links so GitHub and presentation links are rendered reliably while keeping branding centralized in the backend.
- Mozilla Public License 2.0 (MPL-2.0).
- Multilingual GitHub documentation in French, English, Spanish and German.
- Multilingual Apache/XAMPP/WAMP and reverse-proxy setup guides.
- Multilingual security policy in French, English, Spanish and German.
- Dynamic GitHub release badge linked to the latest published release.
- Local project discovery with SQLite caching.
- Automatic filesystem monitoring and per-project rescans.
- Language statistics based on recognized file sizes.
- Multilingual interface with external `lang/*.json` files.
- French, English, Spanish and German translations.
- Docker support.
- Windows standalone support with Waitress.
- XAMPP / WAMP / Apache reverse-proxy configuration.
- Windows startup and local-hostname helper scripts.
- Custom Gs++ detection.
- JSON, INI, CFG, GSC and GSCC detection.
- Unreal Engine `.umap` / `.uasset` statistics and heuristic asset typing.
- Persistent Unreal details UI state.
- Translated footer with fixed author, GitHub and presentation-page links.
- Automatic current-year copyright display.
- Fixed author and official links centralized in the backend configuration API.
- Rotating application logs.
- GitHub-ready screenshots and documentation.
- Automated scanner/i18n tests and GitHub Actions workflow.

### Changed

- Removed obsolete legacy footer markup and CSS.
- Removed unused JavaScript and scanner helpers.
- Removed redundant UI rendering and unused watcher state.
- Simplified internal configuration parsing without changing behavior.
