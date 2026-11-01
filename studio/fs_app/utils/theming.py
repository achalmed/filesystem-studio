"""
fs_app/utils/theming.py — Tema del studio: el diseño común de gui_comun con el acento de Filesystem Studio (verde).
"""

from PySide6.QtWidgets import QApplication

from gui_comun.diseno import Disenador
from gui_comun.theming import aplicar_tema

ACENTO = "verde"


def apply_theme(app: QApplication, theme: str) -> Disenador:
    return aplicar_tema(app, theme, acento=ACENTO)
