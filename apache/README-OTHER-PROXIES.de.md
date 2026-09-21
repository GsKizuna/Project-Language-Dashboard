# Andere Reverse Proxys

**Dokumentation:** [Français](./README-OTHER-PROXIES.md) · [English](./README-OTHER-PROXIES.en.md) · [Español](./README-OTHER-PROXIES.es.md) · **Deutsch**

Das Dashboard kann weiterhin unter folgender Adresse laufen:

```text
http://127.0.0.1:5050/
```

Jeder lokale Reverse Proxy kann anschließend den Hostnamen `dashboard` auf
Port 80 bereitstellen. Alle Anfragen müssen lediglich an folgende Adresse
weitergeleitet werden:

```text
http://127.0.0.1:5050/
```

## nginx-Beispiel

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

Dasselbe Prinzip gilt für andere Reverse Proxys: `http://dashboard/` lokal
bereitstellen und die Anfragen an das Waitress-Dashboard auf
`127.0.0.1:5050` weiterleiten.
