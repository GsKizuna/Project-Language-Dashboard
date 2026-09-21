# Security

**Languages:** [Français](./SECURITY.md) · **English** · [Español](./SECURITY.es.md) · [Deutsch](./SECURITY.de.md)

## Intended deployment

Project Language Dashboard is designed primarily as a **local development tool**.
By default, the non-Docker server binds only to `127.0.0.1`.

The application does not currently provide user authentication or authorization.

Do not expose it directly to the public Internet.

If you make the dashboard reachable from another device or network, protect it
with a properly configured reverse proxy, authentication, TLS, firewall rules,
and network access controls.

## Filesystem access

The dashboard scans project paths configured by the operator.

Docker examples mount project data read-only with `:ro`, which is strongly
recommended.

Before sharing logs, screenshots, bug reports, databases, or configuration
files, check that they do not contain:

- private filesystem paths;
- confidential project names;
- personal information;
- secrets, tokens, or credentials;
- any other sensitive information.

## Reporting a security issue

Please avoid publishing sensitive vulnerability details in a public GitHub
issue.

To report a security issue, contact the maintainer through:

- GitHub: https://github.com/GsKizuna
- Presentation page: http://stargate.galactique.free.fr/

Please provide enough information to reproduce and understand the issue while
avoiding unnecessary private data.

## Release checking

By default, the dashboard makes an outbound HTTPS request to `api.github.com` to compare the local version with the latest published release. This check does not send project paths or project contents. The **Check** button can trigger the same request immediately while bypassing the six-hour local cache. The feature can be disabled with `DASHBOARD_UPDATE_CHECK=0`.
