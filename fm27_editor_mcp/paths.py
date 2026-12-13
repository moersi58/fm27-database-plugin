"""Cross-platform path discovery for FM27, Editor 27, and local caches.

Single source of truth for install directories, user editor-data folders, and
generated cache files. Every path can be overridden via environment variables;
nothing hardcodes a username or machine-specific mount point.
"""
from __future__ import annotations

import json
import os
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

GAME_APP_ID = "4530370"
EDITOR_APP_ID = "4530470"
GAME_FOLDER_NAME = "Football Manager 27"
EDITOR_FOLDER_NAME = "Football Manager 27 Editor"
EDITOR_DATA_SUBDIR = "editor data"
DEFAULT_DB_VERSION = "2700"
DEFAULT_DB_SUBDIR = "2700_fm"

_VDF_PATH_RE = re.compile(r'"path"\s+"([^"]+)"')


def _platform() -> str:
    if sys.platform.startswith("win"):
        return "windows"
    if sys.platform == "darwin":
        return "macos"
    return "linux"


def _default_steam_roots() -> list[Path]:
    env_steam = os.environ.get("FM27_STEAM_DIR")
    if env_steam:
        return [Path(env_steam).expanduser()]
    home = Path.home()
    plat = _platform()
    if plat == "windows":
        candidates = []
        for env_key in ("ProgramFiles(x86)", "ProgramFiles"):
            base = os.environ.get(env_key)
            if base:
                candidates.append(Path(base) / "Steam")
        candidates.extend([Path("C:/Program Files (x86)/Steam"), Path("C:/Program Files/Steam")])
        return candidates
    if plat == "macos":
        return [home / "Library" / "Application Support" / "Steam"]
    return [
        home / ".local" / "share" / "Steam",
        home / ".steam" / "steam",
        home / ".var" / "app" / "com.valvesoftware.Steam" / ".local" / "share" / "Steam",
        home / "snap" / "steam" / "common" / ".local" / "share" / "Steam",
    ]


def steam_dir() -> Path:
    """Return the active Steam install root (existing if found, else default)."""
    roots = _default_steam_roots()
    for r in roots:
        if r.exists():
            return r
    return roots[0]


def steam_library_roots() -> list[Path]:
    """Return all Steam library roots discovered from libraryfolders.vdf."""
    seen: set[str] = set()
    libs: list[Path] = []

    def _add(p: Path) -> None:
        key = str(p)
        if key not in seen:
            seen.add(key)
            libs.append(p)

    for root in _default_steam_roots():
        if root.exists():
            _add(root)
            vdf = root / "steamapps" / "libraryfolders.vdf"
            if vdf.is_file():
                text = vdf.read_text(encoding="utf-8", errors="replace")
                for m in _VDF_PATH_RE.finditer(text):
                    raw = m.group(1).replace("\\\\", "\\")
                    _add(Path(raw))
    if not libs:
        _add(steam_dir())
    return libs


def _find_in_steam_common(folder_name: str) -> Path:
    libs = steam_library_roots()
    for lib in libs:
        cand = lib / "steamapps" / "common" / folder_name
        if cand.exists():
            return cand
    return libs[0] / "steamapps" / "common" / folder_name


def _find_compatdata(app_id: str) -> Path:
    libs = steam_library_roots()
    for lib in libs:
        cand = lib / "steamapps" / "compatdata" / app_id
        if cand.exists():
            return cand
    return libs[0] / "steamapps" / "compatdata" / app_id


def game_dir() -> Path:
    env = os.environ.get("FM27_GAME_DIR")
    if env:
        return Path(env).expanduser()
    return _find_in_steam_common(GAME_FOLDER_NAME)


def editor_dir() -> Path:
    env = os.environ.get("FM27_EDITOR_DIR")
    if env:
        return Path(env).expanduser()
    return _find_in_steam_common(EDITOR_FOLDER_NAME)


