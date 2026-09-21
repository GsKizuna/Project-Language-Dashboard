from __future__ import annotations

# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at https://mozilla.org/MPL/2.0/.

import atexit
import argparse
import json
import logging
import os
import re
import threading
from datetime import datetime
from logging.handlers import RotatingFileHandler
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from flask import Flask, jsonify, render_template, request
from waitress import serve

import db
from scanner import is_root_ignored, list_projects, scan_project
from watcher import RootWatcher
from updates import check_latest_release, read_local_version

app = Flask(__name__)

BASE_DIR = Path(__file__).resolve().parent
LANG_DIR = BASE_DIR / "lang"
DASHBOARD_CONFIG_PATH = BASE_DIR / "dashboard-config.json"
VERSION_PATH = BASE_DIR / "VERSION"
DEFAULT_LANGUAGE = "en"

BRANDING_AUTHOR = "Damien James Ramon"
BRANDING_PROFILE_URL = "https://github.com/GsKizuna"
BRANDING_PRESENTATION_URL = "http://stargate.galactique.free.fr/"


def _read_json_file(path: Path) -> dict:
    try:
        with path.open("r", encoding="utf-8") as handle:
            data = json.load(handle)
        return data if isinstance(data, dict) else {}
    except (OSError, json.JSONDecodeError):
        return {}


def available_languages() -> list[dict]:
    items: list[dict] = []
    if not LANG_DIR.exists():
        return items

    for path in sorted(LANG_DIR.glob("*.json")):
        data = _read_json_file(path)
        meta = data.get("meta", {})
        if not isinstance(meta, dict):
            continue

        code = str(meta.get("code") or path.stem).strip().lower()
        if not code or code != path.stem.lower():
            continue

        items.append({
            "code": code,
            "name": str(meta.get("name") or code),
            "native_name": str(meta.get("native_name") or meta.get("name") or code),
            "direction": "rtl" if str(meta.get("direction", "ltr")).lower() == "rtl" else "ltr",
        })

    return items


def load_language(code: str) -> dict | None:
    safe_code = str(code or "").strip().lower()
    if not safe_code or not re.fullmatch(r"[a-z0-9_-]+", safe_code):
        return None

    path = LANG_DIR / f"{safe_code}.json"
    if not path.is_file():
        return None

    data = _read_json_file(path)
    return data or None


def dashboard_public_config() -> dict:
    """Return public UI configuration.

    Branding identity and links are intentionally fixed in the application
    source and are not user-configurable through dashboard-config.json.
    """
    data = _read_json_file(DASHBOARD_CONFIG_PATH)
    footer = data.get("footer", {})
    if not isinstance(footer, dict):
        footer = {}

    mode = str(footer.get("mode", "copyright")).strip().lower()
    if mode not in {"copyright", "powered_by"}:
        mode = "copyright"

    year = datetime.now().year

    return {
        "footer": {
            "mode": mode,
            "author": BRANDING_AUTHOR,
            "year": year,
            "profile_url": BRANDING_PROFILE_URL,
            "presentation_url": BRANDING_PRESENTATION_URL,
        }
    }


db.init_db()

watcher = RootWatcher()
scan_lock = threading.RLock()
project_locks: dict[str, threading.Lock] = {}
project_locks_guard = threading.Lock()

status = {
    "scanning": False,
    "scan_total": 0,
    "scan_done": 0,
    "ignored": [],
    "last_error": None,
}


def is_docker_mode() -> bool:
    return bool(os.environ.get("PROJECTS_ROOT"))


def parse_server_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Project Language Dashboard")
    parser.add_argument(
        "--host",
        default=None,
        help="Adresse d'ecoute. Prioritaire sur DASHBOARD_HOST.",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=None,
        help="Port d'ecoute. Prioritaire sur DASHBOARD_PORT.",
    )
    return parser.parse_args()


def server_host(cli_host: str | None = None) -> str:
    if cli_host:
        return cli_host

    default = "0.0.0.0" if is_docker_mode() else "127.0.0.1"
    value = os.environ.get("DASHBOARD_HOST", default).strip()
    return value or default


def server_port(cli_port: int | None = None) -> int:
    if cli_port is not None:
        return cli_port if 1 <= cli_port <= 65535 else 5050

    raw = os.environ.get("DASHBOARD_PORT", "5050").strip()
    try:
        port = int(raw)
    except ValueError:
        return 5050

    return port if 1 <= port <= 65535 else 5050


