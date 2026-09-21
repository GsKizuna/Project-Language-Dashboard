# Seguridad

**Idiomas:** [Français](./SECURITY.md) · [English](./SECURITY.en.md) · **Español** · [Deutsch](./SECURITY.de.md)

## Despliegue previsto

Project Language Dashboard está diseñado principalmente como una
**herramienta de desarrollo local**.

De forma predeterminada, el servidor sin Docker escucha únicamente en
`127.0.0.1`.

La aplicación no incluye actualmente autenticación ni autorización de usuarios.

No la expongas directamente a Internet.

Si haces que el dashboard sea accesible desde otro dispositivo o red,
protégelo con un reverse proxy correctamente configurado, autenticación, TLS,
reglas de firewall y controles de acceso de red.

## Acceso al sistema de archivos

El dashboard analiza las rutas de proyectos configuradas por el operador.

Los ejemplos de Docker montan los proyectos en modo de solo lectura mediante
`:ro`, lo cual es muy recomendable.

Antes de compartir logs, capturas de pantalla, informes de errores, bases de
datos o archivos de configuración, comprueba que no contengan:

- rutas privadas del sistema;
- nombres de proyectos confidenciales;
- información personal;
- secretos, tokens o credenciales;
- cualquier otra información sensible.

## Reportar un problema de seguridad

Evita publicar detalles sensibles sobre una vulnerabilidad en una issue pública
de GitHub.

Para reportar un problema de seguridad, contacta con el mantenedor mediante:

- GitHub: https://github.com/GsKizuna
- Página de presentación: http://stargate.galactique.free.fr/

Incluye suficiente información para reproducir y comprender el problema,
evitando datos privados innecesarios.

## Comprobación de releases

De forma predeterminada, el dashboard realiza una solicitud HTTPS saliente a `api.github.com` para comparar la versión local con la última release publicada. Esta comprobación no envía rutas ni contenido de los proyectos. El botón **Comprobar** puede ejecutar inmediatamente la misma solicitud omitiendo la caché local de 6 horas. La función puede desactivarse con `DASHBOARD_UPDATE_CHECK=0`.
