"""
fs_app/utils/paths.py — Rutas canónicas de Filesystem Studio.

Las propias (ui/, resources/, reports/) cuelgan de la carpeta del studio; las de los backends salen de
comun.rutas, es decir, de SCRIPTS_LINUX de core/env, nunca de una ruta relativa.
"""

from pathlib import Path

from comun import rutas

PROJECT_ROOT = Path(__file__).resolve().parents[2]       # gui-suites/filesystem
APP_DIR = PROJECT_ROOT / "fs_app"
UI_DIR = APP_DIR / "ui"
RESOURCES_DIR = PROJECT_ROOT / "resources"
ICONS_DIR = RESOURCES_DIR / "icons"
THEMES_DIR = RESOURCES_DIR / "themes"
REPORTS_DIR = PROJECT_ROOT / "reports"                    # ignorado por git
DOCS_ROOT = rutas.docs_root()

BACKEND_TREE = rutas.backend("filesystem", "tree")
BACKEND_COUNT = rutas.backend("filesystem", "count")
BACKEND_FOLDERS = rutas.backend("filesystem", "folders")
BACKEND_HL_CREATOR = rutas.backend("filesystem", "hl_creator")
BACKEND_HL_DETECTOR = rutas.backend("filesystem", "hl_detector")
