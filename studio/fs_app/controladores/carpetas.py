"""fs_app/controladores/carpetas.py — la herramienta Carpetas en lote: la lista de nombres (manual o importada de
TXT, CSV o Markdown), el plan (F5: no toca el disco), la creación (Ctrl+Intro, tras confirmar; con «Simulación» solo
simula) y el deshacer de la última creación (solo carpetas vacías). Todo por `folder_service`; el diario de deshacer
en `HistoryService`.
"""

from __future__ import annotations

import os

from gui_comun.modelos import ModeloTabla
from gui_comun.qt import QObject, QTimer, Property, Signal, Slot

from fs_app.services import folder_service
from fs_app.services.folder_service import ST_EXISTS, ST_FAILED, ST_OK, ST_REJECTED, FolderResult

COLUMNAS = [("Carpeta", "nombre"), ("Estado", "estado"), ("Nota", "nota")]
_PLAN = {ST_OK: ("se creará", "positivo", "list-add"), ST_EXISTS: ("ya existe", "neutro", "folder"),
         ST_REJECTED: ("rechazada", "negativo", "dialog-cancel"), ST_FAILED: ("error", "negativo", "dialog-error")}
_RESULTADO = {ST_OK: ("creada", "positivo", "dialog-ok-apply"), ST_EXISTS: ("ya existía", "neutro", "folder"),
              ST_REJECTED: ("rechazada", "negativo", "dialog-cancel"), ST_FAILED: ("error", "negativo", "dialog-error")}


