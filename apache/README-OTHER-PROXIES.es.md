# Otros reverse proxies

**Documentación:** [Français](./README-OTHER-PROXIES.md) · [English](./README-OTHER-PROXIES.en.md) · **Español** · [Deutsch](./README-OTHER-PROXIES.de.md)

El dashboard puede seguir disponible en:

```text
http://127.0.0.1:5050/
```

Cualquier reverse proxy local puede publicar el nombre `dashboard` en el
puerto 80. Solo es necesario reenviar todas las solicitudes hacia:

```text
http://127.0.0.1:5050/
```

## Ejemplo con nginx

```nginx
server {
    listen 80;
    server_name dashboard;

    location / {
        proxy_pass http://127.0.0.1:5050;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

El mismo principio se aplica a otros reverse proxies: publicar
`http://dashboard/` localmente y reenviar las solicitudes al dashboard
Waitress en `127.0.0.1:5050`.