def editor_exe() -> Path:
    env = os.environ.get("FM27_EDITOR_EXE")
    if env:
        return Path(env).expanduser()
    ed = editor_dir()
    if _platform() == "macos":
        for rel in (
            "Editor.app/Contents/MacOS/Editor",
            "editor.app/Contents/MacOS/editor",
            "Football Manager 27 Editor.app/Contents/MacOS/Editor",
        ):
            cand = ed / rel
            if cand.exists():
                return cand
    return ed / "editor.exe"


def _documents_dir() -> Path:
    """The Documents folder; on Windows it can be moved, for example into OneDrive."""
    fallback = Path.home() / "Documents"
    if not sys.platform.startswith("win"):
        return fallback
    import winreg
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER,
                            r"Software\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders") as key:
            value = winreg.QueryValueEx(key, "Personal")[0]
    except OSError:
        return fallback
    if value.lower() == r"%userprofile%\documents":
        return fallback
    return Path(os.path.expandvars(value))


def _si_user_root(app_id: str, product_name: str, appdata: bool = False) -> Path:
    plat = _platform()
    home = Path.home()
    if plat == "windows":
        if appdata:
            local = Path(os.environ.get("LOCALAPPDATA", str(home / "AppData" / "Local")))
            return local / "Sports Interactive" / product_name
        return _documents_dir() / "Sports Interactive" / product_name
    if plat == "macos":
        return home / "Library" / "Application Support" / "Sports Interactive" / product_name
    pfx_user = _find_compatdata(app_id) / "pfx" / "drive_c" / "users" / "steamuser"
    if appdata:
        return pfx_user / "AppData" / "Local" / "Sports Interactive" / product_name
    return pfx_user / "Documents" / "Sports Interactive" / product_name


def configured_user_dir(app_id: str, product_name: str) -> Path | None:
    """User folder the game or editor itself has stored in its preferences."""
    prefs = _si_user_root(app_id, product_name, appdata=True) / "Preferences"
    found = sorted(prefs.glob("version */user_data_location.xml"),
                   key=lambda p: p.stat().st_mtime, reverse=True)
    for path in found:
        try:
            node = ET.fromstring(path.read_bytes()).find("string[@id='value']")
        except (OSError, ET.ParseError):
            continue
        value = node.get("value", "") if node is not None else ""
        if value and Path(value).is_dir():
            return Path(value)
    return None


def _last_game_folder_file() -> Path:
    return cache_file("game_folder.txt")


def game_folder_candidates() -> list[dict]:
    """Possible game user folders, the most likely one first and marked recommended."""
    found: list[tuple[Path, str]] = []
    configured = configured_user_dir(GAME_APP_ID, "Football Manager 27")
    if configured:
        found.append((configured, "set in the game"))
    memory = _last_game_folder_file()
    if memory.is_file():
        found.append((Path(memory.read_text(encoding="utf-8").strip()), "used last time"))
    found.append((_si_user_root(GAME_APP_ID, "Football Manager 27"), "default in Documents"))
    out: list[dict] = []
    seen: set[str] = set()
    for folder, source in found:
        key = os.path.normcase(os.path.abspath(folder))
        if key in seen or not folder.is_dir():
            continue
        seen.add(key)
        data = folder / EDITOR_DATA_SUBDIR
        out.append({"path": str(folder), "source": source,
                    "fmf_files": len(list(data.glob("*.fmf"))), "recommended": not out})
    return out


def game_folder_chosen() -> str:
    """The folder chosen for this session (or set by the user's environment), else ''."""
    data = os.environ.get("FM27_GAME_DATA_DIR")
    if data:
        return str(Path(data).expanduser().parent)
    return os.environ.get("FM27_GAME_USER_DIR", "")


