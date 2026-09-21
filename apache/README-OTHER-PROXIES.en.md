# Other reverse proxies

**Documentation:** [Français](./README-OTHER-PROXIES.md) · **English** · [Español](./README-OTHER-PROXIES.es.md) · [Deutsch](./README-OTHER-PROXIES.de.md)

The dashboard can remain available on:

```text
http://127.0.0.1:5050/
```

Any local reverse proxy can then publish the hostname `dashboard` on port 80.
All requests simply need to be forwarded to:

```text
http://127.0.0.1:5050/
```

## nginx example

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

The same principle applies to other reverse proxies: expose
`http://dashboard/` locally and forward requests to the Waitress dashboard on
`127.0.0.1:5050`.
