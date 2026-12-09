# MPL-2.0
import json
import re
import secrets
from flask import jsonify, render_template, request, session, Response
import db


def register_groups(app):
    if not app.secret_key:
        app.secret_key = secrets.token_hex(32)
    with db._lock, db._connect() as conn:
        conn.execute('''CREATE TABLE IF NOT EXISTS project_groups (
            id INTEGER PRIMARY KEY, name TEXT NOT NULL COLLATE NOCASE UNIQUE,
            color TEXT NOT NULL, prefix TEXT NOT NULL DEFAULT '',
            position INTEGER NOT NULL DEFAULT 0, hidden INTEGER NOT NULL DEFAULT 0)''')
        conn.execute('''CREATE TABLE IF NOT EXISTS project_group_members (
            path TEXT NOT NULL, group_id INTEGER NOT NULL REFERENCES project_groups(id) ON DELETE CASCADE, PRIMARY KEY(path, group_id))''')

        # Upgrade the original one-group-per-path schema atomically.
        conn.execute('BEGIN IMMEDIATE')
        member_columns = list(conn.execute('PRAGMA table_info(project_group_members)'))
        if [r['name'] for r in member_columns if r['pk']] == ['path']:
            conn.execute('ALTER TABLE project_group_members RENAME TO project_group_members_legacy')
            conn.execute('''CREATE TABLE project_group_members (
                path TEXT NOT NULL,
                group_id INTEGER NOT NULL REFERENCES project_groups(id) ON DELETE CASCADE,
                PRIMARY KEY(path, group_id))''')
            conn.execute('INSERT INTO project_group_members(path, group_id) SELECT path, group_id FROM project_group_members_legacy')
            conn.execute('DROP TABLE project_group_members_legacy')
        conn.execute('CREATE INDEX IF NOT EXISTS idx_group_members_group ON project_group_members(group_id)')

        columns = {r[1] for r in conn.execute('PRAGMA table_info(project_groups)')}
        if 'prefixes_json' not in columns:
            conn.execute("ALTER TABLE project_groups ADD COLUMN prefixes_json TEXT NOT NULL DEFAULT '[]'")
            for row in conn.execute('SELECT id, prefix FROM project_groups').fetchall():
                conn.execute('UPDATE project_groups SET prefixes_json=? WHERE id=?', (json.dumps([row['prefix']] if row['prefix'] else []), row['id']))

    @app.get('/admin')
    def groups_admin():
        session.setdefault('groups_csrf', secrets.token_urlsafe(32))
        return render_template('admin_groups.html', csrf=session['groups_csrf'])

    @app.post('/api/projects/<int:project_id>/metadata')
    def project_metadata_save(project_id):
        token = session.get('groups_csrf')
        if not token or not secrets.compare_digest(token, request.headers.get('X-CSRF-Token', '')):
            return jsonify(error='Invalid CSRF token'), 403
        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            return jsonify(error='Invalid payload'), 400
        name, description = data.get('display_name'), data.get('description')
        if not isinstance(name, str) or not isinstance(description, str) or len(name.strip()) > 150 or len(description) > 2000:
            return jsonify(error='Invalid project metadata'), 400
        if not db.set_project_metadata(project_id, name.strip(), description.strip()):
            return jsonify(error='Project not found'), 404
        return jsonify(ok=True)

    @app.get('/api/projects/<int:project_id>/media/<kind>')
    def project_media_get(project_id, kind):
        if kind not in ('banner', 'icon'):
            return jsonify(error='Invalid media kind'), 404
        row = db.get_project_media(project_id, kind)
        if row is None:
            return jsonify(error='Image not found'), 404
        return Response(row['content'], mimetype=row['mime'], headers={'X-Content-Type-Options': 'nosniff', 'Cache-Control': 'no-cache'})

    @app.route('/api/projects/<int:project_id>/media/<kind>', methods=['POST', 'DELETE'])
    def project_media_change(project_id, kind):
        token = session.get('groups_csrf')
        if not token or not secrets.compare_digest(token, request.headers.get('X-CSRF-Token', '')):
            return jsonify(error='Invalid CSRF token'), 403
        if kind not in ('banner', 'icon'):
            return jsonify(error='Invalid media kind'), 404
        if request.method == 'DELETE':
            if not db.set_project_media(project_id, kind, None, None):
                return jsonify(error='Project not found'), 404
            return jsonify(revision=None)
        from project_images import normalize_image, MAX_UPLOAD
        if request.content_length is not None and request.content_length > MAX_UPLOAD:
            return jsonify(error='Image trop volumineuse (5 Mio maximum).'), 413
        raw = request.stream.read(MAX_UPLOAD + 1)
        if len(raw) > MAX_UPLOAD:
            return jsonify(error='Image trop volumineuse (5 Mio maximum).'), 413
        try:
            mime, content = normalize_image(raw, kind)
        except ValueError as exc:
            return jsonify(error=str(exc)), 400
        if not db.set_project_media(project_id, kind, mime, content):
            return jsonify(error='Project not found'), 404
        import hashlib
        return jsonify(revision=hashlib.sha256(content).hexdigest())

    @app.get('/api/groups')
    def groups_list():
        with db._lock, db._connect() as conn:
            groups = [dict(r) for r in conn.execute('SELECT * FROM project_groups ORDER BY position, name, id')]
            for g in groups:
                g['prefixes'] = json.loads(g.pop('prefixes_json'))
                g['paths'] = [r[0] for r in conn.execute('SELECT path FROM project_group_members WHERE group_id=?', (g['id'],))]
        return jsonify(groups)

    @app.post('/api/groups')
    def groups_save():
        token = session.get('groups_csrf')
        if not token or not secrets.compare_digest(token, request.headers.get('X-CSRF-Token', '')):
            return jsonify(error='Invalid CSRF token'), 403
        d = request.get_json(silent=True)
        if not isinstance(d, dict): return jsonify(error='Invalid payload'), 400
        gid = d.get('id')
        if gid is not None and (type(gid) is not int or gid < 1): return jsonify(error='Invalid ID'), 400
        if d.get('delete') is True:
            if gid is None: return jsonify(error='Missing ID'), 400
            with db._lock, db._connect() as conn:
                if not conn.execute('DELETE FROM project_groups WHERE id=?', (gid,)).rowcount: return jsonify(error='Not found'), 404
            return jsonify(ok=True)
        name, color, prefix = (d.get(k, default) for k,default in [('name',''),('color','#6f42c1'),('prefix','')])
        paths, position, hidden = d.get('paths', []), d.get('position',0), d.get('hidden',False)
        if not isinstance(name,str) or not 1 <= len(name.strip()) <= 100 or not isinstance(color,str) or not re.fullmatch(r'#[0-9a-fA-F]{6}',color) or not isinstance(prefix,str) or len(prefix)>200 or type(position) is not int or not -100000 <= position <= 100000 or type(hidden) is not bool or not isinstance(paths,list) or any(not isinstance(x,str) for x in paths): return jsonify(error='Invalid group fields'),400
        prefixes = d.get('prefixes', [prefix] if prefix else [])
        if not isinstance(prefixes, list) or len(prefixes) > 100 or any(not isinstance(x, str) or len(x) > 200 for x in prefixes):
            return jsonify(error='Invalid prefixes'), 400
        unique = {}
        for value in prefixes:
            value = value.strip()
            if value:
                unique.setdefault(value.casefold(), value)
        prefixes = list(unique.values())
        import sqlite3
        try:
            with db._lock, db._connect() as conn:
                known = {r[0] for r in conn.execute('SELECT path FROM projects')}
                if gid is not None:
                    known.update(r[0] for r in conn.execute('SELECT path FROM project_group_members WHERE group_id=?',(gid,)))
                if not set(paths) <= known: return jsonify(error='Unknown project path'),400
                values=(name.strip(),color,prefixes[0] if prefixes else "",position,int(hidden),json.dumps(prefixes, ensure_ascii=False))
                if gid is None:
                    gid=conn.execute('INSERT INTO project_groups(name,color,prefix,position,hidden,prefixes_json) VALUES (?,?,?,?,?,?)',values).lastrowid
                elif not conn.execute('UPDATE project_groups SET name=?,color=?,prefix=?,position=?,hidden=?,prefixes_json=? WHERE id=?',(*values,gid)).rowcount: return jsonify(error='Not found'),404
                conn.execute('DELETE FROM project_group_members WHERE group_id=?',(gid,))
                conn.executemany('INSERT INTO project_group_members(path,group_id) VALUES (?,?) ON CONFLICT(path,group_id) DO NOTHING',[(path,gid) for path in set(paths)])
        except sqlite3.IntegrityError:
            return jsonify(error='Group name already exists'),409
        return jsonify(ok=True,id=gid)
