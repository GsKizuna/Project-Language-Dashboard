# XAMPP / WAMP / Apache

**Documentation:** [Français](./README-XAMPP-WAMP.md) · **English** · [Español](./README-XAMPP-WAMP.es.md) · [Deutsch](./README-XAMPP-WAMP.de.md)

The request flow is:

```text
http://dashboard/
        -> Apache port 80
        -> http://127.0.0.1:5050/
        -> Waitress
        -> Flask
```

## 1. Local hostname

Run `install-hostname.bat` by double-clicking it. The script requests
administrator privileges and adds:

```text
127.0.0.1 dashboard
```

to the Windows `hosts` file.

## 2. Apache modules

In `httpd.conf`, make sure these lines are not commented out:

```apache
LoadModule proxy_module modules/mod_proxy.so
LoadModule proxy_http_module modules/mod_proxy_http.so
```

## 3. VirtualHost

The provided configuration file is:

```text
apache/dashboard-vhost.conf
```

### XAMPP

Copy its VirtualHost block into:

```text
C:\xampp\apache\conf\extra\httpd-vhosts.conf
```

and make sure `httpd.conf` contains:

```apache
Include conf/extra/httpd-vhosts.conf
```

### WAMP

Add the same block to the `httpd-vhosts.conf` file used by the active Apache
version, or use WAMP's VirtualHost interface.

## 4. Dashboard

Run:

```bat
run-dashboard-5050.bat
```

or execute:

```bat
install-startup.bat
```

and choose **mode 1**.

Restart Apache. The final address is:

```text
http://dashboard/
```

> With XAMPP/WAMP, do not run the dashboard directly on port 80 because that
> port is already used by Apache.
