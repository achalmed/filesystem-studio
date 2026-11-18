"""fs_app/controladores/operacion.py — una escritura en seis pasos visibles (reingeniería 2026-11-02), sobre
`services/pasos.py`. Desde el rediseño del 2026-11-18 (la forma aprobada: la operación abajo, en sus seis pasos) los
pasos se nombran como la regla del espacio de trabajo: 1 Planear · 2 Simular (lo que se escribe y lo que se omite) ·
3 Respaldar (con qué se vuelve atrás) · 4 Aplicar · 5 Verificar (y el informe) · 6 Deshacer.

Seis operaciones: crear carpetas en lote (con importar una lista y deshacer: borra las creadas si siguen vacías),
enlazar con hardlinks las copias idénticas de un nombre (la herramienta del tema de los sitios), unir con hardlinks
los duplicados por contenido elegidos en el laboratorio y, desde el 2026-11-03, quitar duplicados mandando las copias
sobrantes a la papelera (una eliminación: se confirma como tal), renombrar en lote con una expresión regular y una
numeración y mover en lote a otra carpeta (los dos últimos se deshacen). Planificar es lectura; ejecutar es una escritura que la ventana
confirma antes, con sus consecuencias, y que se verifica después aparte del éxito; el informe queda en los reportes.
"""

from __future__ import annotations

import os

from gui_comun.modelos import ModeloLista
from gui_comun.qt import QObject, Property, Signal, Slot

from fs_app.services import export_service, folder_service, pasos

# el estado de la operación de cada tipo (gui_comun.acciones.OPERACIONES): lo que dice la confirmación
ESTADO = {"carpetas": "escritura", "hardlinks": "escritura", "unir": "escritura", "papelera": "eliminacion",
          "renombrar": "escritura", "mover": "escritura"}

# los seis pasos, como los nombra la regla del espacio de trabajo (simular, respaldar, aplicar, verificar)
PASOS = ("Planear", "Simular", "Respaldar", "Aplicar", "Verificar", "Deshacer")

