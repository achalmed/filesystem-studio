"""conftest.py — utilidades de las pruebas de filesystem-studio (sesión 9, 2026-10-27; fase 5 QML el 2026-11-02).

Dos clases de prueba:
- en proceso (modelos, controladores, servicios): con el binding del Python que corre pytest (basta QtCore/QtGui) y
  `QT_QPA_PLATFORM=offscreen`; las carpetas de trabajo son temporales (tmp_path);
- en un proceso hijo (cada componente QML, `main.py --smoke`): con el Python del sistema (`/usr/bin/python3`), el
  único cuyo Qt trae Kirigami, y un `XDG_CONFIG_HOME` temporal: QSettings y la caché no tocan la configuración del autor.

    tests/run.sh            # = python3 -m pytest tests --basetemp ~/.cache/pytest/filesystem-studio -p no:cacheprovider
"""

from __future__ import annotations

import importlib.util
import os
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
STUDIO = REPO / "studio"

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
if str(STUDIO) not in sys.path:
    sys.path.insert(0, str(STUDIO))

HAY_BINDING = importlib.util.find_spec("PySide6") is not None or importlib.util.find_spec("PyQt6") is not None
requiere_pyside = pytest.mark.skipif(not HAY_BINDING, reason="sin PySide6 ni PyQt6")
requiere_binding = requiere_pyside

# Variables de core/env que el entorno del autor podría traer exportadas y que apuntarían a lo real.
_VARIABLES_CORE = ("DOCS_ROOT", "INDEX_DIR", "CORE_DIR", "META_DIR", "RESPALDOS_DIR", "GIT_DIR", "GIT_WORK_TREE")


def _python_del_sistema() -> str | None:
    candidato = "/usr/bin/python3"
    if not Path(candidato).is_file():
        return None
    r = subprocess.run([candidato, "-c", "import importlib.util as u; print(bool(u.find_spec('PySide6') or u.find_spec('PyQt6')))"],
                       capture_output=True, text=True)
    return candidato if r.stdout.strip() == "True" else None


PYTHON_SISTEMA = _python_del_sistema()
requiere_sistema = pytest.mark.skipif(PYTHON_SISTEMA is None, reason="sin binding de Qt en /usr/bin/python3 (Kirigami)")


def entorno_gui(tmp_path: Path, **extra: str) -> dict:
    """Entorno de un proceso hijo con GUI: sin pantalla, QSettings y cachés en temporal."""
    env = {k: v for k, v in os.environ.items() if k not in _VARIABLES_CORE}
    env.update({
        "QT_QPA_PLATFORM": "offscreen",
        "XDG_CONFIG_HOME": str(tmp_path / "config"),
        "XDG_CACHE_HOME": str(tmp_path / "cache"),
        "XDG_STATE_HOME": str(tmp_path / "state"),
        "PYTHONDONTWRITEBYTECODE": "1",
        "LC_ALL": "C.UTF-8",
    })
    env.update(extra)
    return env


def correr_python(guion: str, env: dict, *args: str, plazo: int = 120) -> subprocess.CompletedProcess:
    """Corre `guion` con el Python del sistema (el de Kirigami); argv[1] es la carpeta studio/."""
    return subprocess.run([PYTHON_SISTEMA or sys.executable, "-c", guion, str(STUDIO), *args], env=env, capture_output=True,
                          text=True, timeout=plazo)


@pytest.fixture(scope="session")
def app():
    """Una QGuiApplication offscreen para las pruebas en proceso."""
    from gui_comun.qt import QGuiApplication
    instancia = QGuiApplication.instance() or QGuiApplication([sys.argv[0]])
    yield instancia


def arbol_de_prueba(raiz: Path) -> Path:
    """Una carpeta con subcarpetas, archivos de varias extensiones, un oculto y dos pares de hardlinks."""
    (raiz / "docs").mkdir(parents=True)
    (raiz / "src" / "modulo").mkdir(parents=True)
    (raiz / ".oculta").mkdir()
    (raiz / "docs" / "a.md").write_text("# a\n", encoding="utf-8")
    (raiz / "docs" / "b.md").write_text("# b\n", encoding="utf-8")
    (raiz / "src" / "x.py").write_text("print(1)\n", encoding="utf-8")
    (raiz / "src" / "modulo" / "y.py").write_text("print(2)\n", encoding="utf-8")
    (raiz / "README").write_text("sin extensión\n", encoding="utf-8")
    (raiz / ".bashrc").write_text("oculto\n", encoding="utf-8")
    (raiz / "docs" / "_metadata.yml").write_text("igual: sí\n", encoding="utf-8")
    (raiz / "src" / "_metadata.yml").write_text("igual: sí\n", encoding="utf-8")          # duplicado por contenido (no enlazado)
    (raiz / "src" / "modulo" / "_metadata.yml").write_text("igual: sí\n", encoding="utf-8")
    (raiz / "docs" / "enlazado.txt").write_text("hl\n", encoding="utf-8")
    os.link(raiz / "docs" / "enlazado.txt", raiz / "src" / "enlazado.txt")                 # hardlink existente
    return raiz
