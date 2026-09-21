# XAMPP / WAMP / Apache

**Documentation :** **Français** · [English](./README-XAMPP-WAMP.en.md) · [Español](./README-XAMPP-WAMP.es.md) · [Deutsch](./README-XAMPP-WAMP.de.md)

Le principe est :

```text
http://dashboard/
        -> Apache port 80
        -> http://127.0.0.1:5050/
        -> Waitress
        -> Flask
```

## 1. Nom local

Lancer `install-hostname.bat` en double-cliquant dessus. Le script demande
l'élévation administrateur et ajoute :

```text
127.0.0.1 dashboard
```

au fichier Windows `hosts`.

## 2. Modules Apache

Dans `httpd.conf`, vérifier que ces lignes ne sont pas commentées :

```apache
LoadModule proxy_module modules/mod_proxy.so
LoadModule proxy_http_module modules/mod_proxy_http.so
```

## 3. VirtualHost

Le fichier fourni est :

```text
apache/dashboard-vhost.conf
```

### XAMPP

Copier son bloc dans :

```text
C:\xampp\apache\conf\extra\httpd-vhosts.conf
```

et vérifier que `httpd.conf` contient :

```apache
Include conf/extra/httpd-vhosts.conf
```

### WAMP

Ajouter le même bloc dans le fichier `httpd-vhosts.conf` de la version Apache
active, ou passer par l'interface VirtualHost de WAMP.

## 4. Dashboard

Lancer :

```bat
run-dashboard-5050.bat
```

ou exécuter :

```bat
install-startup.bat
```

puis choisir le **mode 1**.

Redémarrer Apache. L'adresse finale est alors :

```text
http://dashboard/
```

> En mode XAMPP/WAMP, ne pas lancer le dashboard directement sur le port 80 :
> ce port appartient déjà à Apache.
