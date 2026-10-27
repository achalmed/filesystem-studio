"""
fs_app/utils/paths.py — Rutas canónicas de Filesystem Studio.

Las propias (ui/, resources/, reports/) cuelgan de la carpeta del studio; las de los backends salen de
la raíz de este repo (filesystem-studio): son sus suites de primer nivel, junto a studio/ (sesión 9, 2026-10-27).
La raíz del workspace (DOCS_ROOT) sale de core/env por gui_comun.rutas.
"""

from pathlib import Path

from gui_comun import rutas

PROJECT_ROOT = Path(__file__).resolve().parents[2]       # filesystem-studio/studio
REPO = PROJECT_ROOT.parent                                # filesystem-studio
APP_DIR = PROJECT_ROOT / "fs_app"
UI_DIR = APP_DIR / "ui"
RESOURCES_DIR = PROJECT_ROOT / "resources"
ICONS_DIR = RESOURCES_DIR / "icons"
THEMES_DIR = RESOURCES_DIR / "themes"
REPORTS_DIR = PROJECT_ROOT / "reports"                    # ignorado por git
DOCS_ROOT = rutas.docs_root()

# Backends: suites de primer nivel de este repo. Si uno se mueve, se toca aquí y nada más.
BACKENDS = {
    "tree": "script_proyect_tree",
    "count": "script_count_files_by_extension",
    "folders": "script_create_folders_batch",
    "hl_creator": "script_hardlinks-creator",
    "hl_detector": "script_hardlinks-detector",
}

BACKEND_TREE = REPO / BACKENDS["tree"]
BACKEND_COUNT = REPO / BACKENDS["count"]
BACKEND_FOLDERS = REPO / BACKENDS["folders"]
BACKEND_HL_CREATOR = REPO / BACKENDS["hl_creator"]
BACKEND_HL_DETECTOR = REPO / BACKENDS["hl_detector"]
