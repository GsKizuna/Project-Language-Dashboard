from __future__ import annotations

# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at https://mozilla.org/MPL/2.0/.

import json
import os
from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime, timezone
from functools import lru_cache
from pathlib import Path

ROOT_IGNORED_PREFIXES = ("『Aide』", "『Projet』")

ROOT_IGNORED_NAMES = {
    "$RECYCLE.BIN",
    "System Volume Information",
    ".github",
    ".github-private",
}

IGNORED_DIR_NAMES = {
    ".git",
    ".hg",
    ".svn",
    ".idea",
    ".vscode",
    "__pycache__",
    "node_modules",
    "bower_components",
    "vendor",
    "dist",
    "build",
    "out",
    ".next",
    ".nuxt",
    ".svelte-kit",
    "coverage",
    ".coverage",
    "venv",
    ".venv",
    "env",
    ".env",
    "target",
    "bin",
    "obj",
    "packages",
    ".cache",
    ".parcel-cache",
    ".turbo",
    ".gradle",
    ".mypy_cache",
    ".pytest_cache",
    ".tox",
}

SCANNER_CONFIG_PATH = Path(__file__).resolve().parent / "dashboard-config.json"


@lru_cache(maxsize=8)
def _read_scanner_config(path: Path, mtime_ns: int, size: int) -> dict:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        section = data.get("scanner", {}) if isinstance(data, dict) else {}
        return section if isinstance(section, dict) else {}
    except (OSError, ValueError):
        return {}


def _scanner_config() -> dict:
    try:
        stat = SCANNER_CONFIG_PATH.stat()
        return _read_scanner_config(SCANNER_CONFIG_PATH, stat.st_mtime_ns, stat.st_size)
    except OSError:
        return {}


def _configured_names(key: str, defaults, config: dict) -> tuple[str, ...]:
    values = config.get(key)
    if isinstance(values, list) and all(isinstance(v, str) and v.strip() for v in values):
        return tuple(values)
    return tuple(defaults)


def ignored_dir_names() -> set[str]:
    return {name.casefold() for name in _configured_names(
        "ignored_dir_names", IGNORED_DIR_NAMES, _scanner_config()
    )}


EXACT_FILENAMES = {
    "dockerfile": "Dockerfile",
    "makefile": "Makefile",
    "cmakelists.txt": "CMake",
    "rakefile": "Ruby",
    "gemfile": "Ruby",
    "procfile": "Procfile",
}

EXTENSIONS = {
    ".ini": "INI",
    ".cfg": "CFG",
    ".gsc": "GSC",
    ".gscc": "GSC",
    ".json": "JSON",
    ".umap": "Unreal Engine Assets",
    ".uasset": "Unreal Engine Assets",
    ".hgs++": "Gs++",
    ".hgspp": "Gs++",
    ".headergsplusplus": "Gs++",
    ".gs++": "Gs++",
    ".gspp": "Gs++",
    ".gsplusplus": "Gs++",
    ".py": "Python",
    ".pyw": "Python",
    ".js": "JavaScript",
    ".mjs": "JavaScript",
    ".cjs": "JavaScript",
    ".jsx": "JavaScript",
    ".ts": "TypeScript",
    ".mts": "TypeScript",
    ".cts": "TypeScript",
    ".tsx": "TypeScript",
    ".html": "HTML",
    ".htm": "HTML",
    ".css": "CSS",
    ".scss": "SCSS",
    ".sass": "Sass",
    ".less": "Less",
    ".php": "PHP",
    ".phtml": "PHP",
    ".java": "Java",
    ".kt": "Kotlin",
    ".kts": "Kotlin",
    ".cs": "C#",
    ".c": "C",
    ".h": "C/C++ Header",
    ".cc": "C++",
    ".cpp": "C++",
    ".cxx": "C++",
    ".hh": "C++",
    ".hpp": "C++",
    ".hxx": "C++",
    ".go": "Go",
    ".rs": "Rust",
    ".rb": "Ruby",
    ".swift": "Swift",
    ".dart": "Dart",
    ".lua": "Lua",
    ".sh": "Shell",
    ".bash": "Shell",
    ".zsh": "Shell",
    ".fish": "Shell",
    ".ps1": "PowerShell",
    ".bat": "Batch",
    ".cmd": "Batch",
    ".sql": "SQL",
    ".r": "R",
    ".scala": "Scala",
    ".sc": "Scala",
    ".groovy": "Groovy",
    ".gradle": "Groovy",
    ".vue": "Vue",
    ".svelte": "Svelte",
    ".astro": "Astro",
    ".elm": "Elm",
    ".ex": "Elixir",
    ".exs": "Elixir",
    ".erl": "Erlang",
    ".hrl": "Erlang",
    ".clj": "Clojure",
    ".cljs": "ClojureScript",
    ".cljc": "Clojure",
    ".hs": "Haskell",
    ".lhs": "Haskell",
    ".fs": "F#",
    ".fsx": "F#",
    ".fsi": "F#",
    ".vb": "Visual Basic",
    ".pl": "Perl",
    ".pm": "Perl",
    ".m": "Objective-C",
    ".mm": "Objective-C++",
    ".asm": "Assembly",
    ".s": "Assembly",
    ".sol": "Solidity",
    ".zig": "Zig",
    ".nim": "Nim",
    ".tex": "TeX",
    ".xml": "XML",
    ".xsl": "XSLT",
    ".xslt": "XSLT",
}