def configure_logging() -> Path | None:
    """Configure un journal rotatif et retourne son chemin si disponible."""
    if getattr(configure_logging, "_configured", False):
        return getattr(configure_logging, "_log_file", None)

    if os.environ.get("DASHBOARD_LOG_DIR"):
        log_dir = Path(os.environ["DASHBOARD_LOG_DIR"])
    elif is_docker_mode():
        log_dir = Path("/data/logs")
    else:
        log_dir = Path(__file__).resolve().parent / "logs"

    log_file: Path | None = None
    try:
        log_dir.mkdir(parents=True, exist_ok=True)
        log_file = log_dir / "dashboard.log"
        handler = RotatingFileHandler(
            log_file,
            maxBytes=5 * 1024 * 1024,
            backupCount=3,
            encoding="utf-8",
        )
        handler.setFormatter(logging.Formatter(
            "%(asctime)s [%(levelname)s] %(name)s: %(message)s"
        ))
        logging.getLogger().addHandler(handler)
    except OSError:
        log_file = None

    root_logger = logging.getLogger()
    root_logger.setLevel(logging.INFO)

    # Flask/Waitress peuvent deja avoir un handler console. On n'en ajoute un
    # que s'il n'y en a aucun afin d'eviter les lignes en double.
    if not root_logger.handlers:
        console = logging.StreamHandler()
        console.setFormatter(logging.Formatter(
            "%(asctime)s [%(levelname)s] %(name)s: %(message)s"
        ))
        root_logger.addHandler(console)

    configure_logging._configured = True
    configure_logging._log_file = log_file
    return log_file


def current_root() -> Path | None:
    # Docker must always use its bind-mounted root, even if SQLite contains an
    # old path saved by a previous non-Docker run.
    docker_root = os.environ.get("PROJECTS_ROOT")
    if docker_root:
        return Path(docker_root)

    value = db.get_setting("root_path")
    if not value:
        return None
    return Path(value)


def normalized_path(path: Path) -> str:
    try:
        return str(path.resolve())
    except OSError:
        return str(path.absolute())


def get_project_lock(path: Path) -> threading.Lock:
    key = normalized_path(path)
    with project_locks_guard:
        return project_locks.setdefault(key, threading.Lock())


def update_single_project(project_path: Path) -> None:
    root = current_root()
    if not root:
        return

    try:
        rel = project_path.relative_to(root)
    except ValueError:
        return

    if not rel.parts:
        return

    canonical_project = root / rel.parts[0]

    if is_root_ignored(canonical_project.name):
        return

    if not canonical_project.exists() or not canonical_project.is_dir():
        refresh_all_async()
        return

    lock = get_project_lock(canonical_project)
    if not lock.acquire(blocking=False):
        return

    try:
        result = scan_project(canonical_project)
        db.upsert_project(
            name=canonical_project.name,
            path=normalized_path(canonical_project),
            **result,
        )
    finally:
        lock.release()


def start_watcher(root: Path) -> None:
    try:
        watcher.start(root, lambda p: threading.Thread(
            target=update_single_project,
            args=(p,),
            daemon=True,
        ).start())
    except Exception as exc:
        status["last_error"] = f"Watcher : {exc}"
        logging.getLogger(__name__).exception("Watcher startup failed")


def refresh_all() -> None:
    root = current_root()
    if not root:
        return

    with scan_lock:
        status["scanning"] = True
        status["scan_done"] = 0
        status["scan_total"] = 0
        status["ignored"] = []
        status["last_error"] = None

        try:
            projects, ignored = list_projects(root)
            status["ignored"] = ignored
            status["scan_total"] = len(projects)

            existing_paths = {normalized_path(p.path) for p in projects}
            db.delete_missing_projects(existing_paths)

            # Deux workers évitent de saturer un disque dur mécanique tout en
            # accélérant les scans sur SSD.
            max_workers = min(2, max(1, os.cpu_count() or 1))

            with ThreadPoolExecutor(max_workers=max_workers) as pool:
                futures = {
                    pool.submit(scan_project, candidate.path): candidate
                    for candidate in projects
                }

                for future in as_completed(futures):
                    candidate = futures[future]
                    try:
                        result = future.result()
                        db.upsert_project(
                            name=candidate.name,
                            path=normalized_path(candidate.path),
                            **result,
                        )
                    except Exception as exc:
                        logging.getLogger(__name__).exception(
                            "Project scan failed: %s", candidate.name
                        )
                        db.upsert_project(
                            name=candidate.name,
                            path=normalized_path(candidate.path),
                            total_bytes=0,
                            source_files=0,
                            languages=[],
                            unreal_assets=[],
                            last_scanned_at="",
                            scan_error=str(exc),
                        )
                    finally:
                        status["scan_done"] += 1

            start_watcher(root)

        except Exception as exc:
            status["last_error"] = str(exc)
            logging.getLogger(__name__).exception("Full scan failed")
        finally:
            status["scanning"] = False


