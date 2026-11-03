"""fs_app/controladores/ajustes.py — «Configurar Filesystem Studio…»: las preferencias (QSettings) como propiedades
que las páginas de FormCard leen y escriben. Las mismas claves que 1.x; idioma, tema, tamaño de iconos e hilos ya no
se configuran (no hacían nada: `docs/historial/rediseno.md` §7 F5) y quedan sin tocar en el archivo.
"""

from __future__ import annotations

from gui_comun.modelos import ModeloLista
from gui_comun.qt import QObject, Property, Signal, Slot


class Ajustes(QObject):
    cambiado = Signal()
    guardado = Signal()

    def __init__(self, settings, espacio, parent=None):
        super().__init__(parent)
        self.s, self.espacio = settings, espacio
        self._favoritas = ModeloLista(("ruta",), parent=self)
        self.recargarFavoritas()
        espacio.favoritasCambiadas.connect(self.recargarFavoritas)

    profundidad = Property(int, lambda self: self.s.default_depth(), lambda self, v: self.s.set_default_depth(int(v)), notify=cambiado)
    formato = Property(str, lambda self: self.s.export_format(), lambda self, v: self.s.set_export_format(v), notify=cambiado)
    carpetaReportes = Property(str, lambda self: self.s.reports_dir(), lambda self, v: self.s.set_reports_dir(v.strip()), notify=cambiado)
    carpetaTemporal = Property(str, lambda self: self.s.temp_dir(), lambda self, v: self.s.set_temp_dir(v.strip()), notify=cambiado)
    excluirCarpetas = Property(str, lambda self: "\n".join(self.s.exclude_dirs()),
                               lambda self, v: self.s.set_exclude_dirs([l.strip() for l in v.splitlines() if l.strip()]), notify=cambiado)
    excluirArchivos = Property(str, lambda self: "\n".join(self.s.exclude_files()),
                               lambda self, v: self.s.set_exclude_files([l.strip() for l in v.splitlines() if l.strip()]), notify=cambiado)

    favoritas = Property(QObject, lambda self: self._favoritas, constant=True)

    @Slot()
    def recargarFavoritas(self) -> None:
        self._favoritas.poner([{"ruta": r} for r in self.s.favorite_paths()])

    @Slot(str)
    def anadirFavorita(self, ruta: str) -> None:
        if ruta.strip() and ruta not in self.s.favorite_paths():
            self.s.add_favorite(ruta.strip())
            self.espacio.favoritasCambiadas.emit()

    @Slot(int)
    def quitarFavorita(self, i: int) -> None:
        favs = self.s.favorite_paths()
        if 0 <= i < len(favs):
            del favs[i]
            self.s.set_favorite_paths(favs)
            self.espacio.favoritasCambiadas.emit()

    @Slot()
    def guardar(self) -> None:
        self.s._s.sync()
        self.cambiado.emit()
        self.guardado.emit()
