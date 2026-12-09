import db
from flask import Flask
from project_groups import register_groups


def test_metadata_survives_scan_and_cache_rebuild(tmp_path, monkeypatch):
    monkeypatch.setattr(db, 'DB_PATH', tmp_path / 'test.db')
    db.init_db()
    db.init_db()
    def scan():
        db.upsert_project(name='Ender-Core', path='/demo/Ender-Core', total_bytes=1, source_files=1, languages=[], unreal_assets=[], last_scanned_at='', scan_error=None)
    scan()
    app = Flask(__name__)
    register_groups(app)
    client = app.test_client()
    pid = db.get_projects()[0]['id']
    url = f'/api/projects/{pid}/metadata'
    payload = dict(display_name='Ender Framework', description='PHP framework')
    assert client.post(url, json=payload).status_code == 403
    with client.session_transaction() as session:
        session['groups_csrf'] = 'token'
    headers = {'X-CSRF-Token': 'token'}
    assert client.post(url, json=payload, headers=headers).status_code == 200
    scan()
    assert db.get_project(pid)['name'] == 'Ender-Core'
    assert db.get_project(pid)['display_name'] == 'Ender Framework'
    db.clear_projects()
    scan()
    p = db.get_projects()[0]
    assert p['description'] == 'PHP framework'
    assert p['display_name'] == 'Ender Framework'
    assert client.post(f'/api/projects/{p["id"]}/metadata', json=dict(display_name='', description=''), headers=headers).status_code == 200
    assert db.get_projects()[0]['display_name'] == ''