def refresh_all_async() -> bool:
    if status["scanning"]:
        return False

    thread = threading.Thread(target=refresh_all, daemon=True)
    thread.start()
    return True


@app.get("/")
def index():
    return render_template(
        "index.html",
        footer=dashboard_public_config()["footer"],
        current_version=read_local_version(VERSION_PATH),
    )


@app.get("/api/languages")
def api_languages():
    return jsonify({
        "default": DEFAULT_LANGUAGE,
        "languages": available_languages(),
    })


@app.get("/api/lang/<code>")
def api_language(code: str):
    data = load_language(code)
    if not data:
        return jsonify({"error_code": "languageNotFound"}), 404
    return jsonify(data)


@app.get("/api/config")
def api_config():
    return jsonify(dashboard_public_config())


@app.get("/api/version")
def api_version():
    force = request.args.get("force", "").strip().lower() in {"1", "true", "yes", "on"}
    return jsonify(check_latest_release(VERSION_PATH, force=force))


@app.get("/api/status")
def api_status():
    root = current_root()
    payload = dict(status)
    payload.update(
        {
            "root_path": str(root) if root else None,
            "watcher_active": watcher.active,
            "docker_mode": is_docker_mode(),
        }
    )
    return jsonify(payload)


@app.get("/api/projects")
def api_projects():
    return jsonify(db.get_projects())


@app.get("/api/ignored")
def api_ignored():
    return jsonify(status["ignored"])


@app.post("/api/settings/root")
def api_set_root():
    if is_docker_mode():
        return jsonify({
            "error_code": "rootManagedByDocker",
            "error": "La racine est gérée par Docker via PROJECTS_ROOT."
        }), 403

    payload = request.get_json(silent=True) or {}
    raw = str(payload.get("rootPath", "")).strip()

    if not raw:
        return jsonify({"error_code": "pathRequired", "error": "Le chemin racine est obligatoire."}), 400

    root = Path(raw).expanduser()

    if not root.exists():
        return jsonify({"error_code": "pathNotFound", "error": "Ce chemin n'existe pas."}), 400
    if not root.is_dir():
        return jsonify({"error_code": "pathMustBeFolder", "error": "Le chemin doit être un dossier ou un disque."}), 400

    watcher.stop()
    db.set_setting("root_path", normalized_path(root))
    db.clear_projects()
    status["ignored"] = []
    refresh_all_async()

    return jsonify({"ok": True, "rootPath": normalized_path(root)})


@app.post("/api/rescan")
def api_rescan():
    started = refresh_all_async()
    return jsonify({"ok": True, "started": started})


@app.post("/api/projects/<int:project_id>/rescan")
def api_project_rescan(project_id: int):
    project = db.get_project(project_id)
    if not project:
        return jsonify({"error_code": "projectNotFound", "error": "Projet introuvable."}), 404

    path = Path(project["path"])
    threading.Thread(target=update_single_project, args=(path,), daemon=True).start()
    return jsonify({"ok": True})


def bootstrap() -> None:
    root = current_root()
    if root and root.exists() and root.is_dir():
        # Le cache reste immédiatement disponible dans l'interface pendant
        # qu'un rafraîchissement automatique vérifie les projets.
        refresh_all_async()


@atexit.register
def shutdown() -> None:
    watcher.stop()


if __name__ == "__main__":
    args = parse_server_args()
    log_file = configure_logging()
    bootstrap()

    host = server_host(args.host)
    port = server_port(args.port)

    logger = logging.getLogger(__name__)
    logger.info("Starting Project Language Dashboard on http://%s:%s", host, port)
    if log_file:
        logger.info("Log file: %s", log_file)

    serve(
        app,
        host=host,
        port=port,
        threads=8,
    )
