# XAMPP / WAMP / Apache

**Dokumentation:** [Français](./README-XAMPP-WAMP.md) · [English](./README-XAMPP-WAMP.en.md) · [Español](./README-XAMPP-WAMP.es.md) · **Deutsch**

Der Ablauf ist:

```text
http://dashboard/
        -> Apache Port 80
        -> http://127.0.0.1:5050/
        -> Waitress
        -> Flask
```

## 1. Lokaler Hostname

`install-hostname.bat` per Doppelklick starten. Das Skript fordert
Administratorrechte an und fügt:

```text
127.0.0.1 dashboard
```

zur Windows-Datei `hosts` hinzu.

## 2. Apache-Module

In `httpd.conf` sicherstellen, dass diese Zeilen nicht auskommentiert sind:

```apache
LoadModule proxy_module modules/mod_proxy.so
LoadModule proxy_http_module modules/mod_proxy_http.so
```

## 3. VirtualHost

Die mitgelieferte Konfigurationsdatei ist:

```text
apache/dashboard-vhost.conf
```

### XAMPP

Den VirtualHost-Block nach:

```text
C:\xampp\apache\conf\extra\httpd-vhosts.conf
```

kopieren und sicherstellen, dass `httpd.conf` Folgendes enthält:

```apache
Include conf/extra/httpd-vhosts.conf
```

### WAMP

Denselben Block in die `httpd-vhosts.conf` der aktiven Apache-Version
einfügen oder die VirtualHost-Oberfläche von WAMP verwenden.

## 4. Dashboard

Starten:

```bat
run-dashboard-5050.bat
```

oder:

```bat
install-startup.bat
```

ausführen und **Modus 1** wählen.

Apache neu starten. Die endgültige Adresse lautet:

```text
http://dashboard/
```

> Mit XAMPP/WAMP darf das Dashboard nicht direkt auf Port 80 gestartet werden,
> da dieser Port bereits von Apache verwendet wird.
