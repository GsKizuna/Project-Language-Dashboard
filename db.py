from __future__ import annotations

# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at https://mozilla.org/MPL/2.0/.

import json
import os
import sqlite3
import threading
from pathlib import Path
from typing import Any

DEFAULT_DB_PATH = Path(__file__).resolve().parent / "dashboard.db"
DB_PATH = Path(os.environ.get("DASHBOARD_DB_PATH", str(DEFAULT_DB_PATH)))
DB_PATH.parent.mkdir(parents=True, exist_ok=True)

_lock = threading.RLock()


def _connect() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH, timeout=30, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


def init_db() -> None:
    with _lock, _connect() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS project_metadata (
                path TEXT PRIMARY KEY,
                display_name TEXT NOT NULL DEFAULT '',
                description TEXT NOT NULL DEFAULT ''
            );

            CREATE TABLE IF NOT EXISTS project_media (
                path TEXT NOT NULL,
                kind TEXT NOT NULL CHECK(kind IN ('banner', 'icon')),
                mime TEXT NOT NULL,
                content BLOB NOT NULL,
                revision TEXT NOT NULL,
                PRIMARY KEY(path, kind)
            );

            CREATE TABLE IF NOT EXISTS projects (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                path TEXT NOT NULL UNIQUE,
                total_bytes INTEGER NOT NULL DEFAULT 0,
                source_files INTEGER NOT NULL DEFAULT 0,
                languages_json TEXT NOT NULL DEFAULT '[]',
                unreal_assets_json TEXT NOT NULL DEFAULT '[]',
                last_scanned_at TEXT,
                scan_error TEXT
            );
            """
        )

        # Migration automatique des bases créées par les versions précédentes.
        columns = {
            row["name"]
            for row in conn.execute("PRAGMA table_info(projects)").fetchall()
        }
        if "unreal_assets_json" not in columns:
            conn.execute(
                "ALTER TABLE projects "
                "ADD COLUMN unreal_assets_json TEXT NOT NULL DEFAULT '[]'"
            )

        # Older databases restricted names globally; paths are the identity.
        unique_name = any(
            row['unique'] and [c['name'] for c in conn.execute(
                'PRAGMA index_info(' + '"' + row['name'].replace('"', '""') + '"' + ')')]==['name']
            for row in conn.execute('PRAGMA index_list(projects)')
        )
        if unique_name:
            conn.execute('BEGIN IMMEDIATE') if not conn.in_transaction else None
            conn.execute("CREATE TABLE projects_new (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, path TEXT NOT NULL UNIQUE, total_bytes INTEGER NOT NULL DEFAULT 0, source_files INTEGER NOT NULL DEFAULT 0, languages_json TEXT NOT NULL DEFAULT '[]', unreal_assets_json TEXT NOT NULL DEFAULT '[]', last_scanned_at TEXT, scan_error TEXT)")
            fields = 'id,name,path,total_bytes,source_files,languages_json,unreal_assets_json,last_scanned_at,scan_error'
            conn.execute(f'INSERT INTO projects_new ({fields}) SELECT {fields} FROM projects')
            conn.execute('DROP TABLE projects')
            conn.execute('ALTER TABLE projects_new RENAME TO projects')


def delete_paths(paths):
    with _lock, _connect() as conn:
        conn.executemany('DELETE FROM projects WHERE path=?', [(p,) for p in paths])


def get_setting(key: str, default: str | None = None) -> str | None:
    with _lock, _connect() as conn:
        row = conn.execute(
            "SELECT value FROM settings WHERE key = ?",
            (key,),
        ).fetchone()
        return row["value"] if row else default


def set_setting(key: str, value: str) -> None:
    with _lock, _connect() as conn:
        conn.execute(
            """
            INSERT INTO settings(key, value) VALUES(?, ?)
            ON CONFLICT(key) DO UPDATE SET value = excluded.value
            """,
            (key, value),
        )


def clear_projects() -> None:
    with _lock, _connect() as conn:
        conn.execute("DELETE FROM projects")


def upsert_project(
    *,
    name: str,
    path: str,
    total_bytes: int,
    source_files: int,
    languages: list[dict[str, Any]],
    unreal_assets: list[dict[str, Any]],
    last_scanned_at: str,
    scan_error: str | None,
) -> None:
    languages_payload = json.dumps(languages, ensure_ascii=False)
    unreal_payload = json.dumps(unreal_assets, ensure_ascii=False)

    with _lock, _connect() as conn:
        conn.execute(
            """
            INSERT INTO projects(
                name, path, total_bytes, source_files,
                languages_json, unreal_assets_json,
                last_scanned_at, scan_error
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(path) DO UPDATE SET
                name = excluded.name,
                total_bytes = excluded.total_bytes,
                source_files = excluded.source_files,
                languages_json = excluded.languages_json,
                unreal_assets_json = excluded.unreal_assets_json,
                last_scanned_at = excluded.last_scanned_at,
                scan_error = excluded.scan_error
            """,
            (
                name,
                path,
                total_bytes,
                source_files,
                languages_payload,
                unreal_payload,
                last_scanned_at,
                scan_error,
            ),
        )


def delete_missing_projects(existing_paths: set[str]) -> None:
    with _lock, _connect() as conn:
        rows = conn.execute("SELECT path FROM projects").fetchall()
        for row in rows:
            if row["path"] not in existing_paths:
                conn.execute(
                    "DELETE FROM projects WHERE path = ?",
                    (row["path"],),
                )


def _row_to_project(row: sqlite3.Row) -> dict[str, Any]:
    item = dict(row)
    item["display_name"] = item.get("display_name") or ""
    item["description"] = item.get("description") or ""

    try:
        item["languages"] = json.loads(item.pop("languages_json"))
    except Exception:
        item["languages"] = []
        item.pop("languages_json", None)

    try:
        item["unreal_assets"] = json.loads(item.pop("unreal_assets_json"))
    except Exception:
        item["unreal_assets"] = []
        item.pop("unreal_assets_json", None)

    return item


def get_projects() -> list[dict[str, Any]]:
    with _lock, _connect() as conn:
        rows = conn.execute(
            """
            SELECT projects.*, project_metadata.display_name, project_metadata.description,
                (SELECT revision FROM project_media WHERE path=projects.path AND kind='banner') AS banner_revision,
                (SELECT revision FROM project_media WHERE path=projects.path AND kind='icon') AS icon_revision
            FROM projects LEFT JOIN project_metadata USING(path)
            ORDER BY name COLLATE NOCASE
            """
        ).fetchall()

    return [_row_to_project(row) for row in rows]


def get_project(project_id: int) -> dict[str, Any] | None:
    with _lock, _connect() as conn:
        row = conn.execute(
            """
            SELECT projects.*, project_metadata.display_name, project_metadata.description,
                (SELECT revision FROM project_media WHERE path=projects.path AND kind='banner') AS banner_revision,
                (SELECT revision FROM project_media WHERE path=projects.path AND kind='icon') AS icon_revision
            FROM projects LEFT JOIN project_metadata USING(path)
            WHERE id = ?
            """,
            (project_id,),
        ).fetchone()

    if not row:
        return None

    return _row_to_project(row)


def set_project_metadata(project_id: int, display_name: str, description: str) -> bool:
    with _lock, _connect() as conn:
        row = conn.execute("SELECT path FROM projects WHERE id=?", (project_id,)).fetchone()
        if row is None:
            return False
        conn.execute("""INSERT INTO project_metadata(path, display_name, description) VALUES (?, ?, ?)
            ON CONFLICT(path) DO UPDATE SET display_name=excluded.display_name, description=excluded.description""",
            (row["path"], display_name, description))
        return True


def set_project_media(project_id: int, kind: str, mime: str | None, content: bytes | None) -> bool:
    import hashlib
    if kind not in ('banner', 'icon'):
        raise ValueError('Invalid media kind')
    with _lock, _connect() as conn:
        row = conn.execute('SELECT path FROM projects WHERE id=?', (project_id,)).fetchone()
        if row is None:
            return False
        if content is None:
            conn.execute('DELETE FROM project_media WHERE path=? AND kind=?', (row['path'], kind))
        else:
            conn.execute("""INSERT INTO project_media(path,kind,mime,content,revision) VALUES (?,?,?,?,?)
                ON CONFLICT(path,kind) DO UPDATE SET mime=excluded.mime,content=excluded.content,revision=excluded.revision""",
                (row['path'], kind, mime, content, hashlib.sha256(content).hexdigest()))
        return True


def get_project_media(project_id: int, kind: str):
    with _lock, _connect() as conn:
        return conn.execute('SELECT mime,content,revision FROM project_media JOIN projects USING(path) WHERE projects.id=? AND kind=?', (project_id, kind)).fetchone()
