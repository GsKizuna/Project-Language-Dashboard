import db
import sqlite3


def test_legacy_name_constraint_migration(tmp_path, monkeypatch):
    path = tmp_path / 'legacy.db'
    monkeypatch.setattr(db, 'DB_PATH', path)
    with sqlite3.connect(path) as conn:
        conn.executescript('''CREATE TABLE projects (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL UNIQUE, path TEXT NOT NULL UNIQUE, total_bytes INTEGER NOT NULL DEFAULT 0, source_files INTEGER NOT NULL DEFAULT 0, languages_json TEXT NOT NULL DEFAULT '[]', last_scanned_at TEXT, scan_error TEXT);
        INSERT INTO projects(id,name,path) VALUES (42,'Example','/disk1/Example');
        CREATE TABLE settings(key TEXT PRIMARY KEY,value TEXT NOT NULL);
        INSERT INTO settings VALUES ('root_path','/disk1');''')
    db.init_db()
    db.init_db()
    assert db.get_project(42)['path'] == '/disk1/Example'
    assert db.get_setting('root_path') == '/disk1'
    db.upsert_project(name='Example',path='/disk2/Example',total_bytes=1,source_files=1,languages=[],unreal_assets=[],last_scanned_at='',scan_error=None)
    assert len(db.get_projects()) == 2
    db.delete_paths(['/disk2/Example'])
    assert db.get_project(42) is not None
