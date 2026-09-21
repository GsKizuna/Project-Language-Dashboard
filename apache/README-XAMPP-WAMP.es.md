# XAMPP / WAMP / Apache

**Documentación:** [Français](./README-XAMPP-WAMP.md) · [English](./README-XAMPP-WAMP.en.md) · **Español** · [Deutsch](./README-XAMPP-WAMP.de.md)

El flujo es:

```text
http://dashboard/
        -> Apache puerto 80
        -> http://127.0.0.1:5050/
        -> Waitress
        -> Flask
```

## 1. Nombre local

Ejecuta `install-hostname.bat` haciendo doble clic. El script solicita
privilegios de administrador y añade:

```text
127.0.0.1 dashboard
```

al archivo `hosts` de Windows.

## 2. Módulos de Apache

En `httpd.conf`, comprueba que estas líneas no estén comentadas:

```apache
LoadModule proxy_module modules/mod_proxy.so
LoadModule proxy_http_module modules/mod_proxy_http.so
```

## 3. VirtualHost

El archivo de configuración incluido es:

```text
apache/dashboard-vhost.conf
```

### XAMPP

Copia su bloque VirtualHost en:

```text
C:\xampp\apache\conf\extra\httpd-vhosts.conf
```

y comprueba que `httpd.conf` contenga:

```apache
Include conf/extra/httpd-vhosts.conf
```

### WAMP

Añade el mismo bloque al archivo `httpd-vhosts.conf` utilizado por la versión
activa de Apache, o utiliza la interfaz VirtualHost de WAMP.

## 4. Dashboard

Ejecuta:

```bat
run-dashboard-5050.bat
```

o:

```bat
install-startup.bat
```

y selecciona el **modo 1**.

Reinicia Apache. La dirección final será:

```text
http://dashboard/
```

> Con XAMPP/WAMP, no ejecutes el dashboard directamente en el puerto 80 porque
> ese puerto ya pertenece a Apache.
