"""fs_app/controladores/explorador.py — la herramienta Explorar: el árbol perezoso de la carpeta de trabajo
(`ModeloCarpeta`), los ocultos, el elemento seleccionado y sus propiedades (lo que era el diálogo de propiedades).
Doble clic en una carpeta la hace carpeta de trabajo; en un archivo, lo abre con el sistema.
"""

from __future__ import annotations

import os

from gui_comun.qt import QModelIndex, QObject, Property, Signal, Slot

from fs_app.modelos.carpeta import ModeloCarpeta
from fs_app.services import info_service


class Explorador(QObject):
    cambiado = Signal()                 # ocultos
    seleccionCambiada = Signal()

    def __init__(self, espacio, parent=None):
        super().__init__(parent)
        self.espacio = espacio
        self._modelo = ModeloCarpeta(parent=self)
        self._ocultos = False
        self._ruta = ""
        self._propiedades: list[tuple[str, str]] = []
        espacio.carpetaCambiada.connect(self.recargar)
        self.recargar()

    modelo = Property(QObject, lambda self: self._modelo, constant=True)

    @Property(bool, notify=cambiado)
    def ocultos(self) -> bool:
        return self._ocultos

    @Slot(bool)
    def fijarOcultos(self, valor: bool) -> None:
        if valor != self._ocultos:
            self._ocultos = valor
            self.cambiado.emit()
            self.recargar()

    @Slot()
    def recargar(self) -> None:
        self._modelo.fijar(self.espacio.carpeta, self._ocultos)
        self._fijar_ruta("")
        self.espacio.consola.escribir(f"{self.espacio.carpeta}: {self._modelo.filas} elementos" + (" (con ocultos)" if self._ocultos else ""), "info")

    # ---------------------------------------------------------- selección
    def _fijar_ruta(self, ruta: str) -> None:
        self._ruta = ruta
        self._propiedades = info_service.propiedades(ruta) if ruta else []
        self.seleccionCambiada.emit()
        self.espacio.fijarContexto(os.path.relpath(ruta, self.espacio.carpeta) if ruta else "")

    @Slot(QModelIndex)
    def seleccionar(self, indice) -> None:
        self._fijar_ruta(self._modelo.datos(indice).get("ruta", ""))

    @Slot(QModelIndex)
    def activar(self, indice) -> None:
        d = self._modelo.datos(indice)
        if not d:
            return
        if d.get("es_carpeta"):
            self.espacio.fijarCarpeta(d["ruta"])
        else:
            self.espacio.abrir(d["ruta"])

    @Slot(QModelIndex, result=str)
    def rutaDe(self, indice) -> str:
        return self._modelo.datos(indice).get("ruta", "")

    @Property(str, notify=seleccionCambiada)
    def rutaSeleccionada(self) -> str:
        return self._ruta

    @Property(bool, notify=seleccionCambiada)
    def seleccionEsCarpeta(self) -> bool:
        return bool(self._ruta) and os.path.isdir(self._ruta)

    @Property("QVariantList", notify=seleccionCambiada)
    def propiedades(self) -> list:
        return [{"etiqueta": e, "valor": v} for e, v in self._propiedades]

    @Slot()
    def usarComoCarpeta(self) -> None:
        if self.seleccionEsCarpeta:
            self.espacio.fijarCarpeta(self._ruta)
