# Sicherheit

**Sprachen:** [Français](./SECURITY.md) · [English](./SECURITY.en.md) · [Español](./SECURITY.es.md) · **Deutsch**

## Vorgesehener Einsatz

Project Language Dashboard ist hauptsächlich als **lokales Entwicklungswerkzeug**
gedacht.

Standardmäßig lauscht der Server außerhalb von Docker nur auf `127.0.0.1`.

Die Anwendung bietet derzeit keine Benutzeranmeldung oder Autorisierung.

Stelle sie nicht direkt im öffentlichen Internet bereit.

Wenn das Dashboard von einem anderen Gerät oder Netzwerk erreichbar sein soll,
schütze es mit einem korrekt konfigurierten Reverse Proxy, Authentifizierung,
TLS, Firewall-Regeln und Netzwerkzugriffskontrollen.

## Dateisystemzugriff

Das Dashboard analysiert die vom Betreiber konfigurierten Projektpfade.

Die Docker-Beispiele binden Projektdaten mit `:ro` schreibgeschützt ein. Dies
wird dringend empfohlen.

Bevor Logs, Screenshots, Fehlerberichte, Datenbanken oder
Konfigurationsdateien geteilt werden, sollte geprüft werden, ob sie enthalten:

- private Dateisystempfade;
- vertrauliche Projektnamen;
- personenbezogene Informationen;
- Geheimnisse, Tokens oder Zugangsdaten;
- andere sensible Informationen.

## Sicherheitsproblem melden

Veröffentliche sensible Details zu einer Schwachstelle möglichst nicht in
einem öffentlichen GitHub-Issue.

Ein Sicherheitsproblem kann dem Maintainer über folgende Wege gemeldet werden:

- GitHub: https://github.com/GsKizuna
- Präsentationsseite: http://stargate.galactique.free.fr/

Bitte stelle genügend Informationen zur Verfügung, um das Problem
nachvollziehen und reproduzieren zu können, ohne unnötige private Daten
mitzusenden.

## Release-Prüfung

Standardmäßig führt das Dashboard eine ausgehende HTTPS-Anfrage an `api.github.com` aus, um die lokale Version mit der neuesten veröffentlichten Release zu vergleichen. Dabei werden weder Projektpfade noch Projektinhalte übertragen. Die Schaltfläche **Prüfen** kann dieselbe Anfrage sofort auslösen und dabei den lokalen 6-Stunden-Cache umgehen. Die Funktion kann mit `DASHBOARD_UPDATE_CHECK=0` deaktiviert werden.
