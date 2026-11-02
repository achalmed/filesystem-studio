"""fs_app/controladores/extensiones.py — la herramienta Extensiones: escaneo recursivo con exclusiones
(`scanner_service`), la tabla ordenable y filtrable (`ModeloTabla` + `ModeloFiltrado`), la distribución de las diez
más frecuentes (lo que era el gráfico) y la exportación a CSV, Markdown o Excel (`export_service`).
"""

from __future__ import annotations

import os

from gui_comun.format import format_size, stamp_for_filename
from gui_comun.modelos import ModeloFiltrado, ModeloLista, ModeloTabla
from gui_comun.qt import QObject, Property, Signal, Slot

from fs_app.services import export_service
from fs_app.services.scanner_service import NO_EXTENSION_LABEL, ScanResult, scan_extensions

TOP = 10
COLUMNAS = [("Extensión", "extension"), ("Cantidad", "cantidad"), ("Tamaño", "tamano"), ("% archivos", "porcentaje")]
FORMATOS = (("csv", "CSV (*.csv)"), ("md", "Markdown (*.md)"), ("xlsx", "Excel (*.xlsx)"))


def _nombre(ext: str) -> str:
    return "(sin extensión)" if ext in ("", NO_EXTENSION_LABEL) else f".{ext}"


class Extensiones(QObject):
    cambiado = Signal()
    resultadoCambiado = Signal()
    seleccionCambiada = Signal()
    aviso = Signal(str, str)

    def __init__(self, espacio, settings, consola, tareas, parent=None):
        super().__init__(parent)
        self.espacio, self.settings, self.consola, self.tareas = espacio, settings, consola, tareas
        self._excluir = ", ".join(settings.exclude_dirs())
        self._tabla = ModeloTabla(COLUMNAS, parent=self)
        self._filtrado = ModeloFiltrado(self._tabla, parent=self)
        self._distribucion = ModeloLista(("nombre", "cantidad", "porcentaje", "texto"), parent=self)
        self._resultado: ScanResult | None = None
        self._resumen = ""
        self._seleccion: dict = {}

    modelo = Property(QObject, lambda self: self._filtrado, constant=True)
    distribucion = Property(QObject, lambda self: self._distribucion, constant=True)

    @Property(str, notify=cambiado)
    def excluirCarpetas(self) -> str:
        return self._excluir

    @excluirCarpetas.setter
    def excluirCarpetas(self, v: str) -> None:
        if v != self._excluir:
            self._excluir = v
            self.cambiado.emit()

    @Property(str, notify=resultadoCambiado)
    def resumen(self) -> str:
        return self._resumen

    @Property(bool, notify=resultadoCambiado)
    def hayDatos(self) -> bool:
        return self._resultado is not None and self._resultado.total_files > 0

    @Property("QVariantList", constant=True)
    def formatos(self) -> list:
        return [{"nombre": n, "filtro": f} for n, f in FORMATOS]

    # ------------------------------------------------------------ escanear
    @Slot()
    def ejecutar(self) -> None:
        carpeta = self.espacio.carpeta
        if not os.path.isdir(carpeta):
            self.aviso.emit("Selecciona una carpeta de trabajo válida.", "aviso")
            return
        excluir = [p.strip() for p in self._excluir.split(",") if p.strip()]
        self.tareas.funcion(f"Escaneando {self.espacio.nombreCarpeta}", scan_extensions, carpeta, exclude_dirs=excluir,
                            al_terminar=self._escaneado, al_fallar=lambda e: self.aviso.emit(f"El escaneo falló: {e}", "error"))

    def _escaneado(self, r: ScanResult) -> None:
        self._resultado = r
        entradas = r.sorted_entries()
        total = max(r.total_files, 1)
        self._tabla.poner([{"extension": _nombre(e.extension), "cantidad": f"{e.count:,}", "tamano": format_size(e.size),
                            "porcentaje": f"{e.count * 100 / total:.1f} %",
                            "crudo": {"extension": e.extension, "cantidad": e.count, "tamano": e.size, "porcentaje": e.count * 100 / total},
                            "icono": "text-x-generic"} for e in entradas])
        top = sorted(entradas, key=lambda e: -e.count)[:TOP]
        filas = [{"nombre": _nombre(e.extension), "cantidad": e.count, "porcentaje": e.count * 100 / total,
                  "texto": f"{e.count:,} · {e.count * 100 / total:.0f} %"} for e in top]
        resto = r.total_files - sum(e.count for e in top)
        if resto > 0:
            filas.append({"nombre": "otras", "cantidad": resto, "porcentaje": resto * 100 / total, "texto": f"{resto:,} · {resto * 100 / total:.0f} %"})
        self._distribucion.poner(filas)
        self._resumen = (f"Archivos: {r.total_files:,} · Directorios: {r.total_dirs:,} · Tamaño total: {format_size(r.total_size)} · "
                         f"Extensiones distintas: {len(entradas)}")
        self.resultadoCambiado.emit()
        self.consola.escribir(self._resumen, "ok")
        for f in filas:
            self.consola.escribir(f"{f['nombre']:<16} {f['texto']}", "out")
        self.espacio.fijarContexto(self._resumen)
        self.espacio.registrar("Extensiones", f"Escaneados {r.total_files:,} archivos", r.directory)

    # ----------------------------------------------------------- selección
    @Slot(int)
    def fijarFila(self, fila_visible: int) -> None:
        origen = self._filtrado.filaOrigen(fila_visible) if fila_visible >= 0 else -1
        self._seleccion = self._tabla.fila(origen) if origen >= 0 else {}
        self.seleccionCambiada.emit()

    @Property("QVariantMap", notify=seleccionCambiada)
    def seleccion(self) -> dict:
        return {k: v for k, v in self._seleccion.items() if k != "crudo"}

    # ------------------------------------------------------------ exportar
    @Slot(str, result=str)
    def rutaSugerida(self, fmt: str) -> str:
        base = os.path.basename((self._resultado.directory if self._resultado else self.espacio.carpeta).rstrip("/")) or "raiz"
        return os.path.join(self.settings.reports_dir(), f"extensiones-{base}-{stamp_for_filename()}.{fmt}")

    @Slot(str, str, result=str)
    def exportar(self, ruta: str, fmt: str) -> str:
        """Guarda la tabla entera (no la filtrada) en `ruta`; devuelve el error si lo hay."""
        if not self.hayDatos or not ruta:
            return "No hay resultados que exportar: escanea primero."
        cabeceras = ["Extensión", "Cantidad", "Tamaño (bytes)", "% archivos"]
        filas = [[f["extension"], f["crudo"]["cantidad"], f["crudo"]["tamano"], round(f["crudo"]["porcentaje"], 2)] for f in self._tabla.todas()]
        try:
            if fmt == "csv":
                export_service.save_csv(cabeceras, filas, ruta)
            elif fmt == "md":
                export_service.save_markdown_table(f"Archivos por extensión — {self._resultado.directory}", cabeceras, filas, ruta, intro=self._resumen)
            else:
                export_service.save_excel(cabeceras, filas, ruta, sheet_title="Extensiones")
        except (RuntimeError, OSError) as exc:
            self.consola.registrar("error", str(exc))
            return str(exc)
        self.espacio.registrar("Extensiones", f"Exportado ({fmt})", ruta)
        self.espacio.history.add_report("Extensiones", ruta)
        self.aviso.emit(f"Exportado: {ruta}", "positivo")
        return ""