class Carpetas(QObject):
    cambiado = Signal()
    planCambiado = Signal()
    aviso = Signal(str, str)

    def __init__(self, espacio, settings, consola, tareas, parent=None):
        super().__init__(parent)
        self.espacio, self.settings, self.consola, self.tareas = espacio, settings, consola, tareas
        self._lista = ""
        self._simulacion = False
        self._plan = ModeloTabla(COLUMNAS, parent=self)
        self._resumen = ""
        self._se_crearan = 0
        self._planificado = False
        self._temporizador = QTimer(self)             # replanifica poco después de escribir
        self._temporizador.setSingleShot(True)
        self._temporizador.setInterval(300)
        self._temporizador.timeout.connect(self.ejecutar)
        espacio.carpetaCambiada.connect(self._temporizador.start)

    plan = Property(QObject, lambda self: self._plan, constant=True)

    @Property(str, notify=cambiado)
    def lista(self) -> str:
        return self._lista

    @lista.setter
    def lista(self, v: str) -> None:
        if v != self._lista:
            self._lista = v
            self.cambiado.emit()
            self._temporizador.start()

    @Property(bool, notify=cambiado)
    def simulacion(self) -> bool:
        return self._simulacion

    @simulacion.setter
    def simulacion(self, v: bool) -> None:
        if v != self._simulacion:
            self._simulacion = v
            self.cambiado.emit()

    @Property(str, notify=planCambiado)
    def resumen(self) -> str:
        return self._resumen

    @Property(int, notify=planCambiado)
    def seCrearan(self) -> int:
        return self._se_crearan

    @Property(bool, notify=planCambiado)
    def puedeAplicar(self) -> bool:
        return self._planificado and self._se_crearan > 0

    @Property(bool, notify=planCambiado)
    def hayDeshacer(self) -> bool:
        return bool(self.espacio.history.undo_journal())

    # ---------------------------------------------------------------- plan
    def _nombres(self) -> list[str]:
        return folder_service.parse_lines(self._lista)

    @Slot()
    def ejecutar(self) -> None:
        """Planifica (vista previa): clasifica cada nombre sin tocar el disco."""
        base = self.espacio.carpeta
        nombres = self._nombres()
        if not os.path.isdir(base) or not nombres:
            self._plan.poner([])
            self._resumen = "" if not nombres else "Selecciona una carpeta de trabajo válida."
            self._se_crearan, self._planificado = 0, False
            self.planCambiado.emit()
            return
        items = folder_service.plan_folders(base, nombres)
        self._poner(items, _PLAN)
        self._se_crearan = sum(1 for i in items if i.status == ST_OK)
        self._planificado = True
        self._resumen = (f"Total: {len(items)} · se crearán: {self._se_crearan} · ya existen: {sum(1 for i in items if i.status == ST_EXISTS)}"
                         f" · rechazadas: {sum(1 for i in items if i.status == ST_REJECTED)}")
        self.planCambiado.emit()
        self.consola.escribir("Plan: " + self._resumen, "info")
        self.espacio.fijarContexto(self._resumen)

    def _poner(self, items, etiquetas) -> None:
        filas = []
        for i in items:
            texto, nivel, icono = etiquetas[i.status]
            filas.append({"nombre": i.name, "estado": texto, "nota": i.note, "nivel": nivel, "icono": icono})
        self._plan.poner(filas)

    # ------------------------------------------------------------- aplicar
    @Slot()
    def aplicar(self) -> None:
        """Crea las carpetas del plan (o las simula con «Simulación»); QML confirma antes con `seCrearan`."""
        base, nombres = self.espacio.carpeta, self._nombres()
        if not os.path.isdir(base) or not nombres:
            self.aviso.emit("No hay nada que crear: escribe la lista y planifica.", "aviso")
            return
        self._planificado = False
        self.planCambiado.emit()
        self.tareas.funcion("Simulando la creación de carpetas" if self._simulacion else f"Creando carpetas en {self.espacio.nombreCarpeta}",
                            folder_service.create_folders, base, nombres, dry_run=self._simulacion, al_terminar=self._creado,
                            al_fallar=lambda e: self.aviso.emit(f"La creación falló: {e}", "error"))

    def _creado(self, r: FolderResult) -> None:
        self._poner(r.items, _RESULTADO)
        resumen = (f"Creadas: {r.count(ST_OK)} · ya existían: {r.count(ST_EXISTS)} · rechazadas: {r.count(ST_REJECTED)}"
                   f" · errores: {r.count(ST_FAILED)}")
        if r.dry_run:
            resumen = "[SIMULACIÓN] " + resumen
        else:
            if r.created_paths:
                self.espacio.history.set_undo_journal(r.created_paths)
            self.espacio.registrar("Carpetas", f"{r.count(ST_OK)} carpeta(s) creada(s)", r.base_dir)
            self.espacio.carpetaCambiada.emit()          # el explorador y el resumen releen
        self._resumen = resumen
        self._se_crearan = 0
        self.planCambiado.emit()
        self.espacio.fijarContexto(resumen)
        self.aviso.emit(resumen, "positivo" if not r.count(ST_FAILED) else "aviso")

    @Slot()
    def deshacer(self) -> None:
        rutas = self.espacio.history.undo_journal()
        if not rutas:
            return
        self.tareas.funcion("Deshaciendo la última creación de carpetas", folder_service.undo_created, rutas, al_terminar=self._deshecho)

    def _deshecho(self, resultado) -> None:
        quitadas, quedan = resultado
        self.espacio.history.clear_undo_journal()
        texto = f"Deshacer: {quitadas} carpeta(s) eliminada(s)" + (f", {len(quedan)} no eliminadas (no vacías)" if quedan else "")
        self.espacio.registrar("Carpetas", texto)
        self.espacio.carpetaCambiada.emit()
        self.aviso.emit(texto, "positivo")
        self.ejecutar()

    # ------------------------------------------------------------ importar
    @Slot(str, result=str)
    def importar(self, ruta: str) -> str:
        if not ruta:
            return ""
        try:
            nombres = folder_service.read_names_from_file(ruta)
        except OSError as exc:
            return f"No se pudo importar: {exc}"
        self.lista = "\n".join(nombres)
        self.consola.registrar("ok", f"Importadas {len(nombres)} carpeta(s) desde {ruta}")
        self.ejecutar()
        return ""