def choose_game_folder(path: str) -> Path:
    """Select the game user folder for this session and remember it as a suggestion."""
    folder = Path(path.strip().strip('"')).expanduser()
    if folder.name.lower() == EDITOR_DATA_SUBDIR:
        folder = folder.parent
    markers = (EDITOR_DATA_SUBDIR, "games", "graphics", "tactics")
    if not any((folder / name).is_dir() for name in markers):
        raise ValueError(f"{folder} does not look like the game's user folder (no 'editor data' or 'games' in it)")
    os.environ["FM27_GAME_USER_DIR"] = str(folder)
    memory = _last_game_folder_file()
    memory.parent.mkdir(parents=True, exist_ok=True)
    memory.write_text(str(folder), encoding="utf-8")
    return folder


def game_data_dir() -> Path:
    env = os.environ.get("FM27_GAME_DATA_DIR")
    if env:
        return Path(env).expanduser()
    chosen = os.environ.get("FM27_GAME_USER_DIR")
    if chosen:
        return Path(chosen).expanduser() / EDITOR_DATA_SUBDIR
    # Not chosen yet: best guess for status output. Tools that write ask first.
    folder = configured_user_dir(GAME_APP_ID, "Football Manager 27")
    return (folder or _si_user_root(GAME_APP_ID, "Football Manager 27")) / EDITOR_DATA_SUBDIR


def editor_data_dir() -> Path:
    env = os.environ.get("FM27_EDITOR_DATA_DIR")
    if env:
        return Path(env).expanduser()
    folder = configured_user_dir(EDITOR_APP_ID, "Editor 27")
    return (folder or _si_user_root(EDITOR_APP_ID, "Editor 27")) / EDITOR_DATA_SUBDIR


def editor_prefs_dir() -> Path:
    env = os.environ.get("FM27_PREFS_DIR")
    if env:
        return Path(env).expanduser()
    return _si_user_root(EDITOR_APP_ID, "Editor 27", appdata=True) / "Preferences" / "version 2"


def editor_logs_dir() -> Path:
    env = os.environ.get("FM27_LOG_DIR")
    if env:
        return Path(env).expanduser()
    return _si_user_root(EDITOR_APP_ID, "Editor 27", appdata=True) / "Logs"


def game_logs_dir() -> Path:
    env = os.environ.get("FM27_GAME_LOG_DIR")
    if env:
        return Path(env).expanduser()
    return _si_user_root(GAME_APP_ID, "Football Manager 27", appdata=True) / "Logs"


def editor_compat_data_dir() -> Path:
    return _find_compatdata(EDITOR_APP_ID)


def proton_binary() -> Path:
    env = os.environ.get("FM27_PROTON")
    if env:
        return Path(env).expanduser()
    return _find_in_steam_common("Proton - Experimental") / "proton"


def steam_runtime_entry() -> Path:
    env = os.environ.get("FM27_STEAM_RUNTIME")
    if env:
        return Path(env).expanduser()
    return _find_in_steam_common("SteamLinuxRuntime_4") / "_v2-entry-point"


def db_versions_dir() -> Path:
    env = os.environ.get("FM27_DB_VERSIONS_DIR")
    if env:
        return Path(env).expanduser()
    return game_dir() / "shared" / "data" / "database" / "db"


def lang_db_path(base: Path) -> Path:
    """Language database of a version folder; updates ship lang_update_db.dat instead."""
    full = base / "lang_db.dat"
    update = base / "lang_update_db.dat"
    return full if full.exists() or not update.exists() else update


def db_versions() -> list[dict]:
    """Installed FM27 database versions (2700 and later) that can be read, oldest first."""
    root = db_versions_dir()
    found = []
    for folder in sorted(root.iterdir()) if root.is_dir() else []:
        if not folder.name.isdigit() or int(folder.name) < int(DEFAULT_DB_VERSION):
            continue
        base = folder / f"{folder.name}_fm"
        if (base / "client_db.dat").is_file() and lang_db_path(base).is_file():
            found.append({"version": folder.name, "path": str(base),
                          "has_server_db": (base / "server_db.dat").is_file()})
    return found


