from io import BytesIO
from PIL import Image
import db
from project_images import normalize_image
import pytest


def test_media_survives_rescan(tmp_path, monkeypatch):
    monkeypatch.setattr(db, 'DB_PATH', tmp_path / 'media.db')
    db.init_db()
    db.init_db()
    def scan():
        db.upsert_project(name='Demo', path='/demo', total_bytes=1, source_files=1, languages=[], unreal_assets=[], last_scanned_at='', scan_error=None)
    scan()
    pid = db.get_projects()[0]['id']
    db.set_project_metadata(pid, 'Custom', 'Description')
    raw = BytesIO()
    Image.new('RGBA', (64, 64), (255, 0, 0, 0)).save(raw, 'PNG')
    mime, content = normalize_image(raw.getvalue(), 'icon')
    assert Image.open(BytesIO(content)).convert('RGBA').getpixel((0,0))[3] == 0
    assert db.set_project_media(pid, 'icon', mime, content)
    assert db.set_project_media(pid, 'banner', mime, content)
    db.clear_projects()
    scan()
    project = db.get_projects()[0]
    assert project['display_name'] == 'Custom'
    assert project['description'] == 'Description'
    assert project['icon_revision'] and project['banner_revision']
    pid = project['id']
    assert db.get_project_media(pid, 'icon')['content'] == content
    assert db.set_project_media(pid, 'icon', None, None)
    assert db.get_project(pid)['icon_revision'] is None
    assert db.get_project(pid)['banner_revision']


def test_invalid_media():
    with pytest.raises(ValueError):
        normalize_image(b'<svg/>', 'icon')
