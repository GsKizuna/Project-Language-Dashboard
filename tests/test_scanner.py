from pathlib import Path

from scanner import (
    detect_language,
    detect_unreal_asset_type,
    is_root_ignored,
    list_projects,
    scan_project,
)


def test_supported_extensions_are_case_insensitive():
    expected = {
        "config.json": "JSON",
        "CONFIG.JSON": "JSON",
        "settings.ini": "INI",
        "SETTINGS.INI": "INI",
        "server.cfg": "CFG",
        "SERVER.CFG": "CFG",
        "main.gsc": "GSC",
        "MAIN.GSC": "GSC",
        "compiled.gscc": "GSC",
        "COMPILED.GSCC": "GSC",
        "test.GsPlusPlus": "Gs++",
        "test.HGsPP": "Gs++",
        "main.cpp": "C++",
        "script.py": "Python",
    }

    for filename, language in expected.items():
        assert detect_language(filename) == language


def test_root_exclusions():
    assert is_root_ignored("『Aide』Documentation")
    assert is_root_ignored("『Projet』OLD")
    assert is_root_ignored("$RECYCLE.BIN")
    assert is_root_ignored("System Volume Information")
    assert is_root_ignored(".github")
    assert is_root_ignored(".github-private")
    assert not is_root_ignored("MyProject")


def test_list_projects_ignores_reserved_roots(tmp_path: Path):
    (tmp_path / "Alpha").mkdir()
    (tmp_path / "Beta").mkdir()
    (tmp_path / "『Aide』Docs").mkdir()
    (tmp_path / "$RECYCLE.BIN").mkdir()

    projects, ignored = list_projects(tmp_path)

    assert [project.name for project in projects] == ["Alpha", "Beta"]
    assert "『Aide』Docs" in ignored
    assert "$RECYCLE.BIN" in ignored


def test_unreal_asset_detection(tmp_path: Path):
    world = tmp_path / "World.umap"
    world.write_bytes(b"map")
    assert detect_unreal_asset_type(world) == "Map"

    material = tmp_path / "MI_Rock.uasset"
    material.write_bytes(b"prefix MaterialInstanceConstant suffix")
    assert detect_unreal_asset_type(material) == "Material Instance"

    widget = tmp_path / "WBP_Menu.uasset"
    widget.write_bytes("WidgetBlueprint".encode("utf-16le"))
    assert detect_unreal_asset_type(widget) == "Widget Blueprint"

    unknown = tmp_path / "Mystery.uasset"
    unknown.write_bytes(b"\x01\x02\x03" * 20)
    assert detect_unreal_asset_type(unknown) == "Generic Unreal Asset"


def test_scan_project_counts_languages_and_ignores_technical_dirs(tmp_path: Path):
    project = tmp_path / "Demo"
    project.mkdir()

    (project / "main.py").write_text("print('hello')\n", encoding="utf-8")
    (project / "config.json").write_text('{"ok": true}\n', encoding="utf-8")
    (project / "settings.ini").write_text("[app]\nname=demo\n", encoding="utf-8")

    node_modules = project / "node_modules"
    node_modules.mkdir()
    (node_modules / "ignored.js").write_text("console.log('ignored')\n", encoding="utf-8")

    result = scan_project(project)
    names = {item["name"] for item in result["languages"]}

    assert {"Python", "JSON", "INI"} <= names
    assert "JavaScript" not in names
    assert result["source_files"] == 3


def test_configurable_exclusions(tmp_path, monkeypatch):
    import json
    import scanner

    config = tmp_path / "dashboard-config.json"
    monkeypatch.setattr(scanner, "SCANNER_CONFIG_PATH", config)
    assert scanner.is_root_ignored("$RECYCLE.BIN")
    config.write_text(json.dumps({"scanner": {
        "root_ignored_names": ["Custom"],
        "root_ignored_prefixes": ["Skip-"],
        "ignored_dir_names": ["Generated"],
    }}), encoding="utf-8")
    assert scanner.is_root_ignored("CUSTOM")
    assert scanner.is_root_ignored("skip-demo")
    assert not scanner.is_root_ignored("$RECYCLE.BIN")
    assert scanner.ignored_dir_names() == {"generated"}
    project = tmp_path / "project"
    (project / "Generated").mkdir(parents=True)
    (project / "Generated" / "ignored.py").write_text("pass", encoding="utf-8")
    (project / "main.py").write_text("pass", encoding="utf-8")
    assert scanner.scan_project(project)["source_files"] == 1
    config.write_text("invalid json", encoding="utf-8")
    assert scanner.is_root_ignored("$RECYCLE.BIN")
    assert "node_modules" in scanner.ignored_dir_names()