def base_db_dir() -> Path:
    env = os.environ.get("FM27_BASE_DB_DIR")
    if env:
        return Path(env).expanduser()
    versions = db_versions()
    if len(versions) > 1:
        names = ", ".join(v["version"] for v in versions)
        raise ValueError(
            f"several database versions are installed ({names}): ask the user which one to use, "
            "then call db_version with it (command line: set FM27_BASE_DB_DIR)")
    if versions:
        return Path(versions[0]["path"])
    return db_versions_dir() / DEFAULT_DB_VERSION / DEFAULT_DB_SUBDIR


def editor_fmf_path() -> Path:
    ed = editor_dir()
    for rel in (
        Path("shared") / "data" / "editor.fmf",
        Path("Editor.app") / "Contents" / "Resources" / "shared" / "data" / "editor.fmf",
        Path("editor.app") / "Contents" / "Resources" / "shared" / "data" / "editor.fmf",
    ):
        cand = ed / rel
        if cand.exists():
            return cand
    return ed / "shared" / "data" / "editor.fmf"


def format_fmf_path() -> Path:
    ed = editor_dir()
    for rel in (
        Path("data") / "format.fmf",
        Path("Editor.app") / "Contents" / "Resources" / "data" / "format.fmf",
        Path("editor.app") / "Contents" / "Resources" / "data" / "format.fmf",
    ):
        cand = ed / rel
        if cand.exists():
            return cand
    return ed / "data" / "format.fmf"


def cache_dir() -> Path:
    """User-local directory for generated schema/DB caches and plan journals."""
    env = os.environ.get("FM27_CACHE_DIR")
    if env:
        return Path(env).expanduser()
    plat = _platform()
    home = Path.home()
    if plat == "windows":
        base = Path(os.environ.get("LOCALAPPDATA", str(home / "AppData" / "Local")))
        return base / "fm27-editor-mcp"
    if plat == "macos":
        return home / "Library" / "Caches" / "fm27-editor-mcp"
    xdg = os.environ.get("XDG_CACHE_HOME")
    base = Path(xdg).expanduser() if xdg else (home / ".cache")
    return base / "fm27-editor-mcp"


def cache_file(name: str) -> Path:
    return cache_dir() / name


def source_stamp(version: int, *sources: Path) -> str:
    """Fingerprint of the files a cache was built from.

    Only size and mtime: inode, device and ctime differ between Python versions.
    """
    files: dict[str, object] = {"format": version}
    for path in sources:
        try:
            stat = path.stat()
        except FileNotFoundError:
            files[str(path)] = None
        else:
            files[str(path)] = [stat.st_size, stat.st_mtime_ns]
    return json.dumps(files, sort_keys=True)


def cache_is_current(cache: Path, version: int, *sources: Path) -> bool:
    """True if the cache can be reused. Without the source files it cannot be rebuilt."""
    if not cache.exists():
        return False
    if not all(path.exists() for path in sources):
        return True
    mark = cache.with_name(cache.name + ".source")
    return mark.exists() and mark.read_text(encoding="utf-8") == source_stamp(version, *sources)


def mark_cache(cache: Path, version: int, *sources: Path) -> None:
    cache.with_name(cache.name + ".source").write_text(source_stamp(version, *sources), encoding="utf-8")


def db_index_path() -> Path:
    return cache_file("db_index.sqlite")


def schema_cache_path() -> Path:
    return cache_file("schema_cache.json")


def db_schema_path() -> Path:
    return cache_file("db_schema.json")


def xml_binary_map_path() -> Path:
    return cache_file("xml_binary_map.json")


def fmf_tree_path() -> Path:
    return cache_file("fmf_tree.json")


def field_inventory_path() -> Path:
    return cache_file("field_inventory.json")


def schema_graph_path() -> Path:
    return cache_file("schema_graph.json")


def plans_dir() -> Path:
    return cache_dir() / "plans"


def backups_dir() -> Path:
    return cache_dir() / "backups"


def journal_path() -> Path:
    return cache_dir() / "applied.jsonl"


def lock_path() -> Path:
    return cache_dir() / ".editor.lock"