IGNORED_FILE_SUFFIXES = (
    ".min.js",
    ".min.css",
    ".map",
)


# Détection Unreal en plusieurs couches.
#
# Le format binaire .uasset varie entre UE4/UE5 et leurs versions. Plutôt que
# de prétendre le désérialiser complètement, on combine des indices de niveaux
# de confiance différents :
#   1) noms de classes/signatures trouvés dans le package ;
#   2) conventions de nommage Unreal ;
#   3) organisation des dossiers ;
#   4) lecture binaire approfondie si l'asset reste indéterminé ;
#   5) fallback honnête "Generic Unreal Asset".
#
# Les signatures les plus spécifiques sont placées avant les génériques afin
# d'éviter les collisions : MaterialInstance avant Material, MediaTexture avant
# Texture, FoliageType_InstancedStaticMesh avant StaticMesh, etc.
UASSET_INITIAL_SCAN_BYTES = 512 * 1024
UASSET_MAX_SCAN_BYTES = 2 * 1024 * 1024

UNREAL_ASSET_SIGNATURES = (
    ("Widget Blueprint", (
        "WidgetBlueprintGeneratedClass",
        "WidgetBlueprint",
        "UserWidget",
    )),
    ("Animation Blueprint", (
        "AnimBlueprintGeneratedClass",
        "AnimBlueprint",
    )),
    ("Blueprint", (
        "BlueprintGeneratedClass",
        "BlueprintCore",
        "Blueprint",
    )),

    ("Material Instance", (
        "MaterialInstanceConstant",
        "MaterialInstanceDynamic",
        "MaterialInstance",
    )),
    ("Material Parameter Collection", (
        "MaterialParameterCollection",
    )),
    ("Material Function", (
        "MaterialFunctionMaterialLayerBlend",
        "MaterialFunctionMaterialLayer",
        "MaterialFunctionInstance",
        "MaterialFunction",
    )),
    ("Physical Material", (
        "PhysicalMaterial",
    )),
    ("Subsurface Profile", (
        "SubsurfaceProfile",
    )),

    ("Render Target", (
        "TextureRenderTargetCube",
        "TextureRenderTarget2D",
        "CanvasRenderTarget2D",
        "TextureRenderTarget",
    )),
    ("Media Texture", (
        "MediaTexture",
    )),
    ("Material", (
        "MaterialExpression",
        "MaterialInterface",
        "Material",
    )),
    ("Texture", (
        "Texture2DArray",
        "TextureCube",
        "Texture2D",
        "VirtualTexture",
        "Texture",
    )),

    ("Foliage Type", (
        "FoliageType_InstancedStaticMesh",
        "FoliageType",
    )),
    ("Static Mesh", (
        "StaticMesh",
    )),
    ("Skeletal Mesh", (
        "SkeletalMesh",
    )),
    ("Skeleton", (
        "Skeleton",
    )),
    ("Physics Asset", (
        "PhysicsAsset",
    )),

    ("Animation Montage", (
        "AnimMontage",
    )),
    ("Animation Sequence", (
        "AnimSequence",
    )),
    ("Blend Space", (
        "BlendSpace1D",
        "BlendSpace",
    )),
    ("Pose Asset", (
        "PoseAsset",
    )),
    ("Camera Animation", (
        "CameraAnimationSequence",
        "CameraAnim",
    )),
    ("Animation", (
        "AnimationAsset",
    )),

    ("Niagara System", (
        "NiagaraSystem",
    )),
    ("Niagara Emitter", (
        "NiagaraEmitter",
    )),
    ("Niagara Script", (
        "NiagaraScript",
    )),
    ("Particle System", (
        "ParticleSystem",
    )),

    ("MetaSound", (
        "MetaSoundSource",
        "MetaSoundPatch",
    )),
    ("Sound Cue", (
        "SoundCue",
    )),
    ("Sound Wave", (
        "SoundWave",
    )),
    ("Audio", (
        "SoundBase",
        "SoundClass",
        "SoundMix",
        "SoundConcurrency",
    )),

    ("Data Table", (
        "DataTable",
    )),
    ("Curve Table", (
        "CurveTable",
    )),
    ("Primary Data Asset", (
        "PrimaryDataAsset",
    )),
    ("Data Asset", (
        "DataAsset",
    )),
    ("Level Sequence", (
        "LevelSequence",
    )),

    ("Behavior Tree", (
        "BehaviorTree",
    )),
    ("Blackboard", (
        "BlackboardData",
    )),
    ("Environment Query", (
        "EnvQuery",
    )),

    ("Landscape", (
        "LandscapeGrassType",
        "LandscapeLayerInfoObject",
    )),

    ("Media Source", (
        "FileMediaSource",
        "StreamMediaSource",
        "MediaSource",
    )),
    ("Media Player", (
        "MediaPlayer",
    )),

    ("Paper2D Sprite", (
        "PaperSprite",
    )),
    ("Paper2D Flipbook", (
        "PaperFlipbook",
    )),

    ("Font Face", (
        "FontFace",
    )),
    ("Font", (
        "Font",
    )),

    ("User Defined Struct", (
        "UserDefinedStruct",
    )),
    ("User Defined Enum", (
        "UserDefinedEnum",
    )),
    ("Curve", (
        "CurveLinearColor",
        "CurveVector",
        "CurveFloat",
        "CurveBase",
    )),

    ("Input Mapping Context", (
        "InputMappingContext",
    )),
    ("Input Action", (
        "InputAction",
    )),

    ("Gameplay Ability", (
        "GameplayAbility",
    )),
    ("Gameplay Effect", (
        "GameplayEffect",
    )),
    ("Gameplay Cue", (
        "GameplayCueNotify",
    )),
)

