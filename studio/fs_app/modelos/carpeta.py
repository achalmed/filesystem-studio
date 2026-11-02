"""fs_app/modelos/carpeta.py — el explorador: un `ModeloArbol` perezoso sobre `info_service.listar`. Cada carpeta
carga sus hijos la primera vez que se expande (como `QFileSystemModel`, que en PySide6 vive en QtWidgets y aquí no
se importa). Columnas: Nombre, Tamaño, Tipo, Modificado; roles `icono` (del tipo MIME) y `display`."""

from __future__ import annotations

from gui_comun.modelos import ModeloArbol

from fs_app.services import info_service

COLUMNAS = ("Nombre", "Tamaño", "Tipo", "Modificado")


class ModeloCarpeta(ModeloArbol):
    def __init__(self, parent=None):
        super().__init__(COLUMNAS, [], parent)
        self._carpeta = ""
        self._ocultos = False

    def _nodo_de(self, entrada: dict) -> dict:
        nodo = {"valores": [entrada["nombre"], entrada["tamano"], entrada["tipo"], entrada["modificado"]],
                "icono": entrada["icono"], "ruta": entrada["ruta"], "es_carpeta": entrada["es_carpeta"],
                "bytes": entrada["bytes"]}
        if entrada["es_carpeta"]:
            nodo["hijos"] = self._cargar
        return nodo

    def _cargar(self, nodo: dict) -> list[dict]:
        return [self._nodo_de(e) for e in info_service.listar(nodo["ruta"], self._ocultos)]

    def fijar(self, carpeta: str, ocultos: bool | None = None) -> None:
        """Vuelve a leer `carpeta` (y cambia, si se pide, si se ven los ocultos)."""
        self._carpeta = carpeta
        if ocultos is not None:
            self._ocultos = ocultos
        self.poner([self._nodo_de(e) for e in info_service.listar(carpeta, self._ocultos)] if carpeta else [])

    @property
    def carpeta(self) -> str:
        return self._carpeta

    @property
    def ocultos(self) -> bool:
        return self._ocultos
