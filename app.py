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

watchers = {}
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


def normalized_path(path: Path) -> str:
    try:
        return str(path.resolve())
    except OSError:
        return str(path.absolute())


def sources():
    docker = os.environ.get("PROJECTS_ROOT")
    if docker:
        return [{"path": normalized_path(Path(docker)), "enabled": True}]
    raw = db.get_setting("sources_json")
    if raw is None:
        old = db.get_setting("root_path")
        return [{"path": normalized_path(Path(old)), "enabled": True}] if old else []
    return json.loads(raw)


def owns(root, path):
    return os.path.normcase(normalized_path(Path(path).parent)) == os.path.normcase(normalized_path(Path(root)))


def project_sources(project, configured=None):
    return [x["path"] for x in (sources() if configured is None else configured)
            if x["enabled"] and owns(x["path"], project["path"])]


def visible_projects():
    configured = sources()
    return [dict(p, sources=matches) for p in db.get_projects()
            if (matches := project_sources(p, configured))]


def stop_watchers():
    for watcher in list(watchers.values()):
        watcher.stop()
    watchers.clear()


def sync_watchers():
    active = {x["path"] for x in sources() if x["enabled"] and Path(x["path"]).is_dir()}
    for path in list(watchers):
        if path not in active or not watchers[path].active:
            watchers.pop(path).stop()
    for path in active - watchers.keys():
        try:
            watcher = RootWatcher()
            watcher.start(Path(path), lambda p: threading.Thread(target=update_single_project, args=(p,), daemon=True).start())
            watchers[path] = watcher
        except Exception:
            logging.getLogger(__name__).exception("Watcher startup failed: %s", path)


def update_single_project(project_path):
    with scan_lock:
        path = normalized_path(project_path)
        if not project_sources({"path": path}) or is_root_ignored(project_path.name):
            return
        if not project_path.is_dir():
            if project_path.parent.is_dir():
                db.delete_paths([path])
            return
        db.upsert_project(name=project_path.name, path=path, **scan_project(project_path))


def refresh_all(only=None):
    with scan_lock:
        status.update(scanning=True, scan_done=0, scan_total=0, ignored=[], last_error=None)
        try:
            configured = [x for x in sources() if x["enabled"]]
            candidates = {}
            successful = set()
            for source in configured:
                root = source["path"]
                if only is not None and root != only:
                    continue
                try:
                    projects, ignored = list_projects(Path(root))
                except OSError as exc:
                    status["last_error"] = str(exc)
                    continue
                successful.add(root)
                status["ignored"].extend(str(Path(root) / name) for name in ignored)
                for candidate in projects:
                    candidates[normalized_path(candidate.path)] = candidate
            status["scan_total"] = len(candidates)
            # Never purge cache belonging to inaccessible or disabled roots.
            db.delete_paths([p["path"] for p in db.get_projects()
                             if any(owns(r, p["path"]) for r in successful)
                             and normalized_path(Path(p["path"])) not in candidates])
            with ThreadPoolExecutor(max_workers=2) as pool:
                futures = {pool.submit(scan_project, c.path): (path, c) for path,c in candidates.items()}
                for future in as_completed(futures):
                    path, candidate = futures[future]
                    try:
                        db.upsert_project(name=candidate.name, path=path, **future.result())
                    except Exception as exc:
                        status["last_error"] = str(exc)
                        logging.getLogger(__name__).exception("Scan failed: %s", path)
                    finally:
                        status["scan_done"] += 1
            sync_watchers()
        finally:
            status["scanning"] = False


def refresh_all_async(only=None):
    if not scan_lock.acquire(blocking=False):
        return False
    try:
        if status["scanning"]:
            return False
        status["scanning"] = True
        threading.Thread(target=refresh_all, args=(only,), daemon=True).start()
        return True
    finally:
        scan_lock.release()


@app.get("/")
def index():
    return render_template(
        "index.html",
        footer=dashboard_public_config()["footer"],
        current_version=read_local_version(VERSION_PATH),
    )


from project_groups import register_groups
register_groups(app)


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
    configured = sources()
    payload = dict(status)
    payload.update(root_path=", ".join(x["path"] for x in configured if x["enabled"]) or None,
                   sources=[dict(x, available=Path(x["path"]).is_dir(), watching=bool(watchers.get(x["path"]) and watchers[x["path"]].active)) for x in configured],
                   watcher_active=any(w.active for w in list(watchers.values())), docker_mode=is_docker_mode())
    return jsonify(payload)


@app.get("/api/projects")
def api_projects():
    return jsonify(visible_projects())


@app.get("/api/ignored")
def api_ignored():
    return jsonify(status["ignored"])


@app.post("/api/settings/sources")
def api_set_sources():
    if is_docker_mode():
        return jsonify(error_code="rootManagedByDocker"), 403
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict) or not isinstance(payload.get("sources"), list):
        return jsonify(error_code="pathRequired"), 400
    if status["scanning"]:
        return jsonify(error_code="scanBusy"), 409
    old = {x["path"] for x in sources()}
    result = []
    seen = set()
    for entry in payload["sources"]:
        if not isinstance(entry, dict) or not isinstance(entry.get("path"), str) or not entry["path"].strip():
            return jsonify(error_code="pathRequired"), 400
        path = normalized_path(Path(entry["path"].strip()).expanduser())
        if path not in old and not Path(path).is_dir():
            return jsonify(error_code="pathNotFound"), 400
        if os.path.normcase(path) not in seen:
            seen.add(os.path.normcase(path))
            result.append({"path": path, "enabled": entry.get("enabled", True) is True})
    db.set_setting("sources_json", json.dumps(result, ensure_ascii=False))
    refresh_all_async()
    return jsonify(ok=True)


@app.post("/api/rescan")
def api_rescan():
    payload = request.get_json(silent=True) or {}
    only = payload.get("source")
    if only is not None and only not in {x["path"] for x in sources() if x["enabled"]}:
        return jsonify(error_code="pathNotFound"), 400
    return jsonify(ok=True, started=refresh_all_async(only))


@app.post("/api/projects/<int:project_id>/rescan")
def api_project_rescan(project_id: int):
    project = db.get_project(project_id)
    if not project:
        return jsonify({"error_code": "projectNotFound", "error": "Projet introuvable."}), 404

    path = Path(project["path"])
    threading.Thread(target=update_single_project, args=(path,), daemon=True).start()
    return jsonify({"ok": True})


def bootstrap():
    if sources():
        refresh_all_async()


@atexit.register
def shutdown():
    stop_watchers()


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
