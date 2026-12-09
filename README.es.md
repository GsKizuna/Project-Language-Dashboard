<div align="center">

# Project Language Dashboard
### Panel local para analizar las tecnologías utilizadas en tus proyectos

Un dashboard **local, multilingüe y autónomo** que detecta proyectos en un disco o carpeta, analiza lenguajes y assets reconocidos, guarda los resultados con SQLite y supervisa los cambios en segundo plano.

[![GitHub Release](https://img.shields.io/github/v/release/GsKizuna/Project-Language-Dashboard?style=for-the-badge&logo=github&color=7c3aed)](https://github.com/GsKizuna/Project-Language-Dashboard/releases/latest)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-3.x-111827?style=for-the-badge&logo=flask&logoColor=white)](https://flask.palletsprojects.com/)
[![SQLite](https://img.shields.io/badge/Cache-SQLite-0f766e?style=for-the-badge&logo=sqlite&logoColor=white)](https://www.sqlite.org/)
[![Docker](https://img.shields.io/badge/Docker-Compatible-2496ED?style=for-the-badge&logo=docker&logoColor=white)](https://www.docker.com/)
[![Unreal Engine](https://img.shields.io/badge/Unreal%20Engine-Assets-313131?style=for-the-badge&logo=unrealengine&logoColor=white)](https://www.unrealengine.com/)
[![License](https://img.shields.io/badge/License-MPL--2.0-orange?style=for-the-badge)](./LICENSE)

**Documentación:** [Français](./README.md) · [English](./README.en.md) · **Español** · [Deutsch](./README.de.md)

</div>

---

## Presentación

**Project Language Dashboard** ofrece una vista rápida de las tecnologías utilizadas en proyectos locales.

Cada carpeta situada directamente en cada fuente configurada se considera un proyecto. El dashboard analiza los archivos reconocidos, calcula los porcentajes según su tamaño en bytes, guarda los resultados en SQLite y vuelve a analizar solamente los proyectos afectados por cambios.

El proyecto funciona en **Windows**, **Linux**, **macOS**, con **Docker** y detrás de **XAMPP / WAMP / Apache**.

---

## Capturas


<p align="center">
  <img src="docs/images/dashboard-projects.png" alt="Project Language Dashboard" width="100%">
</p>


### Análisis en segundo plano

<p align="center">
  <img src="docs/images/dashboard-scan.png" alt="Análisis en curso" width="100%">
</p>

### Detalles de Unreal Engine

<p align="center">
  <img src="docs/images/dashboard-unreal-details.png" alt="Detalles de Unreal Engine" width="100%">
</p>

---

## Funciones principales

- Detección automática de proyectos
- Caché local SQLite
- Supervisión de cambios con watchdog
- Reanálisis únicamente del proyecto modificado
- Búsqueda y ordenación
- Colores estables por lenguaje
- Traducciones externas mediante `lang/*.json`
- Modo Windows standalone con Waitress
- Inicio automático en Windows
- Compatibilidad con XAMPP / WAMP / Apache
- Compatibilidad con Docker y montajes de solo lectura
- Logs rotativos
- Detección de Gs++, JSON, INI, CFG, GSC / GSCC
- Análisis detallado de assets de Unreal Engine

---

## Gestión de fuentes y grupos

- **Fuentes:** añade, edita, activa, desactiva o elimina varias unidades o carpetas. Guardar inicia un análisis. Filtra por fuente y ejecuta análisis globales o individuales. Se vigilan las fuentes activas accesibles; vuelve a analizar tras reconectar una unidad. Se conserva la caché de fuentes desactivadas o temporalmente inaccesibles; las desactivadas no se muestran.
- **Detección:** cada subcarpeta directa es un proyecto. Una carpeta ignorada por una fuente puede añadirse como fuente independiente. Las rutas identifican los proyectos, permiten nombres iguales en distintas unidades y evitan duplicar rutas.
- **Grupos:** abre `/admin` para crear, editar o eliminar grupos, configurar el color de fondo y el orden u ocultarlos. Asigna proyectos manualmente o añade varios prefijos de **nombre** (no rutas), sin distinguir mayúsculas. Un proyecto puede pertenecer a varios grupos; las estadísticas son independientes y el contador global cuenta cada proyecto una sola vez. Los proyectos sin grupo se muestran aparte.
- **Actualización:** detén el servidor, guarda una copia de SQLite, sustituye los archivos y reinicia. La raíz y las asignaciones existentes se conservan automáticamente. Si el navegador mantiene una interfaz anterior, borra la caché y fuerza la recarga.
- **Docker:** admite una única fuente definida por `PROJECTS_ROOT`; la configuración de fuentes está deshabilitada en la interfaz. La administración no es un sistema de autenticación: no expongas el servicio a redes no fiables sin protección externa.

---

## Personalización de proyectos y exclusiones

En `/admin`, seleccione un proyecto para editar su nombre visible y descripción o restaurar el nombre original. Las carpetas físicas no cambian. Importe, previsualice, guarde o elimine por separado un banner y un icono (PNG, JPEG o WebP, hasta 5 MiB por imagen). Las imágenes se convierten a WebP y se guardan en SQLite junto con los metadatos, independientemente de los análisis. La migración es automática; haga una copia de seguridad de la base de datos antes de actualizar.

La sección `scanner` de `dashboard-config.json` contiene `root_ignored_prefixes`, `root_ignored_names` e `ignored_dir_names`. Las exclusiones generales también se aplican a la raíz de cada fuente. Las listas personalizadas sustituyen sus valores predeterminados; añada `.vs` para excluir las carpetas de Visual Studio. Las extensiones y los nombres reconocidos permanecen definidos en el escáner.

Tras actualizar en Windows, instale las dependencias en el entorno virtual existente con `.\.venv\Scripts\python.exe -m pip install -r requirements.txt` y reinicie el servicio. Pillow es necesario para las imágenes.

## Modos de ejecución

| Modo | Dirección típica |
|---|---|
| Windows standalone | `http://127.0.0.1:5050/` |
| Windows puerto 80 | `http://dashboard/` |
| XAMPP / WAMP / Apache | `http://dashboard/` |
| Docker | `http://localhost:5050/` |
| Linux / macOS | `http://127.0.0.1:5050/` |

---

## Inicio rápido — Windows

Requisito: **Python 3.10+**

```bat
py -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
run-dashboard-5050.bat
```

Abrir:

```text
http://127.0.0.1:5050/
```

En el primer uso, pulsa **Configurar fuentes** y añade las unidades o carpetas que contienen directamente los proyectos.

---

## Dirección local `http://dashboard/`

Ejecuta como administrador:

```bat
install-hostname.bat
```

Si el puerto 80 está libre:

```bat
run-dashboard-http80.bat
```

Si Apache/XAMPP/WAMP ya utiliza el puerto 80, conserva Waitress en `127.0.0.1:5050` y utiliza el reverse proxy incluido:

```text
apache/dashboard-vhost.conf
```

---


### Documentación Apache / XAMPP / WAMP

- [`apache/README-XAMPP-WAMP.es.md`](apache/README-XAMPP-WAMP.es.md)
- [`apache/README-OTHER-PROXIES.es.md`](apache/README-OTHER-PROXIES.es.md)

## Inicio automático en Windows

```bat
install-startup.bat
```

Para eliminar la tarea programada:

```bat
uninstall-startup.bat
```

---

## Docker

Configuración predeterminada:

```yaml
volumes:
  - ./projects:/projects:ro
  - ./data:/data
```

Ejemplo Windows para todo el disco `D:`:

```yaml
volumes:
  - "D:/:/projects:ro"
  - ./data:/data
```

Iniciar:

```bash
docker compose up -d --build
```

Abrir `http://localhost:5050/`.

---

## Detección de lenguajes y formatos

Se reconocen numerosos lenguajes comunes, además de:

| Extensiones | Categoría |
|---|---|
| `.json` | JSON |
| `.ini` | INI |
| `.cfg` | CFG |
| `.gsc`, `.gscc` | GSC |
| `.HGs++`, `.HGsPP`, `.HeaderGsPlusPlus`, `.Gs++`, `.GsPP`, `.GsPlusPlus` | Gs++ |
| `.umap`, `.uasset` | Unreal Engine Assets |

La detección no distingue entre mayúsculas y minúsculas.

---

## Unreal Engine

El análisis combina firmas internas, nombres de clases, convenciones como `BP_`, `WBP_`, `MI_`, `T_`, `SM_` o `SK_`, organización de carpetas y una lectura binaria limitada.

Los assets no identificables con suficiente fiabilidad permanecen como `Generic Unreal Asset`.

> No se trata de un deserializador completo UE4/UE5 y Unreal Engine no necesita estar instalado.

---

## Traducciones de la interfaz

Las traducciones están separadas del código principal en:

```text
lang/
```

Idiomas incluidos: Français, English, Español y Deutsch.

Para añadir otro idioma, copia un archivo existente y modifica `meta` y `strings`.

---

## Documentación multilingüe de GitHub

```text
README.md       → Français
README.en.md    → English
README.es.md    → Español
README.de.md    → Deutsch
```

---

## Licencia

Project Language Dashboard es software **open source** distribuido bajo la **Mozilla Public License 2.0 (MPL-2.0)**.

La MPL-2.0 aplica copyleft a nivel de archivo: las modificaciones distribuidas de archivos cubiertos continúan bajo MPL-2.0, mientras que una obra mayor puede contener archivos separados con otras condiciones, respetando las obligaciones de la licencia.

Consulta [`LICENSE`](./LICENSE).

---

## Comprobación de actualizaciones

Después de cargar la interfaz, el dashboard consulta la última release publicada de `GsKizuna/Project-Language-Dashboard` mediante la API de GitHub Releases. El encabezado indica si la versión local está actualizada, si existe una actualización o si la comprobación no está disponible.

La comprobación es **no bloqueante**: un fallo de red o de GitHub nunca impide iniciar el dashboard. Los resultados correctos se guardan en caché durante 6 horas. El botón **Comprobar** situado junto a la versión fuerza una nueva solicitud inmediata y omite esa caché. Para desactivar esta solicitud saliente:

```text
DASHBOARD_UPDATE_CHECK=0
```

---

## Seguridad

El dashboard está pensado principalmente para uso local y actualmente no incluye autenticación.

No lo expongas directamente a Internet sin protecciones adecuadas.

Consulta [`SECURITY.es.md`](./SECURITY.es.md).

---

## Contribución

Las contribuciones son bienvenidas bajo MPL-2.0.

Consulta [`CONTRIBUTING.md`](./CONTRIBUTING.md).

---

## Enlaces

- **GitHub:** [GsKizuna](https://github.com/GsKizuna)
- **Página de presentación:** [stargate.galactique.free.fr](http://stargate.galactique.free.fr/)
- **Changelog:** [`CHANGELOG.md`](./CHANGELOG.md)
- **Licencia:** [`LICENSE`](./LICENSE)

---

<div align="center">

**Project Language Dashboard**  
**Version 1.1.0**

Copyright © Damien James Ramon · **MPL-2.0**

[GitHub](https://github.com/GsKizuna) · [Página de presentación](http://stargate.galactique.free.fr/)

</div>
