"""
services/settings_service.py — Envoltorio tipado sobre QSettings.

Las preferencias propias de Filesystem Studio; las comunes (tema, formato de exportación, rutas de
reportes y último directorio) viven en gui_comun.ajustes.AjustesBase.
Los valores por defecto de exclusiones provienen de los config de los
scripts originales (proyect_tree + hardlinks-creator), unificados aquí
en un único perfil.
"""

import os

from gui_comun.ajustes import AjustesBase
from fs_app.utils.paths import DOCS_ROOT, REPORTS_DIR

# Unión de DEFAULT_EXCLUDE_DIRS (proyect_tree) y DEFAULT_EXCLUDED_DIRS
# (hardlinks-creator) — antes vivían duplicadas y desincronizadas.
DEFAULT_EXCLUDE_DIRS = [
    ".git", ".github", ".vscode", ".idea", ".obsidian", ".quarto",
    "_site", "_freeze", "_extensions", "_partials", "site_libs",
    "node_modules", "__pycache__", ".pytest_cache",
    "build", "log", "output", "temp",
    ".Rproj.user", "index_cache", "__MACOSX",
]

DEFAULT_EXCLUDE_FILES = [
    "*.aux", "*.log", "*.out", "*.toc", "*.bbl", "*.blg", "*.synctex.gz",
    "*.fff", "*.ttt", "*.fls", "*.fdb_latexmk",
    "*.pyc", "*.pyo", "*.egg-info", "*.ipynb_checkpoints",
    ".DS_Store", "Thumbs.db", ".Rhistory", ".RData",
    "estructura.txt",
]

DEFAULT_DEPTH = 6
DEFAULT_EXPORT_FORMAT = "csv"
DEFAULT_LANGUAGE = "es"


class SettingsService(AjustesBase):
    DEFAULT_EXPORT_FORMAT = DEFAULT_EXPORT_FORMAT
    REPORTS_DIR = REPORTS_DIR

    # ------------------------------------------------------------ exclusiones
    def exclude_dirs(self) -> list[str]:
        return self._get_list("defaults/exclude_dirs", DEFAULT_EXCLUDE_DIRS)

    def set_exclude_dirs(self, dirs: list[str]) -> None:
        self._set_list("defaults/exclude_dirs", dirs)

    def exclude_files(self) -> list[str]:
        return self._get_list("defaults/exclude_files", DEFAULT_EXCLUDE_FILES)

    def set_exclude_files(self, patterns: list[str]) -> None:
        self._set_list("defaults/exclude_files", patterns)

    # ------------------------------------------------------------- generales
    def default_depth(self) -> int:
        return int(self._s.value("defaults/depth", DEFAULT_DEPTH))

    def set_default_depth(self, depth: int) -> None:
        self._s.setValue("defaults/depth", depth)

    def language(self) -> str:
        return str(self._s.value("ui/language", DEFAULT_LANGUAGE))

    def set_language(self, lang: str) -> None:
        self._s.setValue("ui/language", lang)

    def thread_count(self) -> int:
        default = max(2, (os.cpu_count() or 4) // 2)
        return int(self._s.value("performance/threads", default))

    def set_thread_count(self, count: int) -> None:
        self._s.setValue("performance/threads", count)

    # ----------------------------------------------------------------- rutas
    def favorite_paths(self) -> list[str]:
        return self._get_list("paths/favorites", [str(DOCS_ROOT)])

    def set_favorite_paths(self, paths: list[str]) -> None:
        self._set_list("paths/favorites", paths)

    def add_favorite(self, path: str) -> None:
        favs = self.favorite_paths()
        if path not in favs:
            favs.append(path)
            self.set_favorite_paths(favs)

    def temp_dir(self) -> str:
        import tempfile
        return str(self._s.value("paths/temp_dir", tempfile.gettempdir()))

    def set_temp_dir(self, path: str) -> None:
        self._s.setValue("paths/temp_dir", path)
