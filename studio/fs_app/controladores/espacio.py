"""fs_app/controladores/espacio.py — la carpeta de trabajo y lo transversal: la herramienta activa, las favoritas,
el historial (Actividad), el resumen de la barra de estado y las acciones sobre una ruta (Dolphin, terminal,
portapapeles). Lo que antes repetían siete páginas (cada una con su campo de carpeta) y el tablero «Inicio».
"""

from __future__ import annotations

import os
import shutil
import subprocess

from gui_comun.modelos import ModeloLista
from gui_comun.qt import QGuiApplication, QObject, Property, Signal, Slot

from fs_app.services import info_service

# nombre, texto, icono, qué hace Ejecutar (F5), qué hace Aplicar (Ctrl+Intro; vacío: no aplica)
HERRAMIENTAS = (
    ("explorar", "Explorar", "folder-open", ("&Releer la carpeta", "view-refresh"), None),
    ("arbol", "Árbol", "view-list-tree", ("&Vista previa del árbol", "view-list-tree"), ("&Guardar estructura en la carpeta", "document-save")),
    ("extensiones", "Extensiones", "office-chart-bar", ("&Escanear extensiones", "system-search"), None),
    ("carpetas", "Carpetas en lote", "folder-new", ("&Planificar las carpetas", "view-list-details"), ("&Crear las carpetas", "folder-new")),
    ("detectar", "Detectar hardlinks", "link", ("&Detectar hardlinks", "system-search"), None),
    ("crear", "Crear hardlinks", "insert-link", ("&Buscar duplicados por contenido", "system-search"), ("Crear los &hard links", "insert-link")),
    ("reportes", "Reportes", "view-list-details", ("&Releer los reportes", "view-refresh"), None),
)
NOMBRES = tuple(h[0] for h in HERRAMIENTAS)


class Espacio(QObject):
    carpetaCambiada = Signal()
    herramientaCambiada = Signal()
    favoritasCambiadas = Signal()
    resumenCambiado = Signal()
    contextoCambiado = Signal()
    aviso = Signal(str, str)                 # texto, tipo

    def __init__(self, settings, history, consola, parent=None):
        super().__init__(parent)
        self.settings, self.history, self.consola = settings, history, consola
        self._carpeta = ""
        self._herramienta = NOMBRES[0]
        self._contexto = ""
        self._resumen = ""
        self._actividad = ModeloLista(("cuando", "modulo", "descripcion", "ruta"), parent=self)
        self.recargarActividad()
        inicial = settings.last_directory()
        self.fijarCarpeta(inicial if os.path.isdir(inicial) else os.path.expanduser("~"))

    # ------------------------------------------------------------ carpeta
    @Property(str, notify=carpetaCambiada)
    def carpeta(self) -> str:
        return self._carpeta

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

    # -------------------------------------------------------- herramienta
    @Property("QVariantList", constant=True)
    def herramientas(self) -> list:
        return [{"nombre": n, "texto": t, "icono": i} for n, t, i, _e, _a in HERRAMIENTAS]

    @Property(str, notify=herramientaCambiada)
    def herramienta(self) -> str:
        return self._herramienta

    @Property(int, notify=herramientaCambiada)
    def indiceHerramienta(self) -> int:
        return NOMBRES.index(self._herramienta)

    @Property(str, notify=herramientaCambiada)
    def textoHerramienta(self) -> str:
        return next(t for n, t, *_r in HERRAMIENTAS if n == self._herramienta)

    @Property(str, notify=herramientaCambiada)
    def iconoHerramienta(self) -> str:
        return next(i for n, _t, i, *_r in HERRAMIENTAS if n == self._herramienta)

    @Slot(str)
    def fijarHerramienta(self, nombre: str) -> None:
        if nombre in NOMBRES and nombre != self._herramienta:
            self._herramienta = nombre
            self.fijarContexto("")
            self.herramientaCambiada.emit()

    @Slot(int)
    def fijarHerramientaPorIndice(self, i: int) -> None:
        if 0 <= i < len(NOMBRES):
            self.fijarHerramienta(NOMBRES[i])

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
        """Abre un archivo o carpeta con la aplicación del sistema (xdg-open)."""
        ruta = self._ruta(ruta)
        if os.path.exists(ruta):
            subprocess.Popen(["xdg-open", ruta])
            self.consola.registrar("info", f"Abierto con el sistema: {ruta}")

    @Slot(str)
    def abrirDolphin(self, ruta: str) -> None:
        ruta = self._ruta(ruta)
        carpeta = ruta if os.path.isdir(ruta) else os.path.dirname(ruta)
        if os.path.isdir(carpeta):
            subprocess.Popen(["xdg-open", carpeta])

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
        """«Ir a <herramienta>» y «Carpeta favorita: <nombre>» para la paleta de órdenes."""
        salida = [{"nombre": f"ir.{n}", "texto": f"Ir a {t}", "grupo": "Herramientas", "icono": i,
                   "ejecutar": lambda n=n: self.fijarHerramienta(n)} for n, t, i, *_r in HERRAMIENTAS]
        for r in self.settings.favorite_paths():
            salida.append({"nombre": f"fav.{r}", "texto": f"Carpeta favorita: {os.path.basename(r.rstrip('/')) or r}",
                           "grupo": "Favoritas", "icono": "folder-favorites", "ejecutar": lambda r=r: self.fijarCarpeta(r)})
        return salida