# Common Unreal naming conventions. Specific/long prefixes go first.
UNREAL_FILENAME_PREFIXES = (
    ("WBP_", "Widget Blueprint"),
    ("ABP_", "Animation Blueprint"),
    ("BPI_", "Blueprint"),
    ("BPF_", "Blueprint"),
    ("BP_", "Blueprint"),

    ("MI_", "Material Instance"),
    ("MPC_", "Material Parameter Collection"),
    ("MF_", "Material Function"),
    ("PM_", "Physical Material"),
    ("M_", "Material"),

    ("RT_", "Render Target"),
    ("T_", "Texture"),

    ("SM_", "Static Mesh"),
    ("SKEL_", "Skeleton"),
    ("SK_", "Skeletal Mesh"),
    ("PHYS_", "Physics Asset"),
    ("PA_", "Physics Asset"),

    ("AM_", "Animation Montage"),
    ("AB_", "Animation Blueprint"),
    ("BS_", "Blend Space"),
    ("POSE_", "Pose Asset"),
    ("A_", "Animation Sequence"),

    ("NS_", "Niagara System"),
    ("NE_", "Niagara Emitter"),
    ("N_", "Niagara System"),
    ("PS_", "Particle System"),

    ("MS_", "MetaSound"),
    ("SC_", "Sound Cue"),
    ("SW_", "Sound Wave"),
    ("S_", "Audio"),

    ("DT_", "Data Table"),
    ("CT_", "Curve Table"),
    ("PDA_", "Primary Data Asset"),
    ("DA_", "Data Asset"),
    ("LS_", "Level Sequence"),

    ("BT_", "Behavior Tree"),
    ("BB_", "Blackboard"),
    ("EQS_", "Environment Query"),

    ("FT_", "Foliage Type"),
    ("SSP_", "Subsurface Profile"),

    ("MP_", "Media Player"),
    ("MT_", "Media Texture"),

    ("SPR_", "Paper2D Sprite"),
    ("FB_", "Paper2D Flipbook"),
    ("FNT_", "Font"),

    ("ST_", "User Defined Struct"),
    ("E_", "User Defined Enum"),
    ("C_", "Curve"),

    ("IMC_", "Input Mapping Context"),
    ("IA_", "Input Action"),

    ("GA_", "Gameplay Ability"),
    ("GE_", "Gameplay Effect"),
    ("GC_", "Gameplay Cue"),
)

