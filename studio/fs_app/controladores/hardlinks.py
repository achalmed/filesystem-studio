"""fs_app/controladores/hardlinks.py — las dos herramientas de hardlinks sobre `hardlink_service`:

- **Detectar** (F5): agrupa por inodo los archivos con N enlaces o más; el árbol de conjuntos (`ModeloArbol`), la
  exportación CSV y JSON con el mismo esquema que el detector original y el reporte de auditoría en Markdown, que se
  genera en una tarea y se guarda en la carpeta de reportes.
- **Crear** (F5 planifica, Ctrl+Intro aplica tras confirmar): busca duplicados por SHA-256 de un nombre exacto y
  enlaza con el `_atomic_link` de `script_hardlinks-creator` (su `lib/`, intacto); «Simulación» solo cuenta.
"""

from __future__ import annotations

import os

from gui_comun.format import format_size, stamp_for_filename
from gui_comun.modelos import ModeloArbol
from gui_comun.qt import QModelIndex, QObject, Property, Signal, Slot

from fs_app.services import export_service, hardlink_service
from fs_app.services.hardlink_service import DetectionResult, LinkPlan

COLUMNAS_DETECTAR = ("Conjunto / ruta", "Inodo", "Enlaces", "Tamaño", "Ahorro")
COLUMNAS_CREAR = ("Grupo / ruta", "Estado")


_MAXIMO_CONSOLA = 50          # conjuntos que se listan en la consola; los demás, solo en la tabla


def _detectar_y_armar(carpeta: str, minimo: int, progress_cb=None, cancel_cb=None, message_cb=None) -> tuple[DetectionResult, list[dict]]:
    """En el hilo de la tarea: la detección y los nodos del árbol (miles de diccionarios que no deben armarse en el
    hilo de la interfaz)."""
    r = hardlink_service.detect_hardlinks(carpeta, minimo, progress_cb=progress_cb, cancel_cb=cancel_cb, message_cb=message_cb)
    nodos = []
    for n, g in enumerate(r.groups, start=1):
        principal = os.path.relpath(g.paths[0], r.directory)
        hijos = [{"valores": [os.path.relpath(p, r.directory), "", "", "", ""], "icono": "text-x-generic", "ruta": p} for p in g.paths]
        fuera = g.nlinks - len(g.paths)
        if fuera > 0:
            hijos.append({"valores": [f"⚠ {fuera} enlace(s) fuera del directorio analizado", "", "", "", ""], "nivel": "neutro", "icono": "dialog-warning"})
        nodos.append({"valores": [f"Conjunto {n} — {principal}", str(g.inode), str(g.nlinks), format_size(g.size), format_size(g.saved_bytes)],
                      "icono": "link", "nivel": "positivo", "inodo": g.inode, "enlaces": g.nlinks, "tamano": format_size(g.size),
                      "ahorro": format_size(g.saved_bytes), "rutas": list(g.paths), "fuera": fuera, "ruta": g.paths[0], "hijos": hijos})
    return r, nodos


