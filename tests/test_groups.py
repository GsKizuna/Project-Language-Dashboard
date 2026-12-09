import re
import db
from flask import Flask
from project_groups import register_groups


def test_group_lifecycle(tmp_path, monkeypatch):
    monkeypatch.setattr(db, 'DB_PATH', tmp_path / 'test.db')
    db.init_db()
    app = Flask(__name__, template_folder=str(__import__('pathlib').Path(__file__).resolve().parents[1] / 'templates'))
    register_groups(app)
    client = app.test_client()
    assert client.get('/api/groups').json == []
    assert client.post('/api/groups', json={}).status_code == 403
    assert client.get('/admin').status_code == 200
    with client.session_transaction() as session:
        headers = {'X-CSRF-Token': session['groups_csrf']}
    db.upsert_project(name='Ender-Core', path='/demo/Ender-Core', total_bytes=1, source_files=1, languages=[], unreal_assets=[], last_scanned_at='', scan_error=None)
    payload = dict(name='Ender', color='#6f42c1', prefix='Ender-', position=1, hidden=False, paths=['/demo/Ender-Core'])
    r = client.post('/api/groups', json=payload, headers=headers)
    assert r.status_code == 200
    gid = r.json['id']
    assert client.post('/api/groups', json=payload, headers=headers).status_code == 409
    db.clear_projects()
    assert client.get('/api/groups').json[0]['paths'] == payload['paths']
    assert client.post('/api/groups', json={**payload,'id':gid,'hidden':True}, headers=headers).status_code == 200
    assert client.get('/api/groups').json[0]['hidden'] == 1
    assert client.get('/api/groups').json[0]['prefixes'] == ['Ender-']
    assert client.post('/api/groups', json={**payload,'id':gid,'prefixes':['Php-Ender-', 'CSharp-Ender-', 'php-ender-', '']}, headers=headers).status_code == 200
    assert client.get('/api/groups').json[0]['prefixes'] == ['Php-Ender-', 'CSharp-Ender-']
    assert client.post('/api/groups', json={'id':gid,'delete':True}, headers=headers).status_code == 200
    assert client.get('/api/groups').json == []


def test_multigroup_migrates_and_preserves_other_memberships(tmp_path, monkeypatch):
    monkeypatch.setattr(db, 'DB_PATH', tmp_path / 'legacy.db')
    db.init_db()
    with db._connect() as conn:
        conn.executescript('''CREATE TABLE project_groups (id INTEGER PRIMARY KEY, name TEXT NOT NULL COLLATE NOCASE UNIQUE, color TEXT NOT NULL, prefix TEXT NOT NULL DEFAULT '', position INTEGER NOT NULL DEFAULT 0, hidden INTEGER NOT NULL DEFAULT 0);
        CREATE TABLE project_group_members (path TEXT PRIMARY KEY, group_id INTEGER NOT NULL REFERENCES project_groups(id) ON DELETE CASCADE);
        INSERT INTO project_groups(id,name,color,prefix) VALUES (1,'Ender','#6f42c1','Ender-');
        INSERT INTO project_group_members VALUES ('/demo/Ender-Core',1);''')
    db.upsert_project(name='Ender-Core', path='/demo/Ender-Core', total_bytes=1, source_files=1, languages=[], unreal_assets=[], last_scanned_at='', scan_error=None)
    app = Flask(__name__, template_folder=str(__import__('pathlib').Path(__file__).resolve().parents[1] / 'templates'))
    register_groups(app)
    client = app.test_client()
    assert client.get('/api/groups').json[0]['paths'] == ['/demo/Ender-Core']
    assert client.get('/api/groups').json[0]['prefixes'] == ['Ender-']
    client.get('/admin')
    with client.session_transaction() as session:
        headers = {'X-CSRF-Token': session['groups_csrf']}
    response = client.post('/api/groups', json=dict(name='CSharp',color='#008855',paths=['/demo/Ender-Core']), headers=headers)
    assert response.status_code == 200
    gid = response.json['id']
    assert all(g['paths'] == ['/demo/Ender-Core'] for g in client.get('/api/groups').json)
    assert client.post('/api/groups', json={'id':gid,'delete':True}, headers=headers).status_code == 200
    assert client.get('/api/groups').json[0]['paths'] == ['/demo/Ender-Core']