# Directory names are deliberately conservative. Generic folders such as
# "Meshes" are not enough to decide Static vs Skeletal.
UNREAL_PATH_HINTS = (
    (("widget", "widgets", "umg"), "Widget Blueprint"),
    (("blueprint", "blueprints"), "Blueprint"),
    (("materialinstance", "materialinstances", "materials/instances"), "Material Instance"),
    (("material", "materials"), "Material"),
    (("texture", "textures"), "Texture"),
    (("staticmesh", "staticmeshes", "meshes/static"), "Static Mesh"),
    (("skeletalmesh", "skeletalmeshes", "meshes/skeletal"), "Skeletal Mesh"),
    (("animation", "animations", "anim"), "Animation"),
    (("niagara", "fx/niagara"), "Niagara System"),
    (("audio", "sound", "sounds", "sfx"), "Audio"),
    (("datatable", "datatables"), "Data Table"),
    (("dataasset", "dataassets"), "Data Asset"),
    (("sequence", "sequences", "cinematics"), "Level Sequence"),
    (("particle", "particles", "fx/cascade"), "Particle System"),
    (("behavior", "ai/behavior"), "Behavior Tree"),
    (("blackboard", "ai/blackboard"), "Blackboard"),
    (("foliage",), "Foliage Type"),
)


def _contains_unreal_token(data: bytes, token: str) -> bool:
    if not token:
        return False

    ascii_token = token.encode("ascii", errors="ignore").lower()
    utf16_token = token.encode("utf-16le", errors="ignore").lower()
    lowered = data.lower()

    return (
        (ascii_token and ascii_token in lowered)
        or (utf16_token and utf16_token in lowered)
    )


def _classify_uasset_bytes(data: bytes) -> str | None:
    for asset_type, tokens in UNREAL_ASSET_SIGNATURES:
        if any(_contains_unreal_token(data, token) for token in tokens):
            return asset_type
    return None


def _classify_uasset_filename(path: Path) -> str | None:
    stem_upper = path.stem.upper()

    for prefix, asset_type in UNREAL_FILENAME_PREFIXES:
        if stem_upper.startswith(prefix):
            return asset_type

    return None


def _classify_uasset_path(path: Path) -> str | None:
    parts = [part.casefold() for part in path.parts[:-1]]
    normalized = "/".join(parts)

    for hints, asset_type in UNREAL_PATH_HINTS:
        for hint in hints:
            folded = hint.casefold()
            if "/" in folded:
                if folded in normalized:
                    return asset_type
            elif any(part == folded or folded in part for part in parts):
                return asset_type

    return None


def detect_unreal_asset_type(path: Path) -> str | None:
    suffix = path.suffix.casefold()

    if suffix == ".umap":
        return "Map"

    if suffix != ".uasset":
        return None

    # Layer 1: fast binary scan. This is the strongest evidence.
    try:
        with path.open("rb") as handle:
            data = handle.read(UASSET_INITIAL_SCAN_BYTES)
            detected = _classify_uasset_bytes(data)
            if detected:
                return detected

            # Layer 2: cheap naming/path heuristics before doing more I/O.
            detected = _classify_uasset_filename(path)
            if detected:
                return detected

            detected = _classify_uasset_path(path)
            if detected:
                return detected

            # Layer 3: deeper scan only for unresolved assets.
            while len(data) < UASSET_MAX_SCAN_BYTES:
                remaining = UASSET_MAX_SCAN_BYTES - len(data)
                if remaining <= 0:
                    break

                chunk = handle.read(min(512 * 1024, remaining))
                if not chunk:
                    break

                data += chunk
                detected = _classify_uasset_bytes(data)
                if detected:
                    return detected

    except OSError:
        # We can still try cheap heuristics if the binary cannot be opened.
        detected = _classify_uasset_filename(path)
        if detected:
            return detected

        detected = _classify_uasset_path(path)
        if detected:
            return detected

    # No precise evidence. Keep it visible without inventing a false type.
    return "Generic Unreal Asset"


