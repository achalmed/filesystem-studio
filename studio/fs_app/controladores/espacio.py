"""fs_app/controladores/espacio.py — la carpeta de análisis y lo transversal: las favoritas, el historial (Actividad),
el resumen y las acciones sobre una ruta (abrir con su aplicación y mostrar en Dolphin con el `Escritorio` de
gui-comun 3.0, terminal, portapapeles). Reingeniería 2026-11-02: ya no hay «herramienta activa»; los instrumentos
son de la ventana.
"""

from __future__ import annotations

import os
import shutil
import subprocess

from gui_comun.escritorio import Escritorio
from gui_comun.modelos import ModeloLista
from gui_comun.qt import QGuiApplication, QObject, Property, Signal, Slot

from fs_app.services import info_service

class Espacio(QObject):
    carpetaCambiada = Signal()
    favoritasCambiadas = Signal()
    resumenCambiado = Signal()
    contextoCambiado = Signal()
    aviso = Signal(str, str)                 # texto, tipo

    def __init__(self, settings, history, consola, parent=None):
        super().__init__(parent)
        self.settings, self.history, self.consola = settings, history, consola
        self._carpeta = ""
        self._contexto = ""
        self._resumen = ""
        self._actividad = ModeloLista(("cuando", "modulo", "descripcion", "ruta"), parent=self)
        self.escritorio = Escritorio(parent=self)     # 3.0: abrir con su aplicación, mostrar en Dolphin (errores: los de la app)
        self.recargarActividad()
        inicial = settings.last_directory()
        self.fijarCarpeta(inicial if os.path.isdir(inicial) else os.path.expanduser("~"))

    # ------------------------------------------------------------ carpeta
    @Property(str, notify=carpetaCambiada)
    def carpeta(self) -> str:
        return self._carpeta

    @Property(str, notify=carpetaCambiada)
    def carpetaCorta(self) -> str:
        """La carpeta con `~` en vez de la carpeta personal (lo que se muestra)."""
        casa = os.path.expanduser("~")
        return "~" + self._carpeta[len(casa):] if self._carpeta.startswith(casa + os.sep) else self._carpeta

    @Property(str, notify=carpetaCambiada)
    def nombreCarpeta(self) -> str:
        return os.path.basename(self._carpeta.rstrip("/")) or self._carpeta

    @Slot(str, result=str)
    def fijarCarpeta(self, ruta: str) -> str:
        """Cambia la carpeta de trabajo; devuelve el error si no es una carpeta (y no cambia nada)."""
        ruta = os.path.abspath(os.path.expanduser(ruta.strip())) if ruta.strip() else ""
        if not ruta or not os.path.isdir(ruta):
            return f"No es una carpeta: {ruta or '(vacío)'}"
        if ruta == self._carpeta:
            return ""
        self._carpeta = ruta
        self.settings.set_last_directory(ruta)
        self.carpetaCambiada.emit()
        self.favoritasCambiadas.emit()
        self._calcular_resumen()
        return ""

    @Slot()
    def subir(self) -> None:
        padre = os.path.dirname(self._carpeta.rstrip("/")) or "/"
        self.fijarCarpeta(padre)

    @Slot()
    def inicio(self) -> None:
        self.fijarCarpeta(os.path.expanduser("~"))

    def _calcular_resumen(self) -> None:
        n = info_service.contar(self._carpeta, ocultos=False)
        disco = info_service.espacio(self._carpeta)
        partes = [self._carpeta, f"{n} elementos"]
        if disco:
            partes.append(disco["texto"])
        self._resumen = " · ".join(partes)
        self.resumenCambiado.emit()

    @Property(str, notify=resumenCambiado)
    def resumen(self) -> str:
        return self._resumen

    @Property(str, notify=contextoCambiado)
    def contexto(self) -> str:
        return self._contexto

    @Slot(str)
    def fijarContexto(self, texto: str) -> None:
        if texto != self._contexto:
            self._contexto = texto
            self.contextoCambiado.emit()

    # ---------------------------------------------------------- favoritas
    @Property("QVariantList", notify=favoritasCambiadas)
    def favoritas(self) -> list:
        return [{"nombre": "fav:" + r, "texto": os.path.basename(r.rstrip("/")) or r, "icono": "folder-favorites", "ruta": r}
                for r in self.settings.favorite_paths()]

    @Property(bool, notify=favoritasCambiadas)
    def esFavorita(self) -> bool:
        return self._carpeta in self.settings.favorite_paths()

    @Slot()
    def alternarFavorita(self) -> None:
        self.alternarFavoritaDe(self._carpeta)

    @Slot(str)
    def alternarFavoritaDe(self, ruta: str) -> None:
        favs = self.settings.favorite_paths()
        if ruta in favs:
            favs.remove(ruta)
            self.consola.registrar("info", f"Favorita quitada: {ruta}")
        else:
            favs.append(ruta)
            self.consola.registrar("ok", f"Favorita añadida: {ruta}")
        self.settings.set_favorite_paths(favs)
        self.favoritasCambiadas.emit()

    # ----------------------------------------------------------- historial
    actividad = Property(QObject, lambda self: self._actividad, constant=True)

    @Slot()
    def recargarActividad(self) -> None:
        self._actividad.poner([{"cuando": o["when"], "modulo": o["module"], "descripcion": o["description"], "ruta": o.get("path", "")}
                               for o in self.history.recent_operations(40)])

    def registrar(self, modulo: str, descripcion: str, ruta: str | None = None) -> None:
        self.history.add_operation(modulo, descripcion, ruta)
        self.consola.registrar("ok", f"{modulo}: {descripcion}" + (f" · {ruta}" if ruta else ""))
        self.recargarActividad()

    # ------------------------------------------------------- sobre una ruta
    def _ruta(self, ruta: str) -> str:
        return ruta or self._carpeta

    @Slot(str)
    def abrir(self, ruta: str) -> None:
        """Abre un archivo o carpeta con la aplicación que el escritorio le asocia (gui-comun 3.0, `Escritorio`)."""
        ruta = self._ruta(ruta)
        if self.escritorio.abrirConAplicacion(ruta):
            self.consola.registrar("info", f"Abierto con su aplicación: {ruta}")

    @Slot(str)
    def abrirDolphin(self, ruta: str) -> None:
        """Muestra la ruta en Dolphin, señalada (`dolphin --select`); sin Dolphin, abre su carpeta."""
        self.escritorio.mostrarEnDolphin(self._ruta(ruta))

    @Slot(str)
    def abrirTerminal(self, ruta: str) -> None:
        ruta = self._ruta(ruta)
        carpeta = ruta if os.path.isdir(ruta) else os.path.dirname(ruta)
        if not os.path.isdir(carpeta):
            return
        if shutil.which("konsole"):
            subprocess.Popen(["konsole", "--workdir", carpeta])
        elif shutil.which("x-terminal-emulator"):
            subprocess.Popen(["x-terminal-emulator"], cwd=carpeta)
        else:
            self.aviso.emit("No se encontró un emulador de terminal (konsole).", "aviso")

    @Slot(str)
    def copiarRuta(self, ruta: str) -> None:
        ruta = self._ruta(ruta)
        QGuiApplication.clipboard().setText(ruta)
        self.consola.registrar("info", f"Ruta copiada: {ruta}")

    # --------------------------------------------------------------- paleta
    def entradas_paleta(self, texto: str) -> list[dict]:
        """«Carpeta favorita: <nombre>» para la paleta de órdenes (los instrumentos ya están como acciones)."""
        salida = []
        for r in self.settings.favorite_paths():
            salida.append({"nombre": f"fav.{r}", "texto": f"Carpeta favorita: {os.path.basename(r.rstrip('/')) or r}",
                           "grupo": "Favoritas", "icono": "folder-favorites", "ejecutar": lambda r=r: self.fijarCarpeta(r)})
        return salida