class Hardlinks(QObject):
    cambiado = Signal()
    deteccionCambiada = Signal()
    planCambiado = Signal()
    reporteCambiado = Signal()
    seleccionCambiada = Signal()
    aviso = Signal(str, str)

    def __init__(self, espacio, settings, consola, tareas, parent=None):
        super().__init__(parent)
        self.espacio, self.settings, self.consola, self.tareas = espacio, settings, consola, tareas
        self._minimo = 2
        self._deteccion_modelo = ModeloArbol(COLUMNAS_DETECTAR, parent=self)
        self._deteccion: DetectionResult | None = None
        self._resumen_deteccion = ""
        self._nombre = ""
        self._exclusiones = ", ".join(settings.exclude_dirs())
        self._simulacion = False
        self._plan_modelo = ModeloArbol(COLUMNAS_CREAR, parent=self)
        self._plan: LinkPlan | None = None
        self._resumen_plan = ""
        self._reporte_md = ""
        self._ruta_reporte = ""
        self._seleccion: dict = {}

    # ----------------------------------------------------------- selección
    @Slot(QModelIndex)
    def seleccionarDeteccion(self, indice) -> None:
        self._seleccion = self._deteccion_modelo.datos(indice)
        self.seleccionCambiada.emit()

    @Slot(QModelIndex)
    def seleccionarPlan(self, indice) -> None:
        self._seleccion = self._plan_modelo.datos(indice)
        self.seleccionCambiada.emit()

    @Property("QVariantMap", notify=seleccionCambiada)
    def seleccion(self) -> dict:
        return dict(self._seleccion)

    @Property(str, notify=seleccionCambiada)
    def rutaSeleccionada(self) -> str:
        return self._seleccion.get("ruta", "")

    # ------------------------------------------------------------ opciones
    @Property(int, notify=cambiado)
    def minimo(self) -> int:
        return self._minimo

    @minimo.setter
    def minimo(self, v: int) -> None:
        if v != self._minimo:
            self._minimo = max(2, int(v))
            self.cambiado.emit()

    @Property(str, notify=cambiado)
    def nombre(self) -> str:
        return self._nombre

    @nombre.setter
    def nombre(self, v: str) -> None:
        if v != self._nombre:
            self._nombre = v
            self.cambiado.emit()

    @Property(str, notify=cambiado)
    def exclusiones(self) -> str:
        return self._exclusiones

    @exclusiones.setter
    def exclusiones(self, v: str) -> None:
        if v != self._exclusiones:
            self._exclusiones = v
            self.cambiado.emit()

    @Property(bool, notify=cambiado)
    def simulacion(self) -> bool:
        return self._simulacion

    @simulacion.setter
    def simulacion(self, v: bool) -> None:
        if v != self._simulacion:
            self._simulacion = v
            self.cambiado.emit()

    @Slot(str)
    def elegirArchivo(self, ruta: str) -> None:
        """«Elegir archivo…»: el nombre exacto es el del archivo y la carpeta de trabajo, la suya."""
        if ruta:
            self.nombre = os.path.basename(ruta)
            self.espacio.fijarCarpeta(os.path.dirname(ruta))

    # ============================================================ detectar
    deteccion = Property(QObject, lambda self: self._deteccion_modelo, constant=True)

    @Property(str, notify=deteccionCambiada)
    def resumenDeteccion(self) -> str:
        return self._resumen_deteccion

    @Property(bool, notify=deteccionCambiada)
    def hayDeteccion(self) -> bool:
        return self._deteccion is not None

    @Slot()
    def detectar(self) -> None:
        carpeta = self.espacio.carpeta
        if not os.path.isdir(carpeta):
            self.aviso.emit("Selecciona una carpeta de trabajo válida.", "aviso")
            return
        self.tareas.funcion(f"Detectando hardlinks en {self.espacio.nombreCarpeta}", _detectar_y_armar, carpeta,
                            self._minimo, al_terminar=self._detectado, al_fallar=lambda e: self.aviso.emit(f"La detección falló: {e}", "error"))

    def _detectado(self, resultado: tuple[DetectionResult, list[dict]]) -> None:
        r, nodos = resultado
        self._deteccion = r
        self._deteccion_modelo.poner(nodos)
        self._resumen_deteccion = (f"Conjuntos: {len(r.groups)} · Espacio usado: {format_size(r.total_space_used)} · "
                                   f"Espacio ahorrado: {format_size(r.total_space_saved)} · Archivos revisados: {r.scanned_files:,}")
        self.deteccionCambiada.emit()
        # Una sola escritura: cada `escribir` rehace el texto entero del panel inferior, y una carpeta con
        # node_modules de pnpm trae decenas de miles de conjuntos (la ventana se colgaba). La lista completa está en
        # la tabla y en la exportación; aquí, el resumen y los primeros.
        lineas = [f"conjunto {n}: inodo {g.inode} · {g.nlinks} enlaces · {format_size(g.size)} · {os.path.relpath(g.paths[0], r.directory)}"
                  for n, g in enumerate(r.groups[:_MAXIMO_CONSOLA], start=1)]
        if len(r.groups) > _MAXIMO_CONSOLA:
            lineas.append(f"… y {len(r.groups) - _MAXIMO_CONSOLA:,} conjunto(s) más: la lista completa está en la tabla y en «Exportar…»")
        self.consola.escribir(self._resumen_deteccion, "ok")
        if lineas:
            self.consola.escribir("\n".join(lineas), "out")
        self.espacio.fijarContexto(self._resumen_deteccion)
        self.espacio.registrar("Hardlinks", f"Detección: {len(r.groups)} conjunto(s)", r.directory)

    @Slot(str, result=str)
    def rutaSugeridaDeteccion(self, fmt: str) -> str:
        return os.path.join(self.settings.reports_dir(), f"hardlinks-{stamp_for_filename()}.{fmt}")

    @Slot(str, str, result=str)
    def exportarDeteccion(self, ruta: str, fmt: str) -> str:
        """CSV o JSON con el mismo esquema que `render_csv()` y `render_json()` del detector original."""
        r = self._deteccion
        if r is None or not ruta:
            return "No hay detección que exportar."
        try:
            if fmt == "csv":
                filas = [[g.inode, g.nlinks, g.size, os.path.relpath(p, r.directory)] for g in r.groups for p in g.paths]
                export_service.save_csv(["inode", "nlinks", "size_bytes", "relative_path"], filas, ruta)
            else:
                export_service.save_json({"tool": "filesystem-studio/hardlinks", "directory": r.directory, "total_groups": len(r.groups),
                                          "total_space_saved_bytes": r.total_space_saved,
                                          "groups": [{"inode": g.inode, "nlinks": g.nlinks, "size_bytes": g.size,
                                                      "files": [os.path.relpath(p, r.directory) for p in g.paths]} for g in r.groups]}, ruta)
        except OSError as exc:
            return str(exc)
        self.espacio.history.add_report("Hardlinks", ruta)
        self.espacio.registrar("Hardlinks", f"Detección exportada ({fmt})", ruta)
        self.aviso.emit(f"Exportado: {ruta}", "positivo")
        return ""

    # ------------------------------------------------------------- reporte
    @Property(str, notify=reporteCambiado)
    def reporteMd(self) -> str:
        return self._reporte_md

    @Property(str, notify=reporteCambiado)
    def rutaReporte(self) -> str:
        return self._ruta_reporte

    @Slot()
    def generarReporte(self) -> None:
        """El reporte de auditoría en Markdown, en una tarea (no en el hilo de la interfaz) y guardado en la carpeta de reportes."""
        r = self._deteccion
        if r is None:
            self.aviso.emit("Ejecuta primero una detección (F5).", "aviso")
            return
        ruta = os.path.join(self.settings.reports_dir(), f"hardlinks-report-{stamp_for_filename()}.md")

        def trabajo(progress_cb=None, cancel_cb=None, message_cb=None):
            texto = hardlink_service.build_markdown_report(r)
            export_service.save_text(texto, ruta)
            return texto

        def listo(texto: str):
            self._reporte_md, self._ruta_reporte = texto, ruta
            self.reporteCambiado.emit()
            self.espacio.history.add_report("Hardlinks", ruta, "Reporte de auditoría")
            self.espacio.registrar("Hardlinks", "Reporte de auditoría generado", ruta)
            self.aviso.emit(f"Reporte generado: {ruta}", "positivo")

        self.tareas.funcion("Generando el reporte de auditoría", trabajo, al_terminar=listo)

    # =============================================================== crear
    plan = Property(QObject, lambda self: self._plan_modelo, constant=True)

    @Property(str, notify=planCambiado)
    def resumenPlan(self) -> str:
        return self._resumen_plan

    @Property(int, notify=planCambiado)
    def seEnlazaran(self) -> int:
        return self._plan.total_valid if self._plan else 0

    @Property(bool, notify=planCambiado)
    def puedeAplicar(self) -> bool:
        return self._plan is not None and self._plan.total_valid > 0

    @Slot()
    def planificar(self) -> None:
        carpeta, nombre = self.espacio.carpeta, self._nombre.strip()
        if not os.path.isdir(carpeta):
            self.aviso.emit("Selecciona una carpeta de trabajo válida.", "aviso")
            return
        if not nombre or "/" in nombre:
            self.aviso.emit("Indica el nombre exacto de un archivo, sin ruta (p. ej. _metadata.yml).", "aviso")
            return
        exclusiones = [p.strip() for p in self._exclusiones.split(",") if p.strip()]
        self.tareas.funcion(f"Buscando duplicados de «{nombre}»", hardlink_service.plan_links, carpeta, nombre, exclusions=exclusiones,
                            al_terminar=self._planificado, al_fallar=lambda e: self.aviso.emit(f"La búsqueda falló: {e}", "error"))

    def _planificado(self, p: LinkPlan) -> None:
        self._plan = p
        nodos = []
        for n, g in enumerate(p.groups, start=1):
            hijos = [{"valores": [os.path.relpath(g.source, p.directory), "fuente"], "nivel": "activo", "icono": "emblem-checked", "ruta": g.source}]
            hijos += [{"valores": [os.path.relpath(r, p.directory), "ya enlazado"], "nivel": "inactivo", "icono": "link", "ruta": r} for r in g.already_linked]
            for c in g.candidates:
                hijos.append({"valores": [os.path.relpath(c.path, p.directory), "se enlazará" if c.valid else f"omitido: {c.reason}"],
                              "nivel": "positivo" if c.valid else "negativo", "icono": "insert-link" if c.valid else "dialog-cancel", "ruta": c.path})
            validos = sum(1 for c in g.candidates if c.valid)
            nodos.append({"valores": [f"Grupo {n} — {g.file_hash[:12]}… ({format_size(g.size)})", f"{validos} por enlazar"], "icono": "folder",
                          "nivel": "positivo" if validos else "neutro", "hash": g.file_hash, "tamano": format_size(g.size), "fuente": g.source,
                          "ruta": g.source, "hijos": hijos})
        self._plan_modelo.poner(nodos)
        self._resumen_plan = f"{len(p.groups)} grupo(s) idéntico(s), {p.total_valid} enlace(s) por crear"
        if not p.groups:
            self._resumen_plan = f"No se encontraron duplicados por contenido de «{p.filename}»."
        self.planCambiado.emit()
        self.consola.escribir(self._resumen_plan, "ok")
        self.espacio.fijarContexto(self._resumen_plan)

    @Slot()
    def aplicar(self) -> None:
        """Crea los enlaces del plan (o los simula con «Simulación»); QML confirma antes con `seEnlazaran`."""
        if not self.puedeAplicar:
            self.aviso.emit("No hay un plan con enlaces por crear: busca duplicados primero (F5).", "aviso")
            return
        plan, simulado = self._plan, self._simulacion
        self.tareas.funcion("Simulando la creación de hard links" if simulado else "Creando hard links", hardlink_service.apply_link_plan,
                            plan, dry_run=simulado, al_terminar=lambda s: self._aplicado(s, simulado, plan),
                            al_fallar=lambda e: self.aviso.emit(f"La creación falló: {e}", "error"))

    def _aplicado(self, s: dict, simulado: bool, plan: LinkPlan) -> None:
        texto = (("[SIMULACIÓN] " if simulado else "") + f"Enlaces creados: {s['links_created']} · grupos: {s['groups_created']}/{s['groups_found']}"
                 f" · errores: {s['errors']}")
        if not simulado:
            self.espacio.registrar("Hardlinks", f"{s['links_created']} hard link(s) creados", plan.directory)
            self._plan = None
            self._plan_modelo.poner([])
        self._resumen_plan = texto
        self.planCambiado.emit()
        self.espacio.fijarContexto(texto)
        self.aviso.emit(texto, "positivo" if not s["errors"] else "aviso")
