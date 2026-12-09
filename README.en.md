<div align="center">

# Project Language Dashboard
### Local dashboard for analyzing the technologies used across your projects

A **local, multilingual and self-contained** dashboard that discovers projects on a drive or directory, analyzes recognized languages and assets, caches results with SQLite, and watches changes in the background.

[![GitHub Release](https://img.shields.io/github/v/release/GsKizuna/Project-Language-Dashboard?style=for-the-badge&logo=github&color=7c3aed)](https://github.com/GsKizuna/Project-Language-Dashboard/releases/latest)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-3.x-111827?style=for-the-badge&logo=flask&logoColor=white)](https://flask.palletsprojects.com/)
[![SQLite](https://img.shields.io/badge/Cache-SQLite-0f766e?style=for-the-badge&logo=sqlite&logoColor=white)](https://www.sqlite.org/)
[![Docker](https://img.shields.io/badge/Docker-Compatible-2496ED?style=for-the-badge&logo=docker&logoColor=white)](https://www.docker.com/)
[![Unreal Engine](https://img.shields.io/badge/Unreal%20Engine-Assets-313131?style=for-the-badge&logo=unrealengine&logoColor=white)](https://www.unrealengine.com/)
[![License](https://img.shields.io/badge/License-MPL--2.0-orange?style=for-the-badge)](./LICENSE)

**Documentation:** [Français](./README.md) · **English** · [Español](./README.es.md) · [Deutsch](./README.de.md)

</div>

---

## Overview

**Project Language Dashboard** provides a quick overview of the technologies used across local projects.

Each first-level directory under each configured source is treated as a project. Recognized files are analyzed, percentages are computed from their byte sizes, results are cached in SQLite, and filesystem changes trigger project-level rescans.

The project supports **Windows**, **Linux**, **macOS**, **Docker**, and **XAMPP / WAMP / Apache** reverse-proxy setups.

---

## Screenshots


<p align="center">
  <img src="docs/images/dashboard-projects.png" alt="Project Language Dashboard" width="100%">
</p>


### Background scan

<p align="center">
  <img src="docs/images/dashboard-scan.png" alt="Background scan" width="100%">
</p>

### Unreal Engine details

<p align="center">
  <img src="docs/images/dashboard-unreal-details.png" alt="Unreal Engine details" width="100%">
</p>

---

## Key features

- Automatic project discovery
- Local SQLite cache
- Filesystem monitoring with watchdog
- Project-level rescans
- Search and sorting
- Stable per-language colors
- External translations through `lang/*.json`
- Windows standalone mode with Waitress
- Windows background startup
- XAMPP / WAMP / Apache support
- Docker support with read-only project mounts
- Rotating logs
- Gs++, JSON, INI, CFG, GSC / GSCC detection
- Detailed Unreal Engine asset analysis

---

## Source and group management

- **Sources:** add, edit, enable, disable or remove multiple drives or folders. Saving triggers a scan. Filter projects by source and run a global or individual scan. Accessible enabled sources are monitored; rescan after reconnecting a drive. Disabled or temporarily unavailable source caches are retained; disabled sources are not displayed.
- **Discovery:** each direct child directory is a project. A folder ignored by one source can be added as a separate source. Paths identify projects, allowing identical names on different drives and avoiding duplicate paths.
- **Groups:** open `/admin` to create, edit or delete groups, set background colors and display order, or hide groups. Assign projects manually or add multiple case-insensitive **name** prefixes (not paths). Projects may belong to multiple groups; statistics are computed per group and the global count counts each project once. Unclassified projects are displayed separately.
- **Upgrade:** stop the server, back up SQLite, replace files and restart. Existing root configuration and group assignments are carried forward automatically. If the browser retains an old interface, clear its cache and hard reload.
- **Docker:** a single source configured through `PROJECTS_ROOT` remains supported; source configuration is disabled in the UI. The administration page is not an authentication system: do not expose the service to untrusted networks without external protection.

---

## Project customization and exclusions

In `/admin`, select a project to edit its display name and description or restore its original name. Physical folders are not renamed. Upload, preview, save or remove a banner and icon independently (PNG, JPEG or WebP, up to 5 MiB per image). Media is converted to WebP and stored in SQLite with metadata, independently of scans. Migration is automatic; back up the database before updating.

The `scanner` section of `dashboard-config.json` contains `root_ignored_prefixes`, `root_ignored_names` and `ignored_dir_names`. General directory exclusions also apply at each source root. Custom lists replace their respective defaults; add `.vs` to exclude Visual Studio folders. Recognized extensions and filenames remain defined in the scanner.

After a Windows update, install dependencies in the existing virtual environment using `.\.venv\Scripts\python.exe -m pip install -r requirements.txt`, then restart the service. Pillow is required for media.

## Running modes

| Mode | Typical address |
|---|---|
| Windows standalone | `http://127.0.0.1:5050/` |
| Windows port 80 | `http://dashboard/` |
| XAMPP / WAMP / Apache | `http://dashboard/` |
| Docker | `http://localhost:5050/` |
| Linux / macOS | `http://127.0.0.1:5050/` |

---

## Quick start — Windows

Requirement: **Python 3.10+**

```bat
py -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
run-dashboard-5050.bat
```

Open:

```text
http://127.0.0.1:5050/
```

On first use, click **Configure sources** and add drives or folders directly containing your projects.

---

## Local address `http://dashboard/`

Run as administrator:

```bat
install-hostname.bat
```

If port 80 is free:

```bat
run-dashboard-http80.bat
```

Otherwise, keep Waitress on `127.0.0.1:5050` and use the provided Apache reverse proxy:

```text
apache/dashboard-vhost.conf
```

Documentation:

- [`apache/README-XAMPP-WAMP.en.md`](apache/README-XAMPP-WAMP.en.md)
- [`apache/README-OTHER-PROXIES.en.md`](apache/README-OTHER-PROXIES.en.md)

---

## Automatic Windows startup

```bat
install-startup.bat
```

The installer offers port `5050` for Apache/XAMPP/WAMP or port `80` for standalone mode.

Remove the scheduled task with:

```bat
uninstall-startup.bat
```

---

## Docker

Default configuration:

```yaml
volumes:
  - ./projects:/projects:ro
  - ./data:/data
```

Windows example for the entire `D:` drive:

```yaml
volumes:
  - "D:/:/projects:ro"
  - ./data:/data
```

Start:

```bash
docker compose up -d --build
```

Open `http://localhost:5050/`.

Inside Docker, `/projects` is controlled by `PROJECTS_ROOT`, and the source-configuration button is hidden.

---

## Language and format detection

The scanner recognizes many common technologies including Python, JavaScript, TypeScript, PHP, C/C++, C#, Java, Kotlin, Go, Rust, Ruby, Swift, Dart, Lua, Shell, PowerShell, SQL, HTML, CSS, XML and more.

Additional formats:

| Extensions | Category |
|---|---|
| `.json` | JSON |
| `.ini` | INI |
| `.cfg` | CFG |
| `.gsc`, `.gscc` | GSC |
| `.HGs++`, `.HGsPP`, `.HeaderGsPlusPlus`, `.Gs++`, `.GsPP`, `.GsPlusPlus` | Gs++ |
| `.umap`, `.uasset` | Unreal Engine Assets |

Extension matching is case-insensitive.

---

## Unreal Engine

Asset analysis combines:

1. package signatures and class names;
2. naming conventions such as `BP_`, `WBP_`, `MI_`, `T_`, `SM_`, `SK_`;
3. directory organization;
4. bounded binary inspection for unresolved assets.

Detected families include Map, Blueprint, Material, Texture, Static Mesh, Skeletal Mesh, Animation, Niagara, Audio, Data Asset and Level Sequence.

Assets that cannot be classified reliably remain `Generic Unreal Asset`.

> This is not a full UE4/UE5 package deserializer and does not require Unreal Engine to be installed.

---

## Interface translations

Application translations live in:

```text
lang/
```

Bundled languages: Français, English, Español and Deutsch.

To add another language, copy an existing file, edit `meta` and `strings`, then reload the dashboard. The language is automatically added to the selector.

---

## Multilingual GitHub documentation

The repository also includes:

```text
README.md       → Français
README.en.md    → English
README.es.md    → Español
README.de.md    → Deutsch
```

---

## License

Project Language Dashboard is **open-source software** licensed under the **Mozilla Public License 2.0 (MPL-2.0)**.

MPL-2.0 uses file-level copyleft: distributed modifications to covered files remain under MPL-2.0, while a larger work may contain separate files under other terms, subject to the license requirements.

See [`LICENSE`](./LICENSE) for the complete text.

---

## Update checking

After the interface loads, the dashboard checks the latest published release of `GsKizuna/Project-Language-Dashboard` through the GitHub Releases API. The header shows whether the local version is current, an update is available, or the check is unavailable.

The check is **non-blocking**: network or GitHub failures never prevent the dashboard from starting. Successful results are cached for 6 hours. The **Check** button next to the version forces an immediate new request and bypasses that cache. To disable this outbound request:

```text
DASHBOARD_UPDATE_CHECK=0
```

---

## Security

The dashboard is primarily designed for local use and currently has no authentication layer.

Do not expose it directly to the public Internet without appropriate protections.

See [`SECURITY.en.md`](./SECURITY.en.md).

---

## Contributing

Contributions are welcome under MPL-2.0.

See [`CONTRIBUTING.md`](./CONTRIBUTING.md).

---

## Links

- **GitHub:** [GsKizuna](https://github.com/GsKizuna)
- **Presentation page:** [stargate.galactique.free.fr](http://stargate.galactique.free.fr/)
- **Changelog:** [`CHANGELOG.md`](./CHANGELOG.md)
- **License:** [`LICENSE`](./LICENSE)

---

<div align="center">

**Project Language Dashboard**  
**Version 1.1.0**

Copyright © Damien James Ramon · **MPL-2.0**

[GitHub](https://github.com/GsKizuna) · [Presentation page](http://stargate.galactique.free.fr/)

</div>
