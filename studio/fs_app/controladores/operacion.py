"""fs_app/controladores/operacion.py — una escritura en seis pasos visibles (reingeniería 2026-11-02), sobre
`services/pasos.py`: 1 Plan · 2 Afectados · 3 Conflictos · 4 Ejecutar · 5 Verificar · 6 Informe.

Tres operaciones: crear carpetas en lote (con importar una lista y deshacer: borra las creadas si siguen vacías),
enlazar con hardlinks las copias idénticas de un nombre (la herramienta del tema de los sitios) y unir con hardlinks
los duplicados por contenido elegidos en el laboratorio. Planificar es lectura; ejecutar es una escritura que la ventana
confirma antes, con sus consecuencias, y que se verifica después aparte del éxito; el informe queda en los reportes.
"""

from __future__ import annotations

import os

from gui_comun.modelos import ModeloLista
from gui_comun.qt import QObject, Property, Signal, Slot

from fs_app.services import export_service, folder_service, pasos

PASOS = ("Plan", "Afectados", "Conflictos", "Ejecutar", "Verificar", "Informe")


class Operacion(QObject):
    cambiada = Signal()
    aviso = Signal(str, str)

    def __init__(self, espacio, laboratorio, settings, consola, tareas, parent=None):
        super().__init__(parent)
        self.espacio, self.lab, self.settings, self.consola, self.tareas = espacio, laboratorio, settings, consola, tareas
        self._plan: pasos.Plan | None = None
        self._paso = 0                     # el último paso alcanzado (0: nada planificado)
        self._resultado: dict = {}
        self._verificacion: tuple | None = None
        self._afectados = ModeloLista(("ruta", "rel", "accion", "detalle"), parent=self)
        self._conflictos = ModeloLista(("ruta", "rel", "motivo"), parent=self)
        self._comprobados = ModeloLista(("ruta", "rel", "ok", "detalle"), parent=self)
        self._informe = ""
        self._ruta_informe = ""
        self._deshacer: list[str] = []
        self._lista = ""
        self._nombre = ""
        self._exclusiones = ", ".join(settings.exclude_dirs())

    afectados = Property(QObject, lambda self: self._afectados, constant=True)
    conflictos = Property(QObject, lambda self: self._conflictos, constant=True)
    comprobados = Property(QObject, lambda self: self._comprobados, constant=True)

    # ------------------------------------------------------------------ estado
    @Property("QVariantList", constant=True)
    def pasos(self) -> list:
        return list(PASOS)

    @Property(int, notify=cambiada)
    def paso(self) -> int:
        """1 plan hecho · 4 ejecutado · 5 verificado · 6 informe guardado (0 sin plan)."""
        return self._paso

    @Property(str, notify=cambiada)
    def tipo(self) -> str:
        return self._plan.tipo if self._plan else ""

    @Property(str, notify=cambiada)
    def titulo(self) -> str:
        return self._plan.titulo if self._plan else ""

    @Property(str, notify=cambiada)
    def descripcion(self) -> str:
        return self._plan.descripcion if self._plan else ""

    @Property(str, notify=cambiada)
    def carpeta(self) -> str:
        return self._plan.carpeta if self._plan else ""

    @Property(bool, notify=cambiada)
    def puedeEjecutar(self) -> bool:
        return self._plan is not None and self._paso < 4 and bool(self._plan.afectados) and not self.tareas.activa

    @Property("QVariantMap", notify=cambiada)
    def resultado(self) -> dict:
        r = dict(self._resultado)
        if self._verificacion:
            r["verificado"], r["textoVerificacion"] = self._verificacion[0], self._verificacion[1]
        return r

    @Property(str, notify=cambiada)
    def informe(self) -> str:
        return self._informe

    @Property(str, notify=cambiada)
    def rutaInforme(self) -> str:
        return self._ruta_informe

    @Property(bool, notify=cambiada)
    def hayDeshacer(self) -> bool:
        return bool(self._deshacer)

    @Slot(result=str)
    def consecuencias(self) -> str:
        """El texto de la confirmación: qué se escribe y qué se omite."""
        p = self._plan
        if p is None:
            return ""
        verbo = {"carpetas": "Se crearán", "hardlinks": "Se convertirán en hardlinks", "unir": "Se convertirán en hardlinks"}[p.tipo]
        texto = f"{verbo} {len(p.afectados)} elemento(s) en {p.carpeta}."
        if p.conflictos:
            texto += f" {len(p.conflictos)} se omiten (paso 3)."
        if p.tipo != "carpetas":
            texto += (" Un hardlink comparte los datos con su fuente: el contenido no cambia, pero desde ahora editar uno edita "
                      "todos. Se deshace copiando el archivo de nuevo.")
        else:
            texto += " Se pueden deshacer mientras sigan vacías."
        return texto

    def _poner(self, plan: pasos.Plan) -> None:
        self._plan, self._paso, self._resultado, self._verificacion = plan, 1, {}, None
        self._informe = self._ruta_informe = ""
        rel = lambda r: os.path.relpath(r, plan.carpeta) if r.startswith("/") else r
        self._afectados.poner([dict(a, rel=rel(a["ruta"])) for a in plan.afectados])
        self._conflictos.poner([dict(c, rel=rel(c["ruta"])) for c in plan.conflictos])
        self._comprobados.poner([])
        self.consola.registrar("info", f"Plan: {plan.titulo} · {len(plan.afectados)} afectados · {len(plan.conflictos)} conflictos")
        self.cambiada.emit()

    @Slot()
    def descartar(self) -> None:
        self._plan, self._paso = None, 0
        for m in (self._afectados, self._conflictos, self._comprobados):
            m.poner([])
        self.cambiada.emit()

    # ------------------------------------------------------------------ planes
    def _lista_get(self) -> str:
        return self._lista

    def _lista_set(self, v: str) -> None:
        if v != self._lista:
            self._lista = v
            self.cambiada.emit()

    lista = Property(str, _lista_get, _lista_set, notify=cambiada)

    def _nombre_get(self) -> str:
        return self._nombre

    def _nombre_set(self, v: str) -> None:
        if v != self._nombre:
            self._nombre = v
            self.cambiada.emit()

    nombre = Property(str, _nombre_get, _nombre_set, notify=cambiada)

    def _excl_get(self) -> str:
        return self._exclusiones

    def _excl_set(self, v: str) -> None:
        if v != self._exclusiones:
            self._exclusiones = v
            self.cambiada.emit()

    exclusiones = Property(str, _excl_get, _excl_set, notify=cambiada)

    @Slot(result=str)
    def planificarCarpetas(self) -> str:
        base = self.espacio.carpeta
        nombres = folder_service.parse_lines(self._lista)
        if not os.path.isdir(base):
            return "Elija la carpeta donde se crean (Ctrl+O)."
        if not nombres:
            return "Escriba una carpeta por línea (o importe una lista)."
        self._poner(pasos.planificar_carpetas(base, nombres))
        return ""

    @Slot(str, result=str)
    def importar(self, ruta: str) -> str:
        try:
            nombres = folder_service.read_names_from_file(ruta)
        except (OSError, ValueError) as exc:
            return f"No se pudo leer la lista: {exc}"
        self.lista = "\n".join(nombres)
        return ""

    @Slot(result=str)
    def planificarHardlinks(self) -> str:
        carpeta, nombre = self.espacio.carpeta, self._nombre.strip()
        if not os.path.isdir(carpeta):
            return "Elija la carpeta donde se buscan las copias (Ctrl+O)."
        if not nombre or "/" in nombre:
            return "Escriba el nombre exacto de un archivo, sin ruta (p. ej. _metadata.yml)."
        exclusiones = [p.strip() for p in self._exclusiones.split(",") if p.strip()]
        self.tareas.funcion(f"Buscando copias de «{nombre}»", pasos.planificar_hardlinks, carpeta, nombre, exclusiones,
                            operacion="lectura", al_terminar=self._poner,
                            error={"descripcion": f"No se pudo planificar los hardlinks de «{nombre}»", "recurso": carpeta})
        return ""

    @Slot("QVariantList", result=str)
    def planificarUnion(self, indices) -> str:
        """Unir con hardlinks los grupos de duplicados del laboratorio (todos, o los de esos índices)."""
        grupos = self.lab.grupos_para_unir([int(i) for i in (indices or [])])
        if not grupos:
            return "Busque primero los duplicados (y elija un grupo, o se unen todos)."
        self._poner(pasos.planificar_union(self.lab._dup_carpeta or self.espacio.carpeta, grupos))
        return ""

    # -------------------------------------------------------------- ejecución
    @Slot()
    def ejecutar(self) -> None:
        """Paso 4 (la ventana ya confirmó): la escritura; luego 5, la verificación, y 6, el informe."""
        if not self.puedeEjecutar:
            return
        plan = self._plan

        def verificar(_resultado):
            self._verificacion = pasos.verificar(plan)
            return self._verificacion[0], self._verificacion[1]

        self.tareas.funcion(plan.titulo, pasos.ejecutar, plan, operacion="escritura", verificar=verificar,
                            al_terminar=lambda r, p=plan: self._ejecutado(p, r),
                            error={"descripcion": f"«{plan.titulo}» no pudo terminar", "recurso": plan.carpeta})
        self.cambiada.emit()

    def _ejecutado(self, plan: pasos.Plan, r: dict) -> None:
        if plan is not self._plan:
            return
        self._resultado, self._paso = r, 4
        if plan.tipo == "carpetas":
            self._deshacer = list(r.get("creadas", []))
        self.espacio.registrar("Operaciones", f"{plan.titulo}: {r.get('detalle', '')}", plan.carpeta)
        self.cambiada.emit()
        # la verificación de Tareas corre justo después de al_terminar: se recoge en el siguiente ciclo
        from gui_comun.qt import QTimer
        QTimer.singleShot(0, lambda p=plan: self._tras_verificar(p))

    def _tras_verificar(self, plan: pasos.Plan) -> None:
        if plan is not self._plan:
            return
        if self._verificacion is None:
            self._verificacion = pasos.verificar(plan)
        ok, _texto, filas = self._verificacion
        self._comprobados.poner([dict(f, rel=os.path.relpath(f["ruta"], plan.carpeta)) for f in filas])
        self._paso = 5
        texto = pasos.informe(plan, self._resultado, self._verificacion)
        ruta = os.path.join(self.settings.reports_dir(), pasos.nombre_informe(plan))
        try:
            export_service.save_text(texto, ruta)
            self._informe, self._ruta_informe, self._paso = texto, ruta, 6
            self.espacio.history.add_report("Operaciones", ruta, plan.titulo)
        except OSError as exc:
            self._informe = texto
            self.consola.registrar("error", f"No se pudo guardar el informe: {exc}")
        self.cambiada.emit()

    @Slot()
    def deshacer(self) -> None:
        """Borra las carpetas creadas por la última operación, solo si siguen vacías."""
        rutas = list(self._deshacer)
        if not rutas:
            return

        def listo(r):
            quitadas, quedan = r
            self._deshacer = quedan
            self.espacio.registrar("Operaciones", f"Deshecho: {quitadas} carpeta(s) quitadas, {len(quedan)} no vacías", self.espacio.carpeta)
            self.aviso.emit(f"Deshecho: {quitadas} carpeta(s) quitadas" + (f"; {len(quedan)} no estaban vacías y se dejaron" if quedan else ""),
                            "positivo" if not quedan else "aviso")
            self.cambiada.emit()

        self.tareas.funcion("Deshacer la creación de carpetas", folder_service.undo_created, rutas, operacion="eliminacion",
                            al_terminar=listo)