# el paso 3: con qué se vuelve atrás de cada operación, dicho antes de escribir
RESPALDO = {
    "carpetas": "Se anota cada carpeta que se crea: «Deshacer» quita las que sigan vacías.",
    "hardlinks": "No hace falta copia: solo se enlaza contenido idéntico (SHA-256). Se deshace copiando el archivo de nuevo.",
    "unir": "No hace falta copia: solo se enlaza contenido idéntico (SHA-256). Se deshace copiando el archivo de nuevo.",
    "papelera": "La papelera guarda cada copia: se recupera desde Dolphin › Papelera hasta que se vacíe.",
    "renombrar": "Se anota el nombre de antes de cada archivo: «Deshacer» los devuelve mientras sigan libres.",
    "mover": "Se anota la carpeta de antes de cada archivo: «Deshacer» los devuelve mientras sigan libres.",
}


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
        self._deshacer_pares: list[tuple[str, str]] = []
        self._deshecho = False
        self._buscar, self._reemplazo, self._filtro, self._recursivo, self._destino = "", "", "*", False, ""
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

    @Property(int, notify=cambiada)
    def alcanzado(self) -> int:
        """Los pasos hechos de los seis de la banda (`PasosEscritura.alcanzado`): planear, simular y respaldar quedan
        hechos con el plan (el plan es la simulación y nombra con qué se vuelve atrás); aplicar, al ejecutar; verificar,
        al comprobar en el disco; deshacer, al deshacer."""
        if self._plan is None:
            return 0
        if self._deshecho:
            return 6
        return 3 if self._paso < 4 else min(self._paso, 5)

    @Property(str, notify=cambiada)
    def respaldo(self) -> str:
        return RESPALDO.get(self._plan.tipo, "") if self._plan else ""

    @Property(str, notify=cambiada)
    def comoDeshacer(self) -> str:
        """El paso 6: si se puede deshacer desde aquí y cómo."""
        p = self._plan
        if p is None:
            return ""
        if self._deshecho:
            return "Deshecho."
        if self._deshacer_pares:
            return "Se puede deshacer: cada archivo vuelve a su nombre y a su carpeta de antes, si siguen libres."
        if self._deshacer:
            return "Se puede deshacer: se quitan las carpetas creadas que sigan vacías."
        if self._paso < 4:
            return "Nada que deshacer: aún no se ha escrito."
        if p.tipo in ("hardlinks", "unir"):
            return "Un hardlink se deshace copiando el archivo de nuevo (Dolphin › Copiar y pegar en su sitio)."
        if p.tipo == "papelera":
            return "Las copias se recuperan desde Dolphin › Papelera (Restaurar) hasta que se vacíe."
        return "Nada que deshacer: lo escrito ya cambió desde entonces."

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
        return (self._plan is not None and self._paso < 4 and bool(self._plan.afectados) and not self._plan.bloqueado
                and not self.tareas.activa)

    @Property(bool, notify=cambiada)
    def bloqueado(self) -> bool:
        return bool(self._plan and self._plan.bloqueado)

    @Property(str, notify=cambiada)
    def estadoOperacion(self) -> str:
        """escritura · eliminacion: lo que la confirmación nombra (quitar duplicados es una eliminación)."""
        return ESTADO.get(self._plan.tipo, "escritura") if self._plan else "escritura"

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
        return bool(self._deshacer) or bool(self._deshacer_pares)

    @Property(str, notify=cambiada)
    def textoDeshacer(self) -> str:
        return "Deshacer el renombrado o el movimiento…" if self._deshacer_pares else "Deshacer la creación…"

    @Slot(result=str)
    def consecuencias(self) -> str:
        """El texto de la confirmación: qué se escribe y qué se omite."""
        p = self._plan
        if p is None:
            return ""
        verbo = {"carpetas": "Se crearán", "hardlinks": "Se convertirán en hardlinks", "unir": "Se convertirán en hardlinks",
                 "papelera": "Irán a la papelera", "renombrar": "Se renombrarán", "mover": "Se moverán"}[p.tipo]
        texto = f"{verbo} {len(p.afectados)} elemento(s) en {p.carpeta}."
        if p.conflictos:
            texto += f" {len(p.conflictos)} se omiten (paso 3)."
        if p.tipo in ("hardlinks", "unir"):
            texto += (" Un hardlink comparte los datos con su fuente: el contenido no cambia, pero desde ahora editar uno edita "
                      "todos. Se deshace copiando el archivo de nuevo.")
        elif p.tipo == "papelera":
            liberados = sum(os.path.getsize(r) for r, _c in p.interno if os.path.isfile(r))
            texto += (f" Se liberan unos {pasos.format_size(liberados)} cuando se vacíe la papelera; mientras tanto se "
                      "recuperan desde ella (Dolphin › Papelera). En cada grupo se conserva una copia.")
        elif p.tipo in ("renombrar", "mover"):
            texto += " Se pueden deshacer mientras los nombres de antes sigan libres."
        else:
            texto += " Se pueden deshacer mientras sigan vacías."
        return texto

    def _poner(self, plan: pasos.Plan) -> None:
        self._plan, self._paso, self._resultado, self._verificacion = plan, 1, {}, None
        self._deshecho = False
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

    @Slot("QVariantList", result=str)
    def planificarPapelera(self, indices) -> str:
        """Quitar los duplicados de los grupos del laboratorio (todos, o los de esos índices) mandando a la papelera las
        copias sobrantes; en cada grupo se conserva la de ruta más corta."""
        grupos = self.lab.grupos_para_papelera([int(i) for i in (indices or [])])
        if not grupos:
            return "Busque primero los duplicados (y elija un grupo, o se quitan los de todos)."
        self._poner(pasos.planificar_papelera(self.lab._dup_carpeta or self.espacio.carpeta, grupos))
        return ""

    def _prop(nombre):
        def leer(self):
            return getattr(self, nombre)

        def escribir(self, v):
            if v != getattr(self, nombre):
                setattr(self, nombre, v)
                self.cambiada.emit()
        return leer, escribir

    buscar = Property(str, *_prop("_buscar"), notify=cambiada)
    reemplazo = Property(str, *_prop("_reemplazo"), notify=cambiada)
    filtro = Property(str, *_prop("_filtro"), notify=cambiada)
    recursivo = Property(bool, *_prop("_recursivo"), notify=cambiada)
    destino = Property(str, *_prop("_destino"), notify=cambiada)

    @Slot(result=str)
    def planificarRenombrar(self) -> str:
        carpeta = self.espacio.carpeta
        if not os.path.isdir(carpeta):
            return "Elija la carpeta donde se renombra (Ctrl+O)."
        if not self._buscar:
            return "Escriba qué se busca en el nombre (una expresión regular: «^IMG_», «\\s+», «(\\d+)»…)."
        try:
            self._poner(pasos.planificar_renombrar(carpeta, self._buscar, self._reemplazo, self._filtro, self._recursivo))
        except (pasos.re.error, IndexError) as exc:
            return f"La expresión o el reemplazo no son válidos: {exc}"
        return ""

    @Slot(result=str)
    def planificarMover(self) -> str:
        carpeta = self.espacio.carpeta
        if not os.path.isdir(carpeta):
            return "Elija la carpeta de donde se mueve (Ctrl+O)."
        if not self._destino:
            return "Elija la carpeta de destino."
        self._poner(pasos.planificar_mover(carpeta, self._filtro, self._destino, self._recursivo))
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

        self.tareas.funcion(plan.titulo, pasos.ejecutar, plan, operacion=ESTADO.get(plan.tipo, "escritura"), verificar=verificar,
                            al_terminar=lambda r, p=plan: self._ejecutado(p, r),
                            error={"descripcion": f"«{plan.titulo}» no pudo terminar", "recurso": plan.carpeta})
        self.cambiada.emit()

    def _ejecutado(self, plan: pasos.Plan, r: dict) -> None:
        if plan is not self._plan:
            return
        self._resultado, self._paso = r, 4
        self._deshacer = list(r.get("creadas", [])) if plan.tipo == "carpetas" else []
        self._deshacer_pares = list(r.get("pares", []))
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
        """Borra las carpetas creadas por la última operación, solo si siguen vacías; o devuelve a su nombre lo renombrado
        o movido, solo si su nombre de antes sigue libre."""
        if self._deshacer_pares:
            pares = list(self._deshacer_pares)

            def vuelto(r):
                vueltos, quedan = r
                self._deshacer_pares = quedan
                self._deshecho = vueltos > 0 and not quedan
                self.espacio.registrar("Operaciones", f"Deshecho: {vueltos} archivo(s) a su nombre, {len(quedan)} no", self.espacio.carpeta)
                self.aviso.emit(f"Deshecho: {vueltos} archivo(s) vuelven a su nombre" + (f"; {len(quedan)} no (su nombre de antes ya está ocupado)" if quedan else ""),
                                "positivo" if not quedan else "aviso")
                self.cambiada.emit()

            self.tareas.funcion("Deshacer el renombrado o el movimiento", pasos.deshacer_pares, pares, operacion="escritura",
                                al_terminar=vuelto)
            return
        rutas = list(self._deshacer)
        if not rutas:
            return

        def listo(r):
            quitadas, quedan = r
            self._deshacer = quedan
            self._deshecho = quitadas > 0 and not quedan
            self.espacio.registrar("Operaciones", f"Deshecho: {quitadas} carpeta(s) quitadas, {len(quedan)} no vacías", self.espacio.carpeta)
            self.aviso.emit(f"Deshecho: {quitadas} carpeta(s) quitadas" + (f"; {len(quedan)} no estaban vacías y se dejaron" if quedan else ""),
                            "positivo" if not quedan else "aviso")
            self.cambiada.emit()

        self.tareas.funcion("Deshacer la creación de carpetas", folder_service.undo_created, rutas, operacion="eliminacion",
                            al_terminar=listo)
