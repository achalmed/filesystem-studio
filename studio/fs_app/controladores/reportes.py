"""fs_app/controladores/reportes.py — la herramienta Reportes: todo lo que generaron las demás (árboles,
extensiones, detecciones y reportes de hardlinks), desde `HistoryService`: la tabla (atenuada si el archivo ya no
existe), abrir, abrir su carpeta, quitar de la lista, la vista previa del contenido y la conversión de un reporte
Markdown a HTML o PDF (`export_service`).
"""

from __future__ import annotations

import os

from gui_comun.format import stamp_for_filename
from gui_comun.modelos import ModeloFiltrado, ModeloTabla
from gui_comun.qt import QObject, Property, Signal, Slot

from fs_app.services import export_service, informe_html

COLUMNAS = [("Fecha", "cuando"), ("Herramienta", "modulo"), ("Archivo", "nombre"), ("Descripción", "descripcion")]
_ICONOS = {"md": "text-markdown", "txt": "text-plain", "json": "application-json", "csv": "text-csv", "xlsx": "application-vnd.ms-excel",
           "html": "text-html", "pdf": "application-pdf"}
_LEGIBLES = ("md", "txt", "json", "csv", "markdown")
_MAXIMO = 300_000


class Reportes(QObject):
    cambiado = Signal()
    aviso = Signal(str, str)

    def __init__(self, espacio, settings, consola, parent=None):
        super().__init__(parent)
        self.espacio, self.settings, self.consola = espacio, settings, consola
        self._modelo = ModeloTabla(COLUMNAS, parent=self)
        self._filtrado = ModeloFiltrado(self._modelo, parent=self)
        self._reportes: list[dict] = []
        self._fila = -1
        self.recargar()

    modelo = Property(QObject, lambda self: self._filtrado, constant=True)      # el filtrado: QML pasa sus filas por filaOrigen
    tabla = Property(QObject, lambda self: self._modelo, constant=True)

    @Slot(int)
    def fijarFila(self, fila_visible: int) -> None:
        """La fila elegida en la vista (filtrada); las demás llamadas reciben la fila del historial."""
        self._fila = self._filtrado.filaOrigen(fila_visible) if fila_visible >= 0 else -1
        self.cambiado.emit()

    @Property(int, notify=cambiado)
    def filaActual(self) -> int:
        return self._fila

    @Slot()
    def recargar(self) -> None:
        self._reportes = self.espacio.history.reports()
        filas = []
        for r in self._reportes:
            existe = os.path.exists(r["path"])
            ext = r["path"].rsplit(".", 1)[-1].lower() if "." in os.path.basename(r["path"]) else ""
            filas.append({"cuando": r["when"], "modulo": r["module"], "nombre": os.path.basename(r["path"]) + ("" if existe else " (no existe)"),
                          "descripcion": r.get("description", ""), "habilitado": existe, "icono": _ICONOS.get(ext, "text-x-generic"),
                          "crudo": {"cuando": r["when"]}})
        self._modelo.poner(filas)
        self.cambiado.emit()
        self.espacio.fijarContexto(f"{len(filas)} reportes")

    def _reporte(self, fila: int) -> dict | None:
        return self._reportes[fila] if 0 <= fila < len(self._reportes) else None

    @Slot(int, result="QVariantMap")
    def datos(self, fila: int) -> dict:
        r = self._reporte(fila)
        if not r:
            return {}
        return {"cuando": r["when"], "modulo": r["module"], "ruta": r["path"], "descripcion": r.get("description", ""),
                "existe": os.path.exists(r["path"]), "nombre": os.path.basename(r["path"])}

    @Slot(int, result=str)
    def contenido(self, fila: int) -> str:
        """El texto del reporte si es legible (Markdown, texto, CSV, JSON) y no es enorme; si no, cadena vacía."""
        r = self._reporte(fila)
        if not r or not os.path.isfile(r["path"]):
            return ""
        ext = r["path"].rsplit(".", 1)[-1].lower()
        if ext not in _LEGIBLES:
            return ""
        try:
            with open(r["path"], encoding="utf-8", errors="replace") as f:
                return f.read(_MAXIMO)
        except OSError:
            return ""

    @Slot(str, "QVariantMap", result=str)
    def html(self, texto: str, tema: dict) -> str:
        """Un informe Markdown como HTML con los colores del tema que pasa QML (2026-11-19: el informe se lee como un
        documento, no como el HTML por omisión de Qt): {texto, tenue, borde, fondoCabecera, fondoCodigo, enlace}."""
        colores = {}
        for clave, valor in (tema or {}).items():
            nombre = getattr(valor, "name", None)          # un color de QML llega como QColor
            colores[clave] = nombre() if callable(nombre) else str(valor)
        return informe_html.html_de_markdown(texto, colores)

    @Slot(int, result=bool)
    def esMarkdown(self, fila: int) -> bool:
        r = self._reporte(fila)
        return bool(r) and r["path"].lower().endswith((".md", ".markdown"))

    @Slot(int)
    def abrir(self, fila: int) -> None:
        r = self._reporte(fila)
        if r and os.path.exists(r["path"]):
            self.espacio.abrir(r["path"])
        elif r:
            self.aviso.emit("El archivo del reporte ya no existe.", "aviso")

    @Slot(int)
    def abrirCarpeta(self, fila: int) -> None:
        r = self._reporte(fila)
        if r:
            self.espacio.abrirDolphin(os.path.dirname(r["path"]) or "/")

    @Slot(int)
    def quitar(self, fila: int) -> None:
        r = self._reporte(fila)
        if r:
            self.espacio.history.remove_report(r["path"], r["when"])
            self.consola.registrar("info", f"Quitado de la lista: {r['path']}")
            self.recargar()

    @Slot(int, str, result=str)
    def rutaSugerida(self, fila: int, fmt: str) -> str:
        r = self._reporte(fila)
        base = os.path.splitext(os.path.basename(r["path"]))[0] if r else "reporte"
        return os.path.join(self.settings.reports_dir(), f"{base}-{stamp_for_filename()}.{fmt}")

    @Slot(int, str, str, result=str)
    def exportar(self, fila: int, ruta: str, fmt: str) -> str:
        """Convierte un reporte Markdown a HTML o PDF (o lo copia como Markdown); devuelve el error si lo hay."""
        r = self._reporte(fila)
        if not r or not ruta:
            return "Selecciona un reporte."
        if not self.esMarkdown(fila):
            return "Solo los reportes en Markdown se convierten a HTML o PDF."
        try:
            texto = open(r["path"], encoding="utf-8").read()
            if fmt == "md":
                export_service.save_text(texto, ruta)
            else:
                html = export_service.markdown_to_html(texto, os.path.basename(r["path"]))
                if fmt == "html":
                    export_service.save_html(html, ruta)
                else:
                    export_service.save_pdf_from_html(html, ruta)
        except OSError as exc:
            return str(exc)
        self.espacio.history.add_report(r["module"], ruta, f"Convertido desde {os.path.basename(r['path'])}")
        self.espacio.registrar("Reportes", f"Reporte convertido a {fmt}", ruta)
        self.recargar()
        self.aviso.emit(f"Exportado: {ruta}", "positivo")
        return ""
