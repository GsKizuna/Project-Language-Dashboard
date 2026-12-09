# Changelog

All notable public releases of Project Language Dashboard are documented here.

## 1.1.0 — 2026-12-09

### Added

- Per-project display names and descriptions, editable in the local administration, with original-name restoration.
- Optional project banners and icons with independent upload, preview, replacement and removal.
- Image normalization to WebP using Pillow, with a 5 MiB upload limit per image.
- Persistent project metadata and media in SQLite with automatic schema migration.
- Configurable scanner exclusions in `dashboard-config.json` for root prefixes, root names and general directory names.
- Search by customized project name or description.

### Changed

- Harmonized the project administration controls with the existing purple theme.
- General directory exclusions now also apply to project discovery at each source root, with shared scanner/watcher rules.
- Existing groups, multiple sources and physical project paths remain supported.
- Updated version markers and browser asset cache keys to 1.1.0.
- Pillow is required in the application's Python environment for image processing.

### Validation

- Manual full scan of 115 projects: the customized name, description, banner and icon of World of Aléone were retained (user-reported).
- Full automated integration coverage of the final combined release has not been established.

## 1.0.1 — 2026-12-09

### Added

- Local group administration at `/admin`: create, edit, delete, reorder and hide groups, with customizable category backgrounds.
- Manual group membership and multiple case-insensitive project-name prefixes per group.
- Multiple group memberships per project, collapsible groups, independent aggregate statistics and an unclassified section.
- Multiple filesystem sources outside Docker: add, edit, enable, disable and remove drives or folders, filter by source, and scan globally or individually.
- Monitoring for accessible enabled sources and retained cache for disabled or temporarily inaccessible sources.
- Automatic compatibility with the previous root setting and SQLite migrations for group membership and project identity.
- Regression tests for groups, group rendering and source database migrations.

### Changed

- Project identity uses unique paths rather than unique names, allowing identically named projects on separate drives.
- Group membership supports multiple groups while the global project count remains unique.
- Corrected locale path examples and improved group indicators, checkbox alignment and color input sizing.
- Added asset URL version parameters to reduce stale browser resources.
- Updated French, English, Spanish and German documentation for source and group management.

### Limitations

- Docker retains a single source via `PROJECTS_ROOT`.
- Reconnected drives may require a rescan to restore monitoring.
- The local administration page does not provide user authentication.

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
