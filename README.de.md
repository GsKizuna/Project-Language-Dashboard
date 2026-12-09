<div align="center">

# Project Language Dashboard
### Lokales Dashboard zur Analyse der in deinen Projekten verwendeten Technologien

Ein **lokales, mehrsprachiges und eigenständiges** Dashboard, das Projekte auf mehreren Laufwerken oder in mehreren Ordnern erkennt, bekannte Sprachen und Assets analysiert, Ergebnisse mit SQLite zwischenspeichert und Änderungen im Hintergrund überwacht.

[![GitHub Release](https://img.shields.io/github/v/release/GsKizuna/Project-Language-Dashboard?style=for-the-badge&logo=github&color=7c3aed)](https://github.com/GsKizuna/Project-Language-Dashboard/releases/latest)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-3.x-111827?style=for-the-badge&logo=flask&logoColor=white)](https://flask.palletsprojects.com/)
[![SQLite](https://img.shields.io/badge/Cache-SQLite-0f766e?style=for-the-badge&logo=sqlite&logoColor=white)](https://www.sqlite.org/)
[![Docker](https://img.shields.io/badge/Docker-Compatible-2496ED?style=for-the-badge&logo=docker&logoColor=white)](https://www.docker.com/)
[![Unreal Engine](https://img.shields.io/badge/Unreal%20Engine-Assets-313131?style=for-the-badge&logo=unrealengine&logoColor=white)](https://www.unrealengine.com/)
[![License](https://img.shields.io/badge/License-MPL--2.0-orange?style=for-the-badge)](./LICENSE)

**Dokumentation:** [Français](./README.md) · [English](./README.en.md) · [Español](./README.es.md) · **Deutsch**

</div>

---

## Überblick

**Project Language Dashboard** bietet einen schnellen Überblick über die Technologien in lokalen Projekten.

Jeder Ordner direkt unterhalb jeder konfigurierten Quelle wird als Projekt behandelt. Erkannte Dateien werden analysiert, Prozentwerte anhand ihrer Byte-Größe berechnet, Ergebnisse in SQLite gespeichert und Änderungen lösen nur für das betroffene Projekt eine erneute Analyse aus.

Das Projekt unterstützt **Windows**, **Linux**, **macOS**, **Docker** sowie **XAMPP / WAMP / Apache**.

---

## Screenshots


<p align="center">
  <img src="docs/images/dashboard-projects.png" alt="Project Language Dashboard" width="100%">
</p>


### Hintergrundanalyse

<p align="center">
  <img src="docs/images/dashboard-scan.png" alt="Hintergrundanalyse" width="100%">
</p>

### Unreal-Engine-Details

<p align="center">
  <img src="docs/images/dashboard-unreal-details.png" alt="Unreal-Engine-Details" width="100%">
</p>

---

## Hauptfunktionen

- Automatische Projekterkennung
- Lokaler SQLite-Cache
- Dateiüberwachung mit watchdog
- Erneute Analyse nur des geänderten Projekts
- Suche und Sortierung
- Stabile Farben je Sprache
- Externe Übersetzungen über `lang/*.json`
- Windows-Standalone-Modus mit Waitress
- Automatischer Windows-Start
- XAMPP / WAMP / Apache-Unterstützung
- Docker-Unterstützung mit schreibgeschützten Projekt-Mounts
- Rotierende Logs
- Erkennung von Gs++, JSON, INI, CFG, GSC / GSCC
- Detaillierte Analyse von Unreal-Engine-Assets

---

## Quellen- und Gruppenverwaltung

- **Quellen:** mehrere Laufwerke oder Ordner hinzufügen, bearbeiten, aktivieren, deaktivieren oder entfernen. Beim Speichern startet eine Analyse. Nach Quelle filtern und alle oder einzelne Quellen analysieren. Erreichbare aktive Quellen werden überwacht; nach dem erneuten Anschließen eines Laufwerks eine Analyse starten. Der Cache deaktivierter oder vorübergehend unerreichbarer Quellen bleibt erhalten; deaktivierte Quellen werden nicht angezeigt.
- **Erkennung:** jeder direkte Unterordner ist ein Projekt. Ein von einer Quelle ignorierter Ordner kann als separate Quelle hinzugefügt werden. Pfade identifizieren Projekte, erlauben gleiche Namen auf verschiedenen Laufwerken und vermeiden doppelte Pfade.
- **Gruppen:** unter `/admin` Gruppen erstellen, bearbeiten oder löschen, Hintergrundfarbe und Reihenfolge einstellen oder Gruppen ausblenden. Projekte manuell zuordnen oder mehrere **Namenspräfixe** (keine Pfade) ohne Beachtung der Groß-/Kleinschreibung hinzufügen. Projekte können mehreren Gruppen angehören; Statistiken gelten je Gruppe, der Gesamtzähler zählt jedes Projekt einmal. Nicht zugeordnete Projekte werden separat angezeigt.
- **Upgrade:** Server stoppen, SQLite sichern, Dateien ersetzen und neu starten. Bestehende Stammverzeichnisseinstellungen und Gruppenzuordnungen werden automatisch übernommen. Bei veralteter Browseroberfläche Cache leeren und erneutes Laden erzwingen.
- **Docker:** nur eine über `PROJECTS_ROOT` definierte Quelle; die Quellenkonfiguration in der Oberfläche ist deaktiviert. Die Administration ist kein Authentifizierungssystem: Dienst nicht ohne externen Schutz in nicht vertrauenswürdigen Netzwerken veröffentlichen.

---

## Projektanpassung und Ausschlüsse

Wählen Sie unter `/admin` ein Projekt aus, um Anzeigenamen und Beschreibung zu bearbeiten oder den ursprünglichen Namen wiederherzustellen. Physische Ordner bleiben unverändert. Banner und Symbol können unabhängig hochgeladen, in der Vorschau angezeigt, gespeichert oder entfernt werden (PNG, JPEG oder WebP, maximal 5 MiB pro Bild). Bilder werden in WebP konvertiert und zusammen mit Metadaten unabhängig von Scans in SQLite gespeichert. Die Migration erfolgt automatisch; sichern Sie die Datenbank vor dem Update.

Der Abschnitt `scanner` in `dashboard-config.json` enthält `root_ignored_prefixes`, `root_ignored_names` und `ignored_dir_names`. Allgemeine Ordnerausschlüsse gelten auch auf der obersten Ebene jeder Quelle. Benutzerdefinierte Listen ersetzen die jeweiligen Standardwerte; ergänzen Sie `.vs`, um Visual-Studio-Ordner auszuschließen. Erkannte Erweiterungen und Dateinamen bleiben im Scanner definiert.

Installieren Sie nach einem Windows-Update die Abhängigkeiten in der bestehenden virtuellen Umgebung mit `.\.venv\Scripts\python.exe -m pip install -r requirements.txt` und starten Sie den Dienst neu. Pillow wird für Bilder benötigt.

## Betriebsarten

| Modus | Typische Adresse |
|---|---|
| Windows standalone | `http://127.0.0.1:5050/` |
| Windows Port 80 | `http://dashboard/` |
| XAMPP / WAMP / Apache | `http://dashboard/` |
| Docker | `http://localhost:5050/` |
| Linux / macOS | `http://127.0.0.1:5050/` |

---

## Schnellstart — Windows

Voraussetzung: **Python 3.10+**

```bat
py -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
run-dashboard-5050.bat
```

Öffnen:

```text
http://127.0.0.1:5050/
```

Beim ersten Start **Quellen konfigurieren** wählen und Laufwerke oder Ordner mit den direkten Projektordnern hinzufügen.

---

## Lokale Adresse `http://dashboard/`

Als Administrator ausführen:

```bat
install-hostname.bat
```

Wenn Port 80 frei ist:

```bat
run-dashboard-http80.bat
```

Wenn Apache/XAMPP/WAMP Port 80 bereits verwendet, Waitress auf `127.0.0.1:5050` belassen und den bereitgestellten Reverse Proxy verwenden:

```text
apache/dashboard-vhost.conf
```

---


### Apache / XAMPP / WAMP-Dokumentation

- [`apache/README-XAMPP-WAMP.de.md`](apache/README-XAMPP-WAMP.de.md)
- [`apache/README-OTHER-PROXIES.de.md`](apache/README-OTHER-PROXIES.de.md)

## Automatischer Windows-Start

```bat
install-startup.bat
```

Geplante Aufgabe entfernen:

```bat
uninstall-startup.bat
```

---

## Docker

Standardkonfiguration:

```yaml
volumes:
  - ./projects:/projects:ro
  - ./data:/data
```

Windows-Beispiel für das gesamte Laufwerk `D:`:

```yaml
volumes:
  - "D:/:/projects:ro"
  - ./data:/data
```

Starten:

```bash
docker compose up -d --build
```

Danach `http://localhost:5050/` öffnen.

---

## Sprach- und Formaterkennung

Neben vielen gängigen Programmiersprachen werden zusätzlich erkannt:

| Erweiterungen | Kategorie |
|---|---|
| `.json` | JSON |
| `.ini` | INI |
| `.cfg` | CFG |
| `.gsc`, `.gscc` | GSC |
| `.HGs++`, `.HGsPP`, `.HeaderGsPlusPlus`, `.Gs++`, `.GsPP`, `.GsPlusPlus` | Gs++ |
| `.umap`, `.uasset` | Unreal Engine Assets |

Die Erkennung der Erweiterungen ist nicht von Groß-/Kleinschreibung abhängig.

---

## Unreal Engine

Die Analyse kombiniert interne Signaturen, Klassennamen, Namenskonventionen wie `BP_`, `WBP_`, `MI_`, `T_`, `SM_` und `SK_`, Ordnerstrukturen sowie begrenzte Binäranalyse.

Nicht zuverlässig klassifizierbare Assets bleiben als `Generic Unreal Asset` sichtbar.

> Dies ist kein vollständiger UE4/UE5-Deserializer und Unreal Engine muss nicht installiert sein.

---

## Übersetzungen der Benutzeroberfläche

Die Übersetzungen befinden sich außerhalb des Hauptcodes in:

```text
lang/
```

Enthaltene Sprachen: Français, English, Español und Deutsch.

Für eine neue Sprache kann eine vorhandene Datei kopiert und `meta` sowie `strings` angepasst werden.

---

## Mehrsprachige GitHub-Dokumentation

```text
README.md       → Français
README.en.md    → English
README.es.md    → Español
README.de.md    → Deutsch
```

---

## Lizenz

Project Language Dashboard ist **Open-Source-Software** unter der **Mozilla Public License 2.0 (MPL-2.0)**.

MPL-2.0 verwendet Copyleft auf Dateiebene: verteilte Änderungen an abgedeckten Dateien bleiben unter MPL-2.0, während ein größeres Werk separate Dateien unter anderen Bedingungen enthalten kann, sofern die Lizenzanforderungen eingehalten werden.

Siehe [`LICENSE`](./LICENSE).

---

## Update-Prüfung

Nach dem Laden der Oberfläche prüft das Dashboard über die GitHub-Releases-API die neueste veröffentlichte Release von `GsKizuna/Project-Language-Dashboard`. Im Kopfbereich wird angezeigt, ob die lokale Version aktuell ist, ein Update verfügbar ist oder die Prüfung nicht möglich ist.

Die Prüfung ist **nicht blockierend**: Netzwerk- oder GitHub-Fehler verhindern niemals den Start des Dashboards. Erfolgreiche Ergebnisse werden 6 Stunden zwischengespeichert. Die Schaltfläche **Prüfen** neben der Versionsanzeige erzwingt sofort eine neue Anfrage und umgeht diesen Cache. Diese ausgehende Anfrage kann deaktiviert werden mit:

```text
DASHBOARD_UPDATE_CHECK=0
```

---

## Sicherheit

Das Dashboard ist hauptsächlich für die lokale Nutzung gedacht und besitzt derzeit keine Authentifizierungsschicht.

Nicht ohne geeignete Schutzmaßnahmen direkt im Internet bereitstellen.

Siehe [`SECURITY.de.md`](./SECURITY.de.md).

---

## Mitwirken

Beiträge sind unter MPL-2.0 willkommen.

Siehe [`CONTRIBUTING.md`](./CONTRIBUTING.md).

---

## Links

- **GitHub:** [GsKizuna](https://github.com/GsKizuna)
- **Präsentationsseite:** [stargate.galactique.free.fr](http://stargate.galactique.free.fr/)
- **Changelog:** [`CHANGELOG.md`](./CHANGELOG.md)
- **Lizenz:** [`LICENSE`](./LICENSE)

---

<div align="center">

**Project Language Dashboard**  
**Version 1.1.0**

Copyright © Damien James Ramon · **MPL-2.0**

[GitHub](https://github.com/GsKizuna) · [Präsentationsseite](http://stargate.galactique.free.fr/)

</div>
