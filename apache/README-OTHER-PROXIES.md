# Autres reverse proxies

**Documentation :** **Français** · [English](./README-OTHER-PROXIES.en.md) · [Español](./README-OTHER-PROXIES.es.md) · [Deutsch](./README-OTHER-PROXIES.de.md)

Le dashboard peut rester sur :

```text
http://127.0.0.1:5050/
```

N'importe quel reverse proxy local peut ensuite publier le nom `dashboard` sur
le port 80. Il suffit de transmettre toutes les requêtes vers :

```text
http://127.0.0.1:5050/
```

## Exemple nginx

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

Le principe reste identique avec un autre reverse proxy : exposer
`http://dashboard/` localement et transmettre les requêtes au dashboard
Waitress sur `127.0.0.1:5050`.