@dataclass
class ProjectCandidate:
    name: str
    path: Path


def is_root_ignored(name: str) -> bool:
    folded = name.casefold()
    config = _scanner_config()
    names = _configured_names("root_ignored_names", ROOT_IGNORED_NAMES, config)
    prefixes = _configured_names("root_ignored_prefixes", ROOT_IGNORED_PREFIXES, config)

    if folded in ignored_dir_names() or folded in {item.casefold() for item in names}:
        return True

    return any(
        folded.startswith(prefix.casefold())
        for prefix in prefixes
    )


def list_projects(root: Path) -> tuple[list[ProjectCandidate], list[str]]:
    projects: list[ProjectCandidate] = []
    ignored: list[str] = []

    with os.scandir(root) as entries:
        for entry in entries:
            try:
                if not entry.is_dir(follow_symlinks=False):
                    continue
            except OSError:
                continue

            if is_root_ignored(entry.name):
                ignored.append(entry.name)
                continue

            projects.append(ProjectCandidate(entry.name, Path(entry.path)))

    projects.sort(key=lambda p: p.name.casefold())
    ignored.sort(key=str.casefold)
    return projects, ignored


def detect_language(filename: str) -> str | None:
    lower = filename.casefold()

    if lower.endswith(IGNORED_FILE_SUFFIXES):
        return None

    if lower in EXACT_FILENAMES:
        return EXACT_FILENAMES[lower]

    return EXTENSIONS.get(Path(filename).suffix.casefold())


def scan_project(project_path: Path) -> dict:
    totals: dict[str, int] = defaultdict(int)
    unreal_totals: dict[str, int] = defaultdict(int)
    unreal_counts: dict[str, int] = defaultdict(int)
    source_files = 0
    errors = 0

    excluded_dirs = ignored_dir_names()

    def onerror(_: OSError) -> None:
        nonlocal errors
        errors += 1

    for current_root, dirs, files in os.walk(
        project_path,
        topdown=True,
        onerror=onerror,
        followlinks=False,
    ):
        dirs[:] = [
            d for d in dirs
            if d.casefold() not in excluded_dirs
        ]

        current = Path(current_root)

        for filename in files:
            language = detect_language(filename)
            if not language:
                continue

            full_path = current / filename

            try:
                if full_path.is_symlink():
                    continue
                size = full_path.stat().st_size
            except OSError:
                errors += 1
                continue

            totals[language] += size
            source_files += 1

            if full_path.suffix.casefold() in {".uasset", ".umap"}:
                asset_type = detect_unreal_asset_type(full_path)
                if asset_type:
                    unreal_totals[asset_type] += size
                    unreal_counts[asset_type] += 1

    total_bytes = sum(totals.values())

    languages = []
    for language, byte_count in sorted(
        totals.items(),
        key=lambda item: (-item[1], item[0].casefold()),
    ):
        percent = (byte_count / total_bytes * 100.0) if total_bytes else 0.0
        languages.append(
            {
                "name": language,
                "bytes": byte_count,
                "percent": round(percent, 2),
            }
        )

    unreal_total_bytes = sum(unreal_totals.values())
    unreal_assets = []
    for asset_type, byte_count in sorted(
        unreal_totals.items(),
        key=lambda item: (-item[1], item[0].casefold()),
    ):
        percent = (
            byte_count / unreal_total_bytes * 100.0
            if unreal_total_bytes
            else 0.0
        )
        unreal_assets.append(
            {
                "name": asset_type,
                "count": unreal_counts[asset_type],
                "bytes": byte_count,
                "percent": round(percent, 2),
            }
        )

    warning = None
    if errors:
        warning = f"{errors} fichier(s) ou dossier(s) inaccessible(s)"

    return {
        "total_bytes": total_bytes,
        "source_files": source_files,
        "languages": languages,
        "unreal_assets": unreal_assets,
        "last_scanned_at": datetime.now(timezone.utc).isoformat(),
        "scan_error": warning,
    }
