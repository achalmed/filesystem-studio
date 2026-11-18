"""fs_app/controladores/laboratorio.py — el laboratorio de una carpeta (reingeniería 2026-11-02).

Lo que la ventana muestra de la carpeta de análisis (`Espacio.carpeta`), al estilo de Baobab, WizTree, Czkawka y
FreeFileSync:
- **Mapa**: el árbol de carpetas con tamaño y porcentaje (perezoso, desde el análisis; ordenable por cabecera) y el
  *treemap* de dos niveles de la carpeta actual (`mapa(ancho, alto)`) o sus anillos (`anillos()`, 2026-11-03), con
  migas para subir y un inspector (lo que contiene, de mayor a menor); `actualizar()` reanaliza solo las carpetas que
  cambiaron y `reanalizarCarpeta(ruta)` lee de nuevo una rama entera;
- **Extensiones**: archivos y bytes por extensión y por categoría, y las barras para `Grafico`;
- **Duplicados**: por contenido (`services/duplicados.py`), con el espacio desperdiciado;
- **Enlaces simbólicos**: destino, rotos, fuera de la carpeta (los hardlinks los detecta `Hardlinks`, como antes);
- **Comparar**: dos carpetas lado a lado (`services/comparar.py`);
- **Informe de auditoría**: tamaños, tipos, duplicados y enlaces de la carpeta, en Markdown.

Todo lo largo corre como tarea cancelable con su estado (`operacion="lectura"`); los fallos se presentan como errores.
Ninguna escritura aquí salvo los informes: las escrituras son de `Operacion` (seis pasos).
"""

from __future__ import annotations

import os
import time

from gui_comun.format import format_size, stamp_for_filename
from gui_comun.modelos import ModeloArbol, ModeloLista, ModeloTabla
from gui_comun.qt import QModelIndex, QObject, Property, Signal, Slot

from fs_app.services import analisis, comparar, duplicados, export_service, info_service

COLUMNAS_ARBOL = ("Carpeta", "Tamaño", "%", "Archivos")
COLUMNAS_EXT = (("Extensión", "ext"), ("Categoría", "categoria"), ("Archivos", "archivos"), ("Tamaño", "tamano"), ("%", "porcentaje"))
COLUMNAS_DUP = ("Grupo / copia", "Tamaño", "Copias", "Desperdicio")


def _pct(parte: int, total: int) -> str:
    return f"{parte * 100 / total:.1f} %".replace(".", ",") if total else "—"


class Laboratorio(QObject):
    analisisCambiado = Signal()
    actualCambiado = Signal()
    duplicadosCambiados = Signal()
    comparacionCambiada = Signal()
    aviso = Signal(str, str)

    def __init__(self, espacio, settings, consola, tareas, parent=None):
        super().__init__(parent)
        self.espacio, self.settings, self.consola, self.tareas = espacio, settings, consola, tareas
        self._analisis: analisis.Analisis | None = None
        self._actual = ""
        self._ocultos = True
        self._arbol = ModeloArbol(COLUMNAS_ARBOL, parent=self)
        self._contenido = ModeloLista(("nombre", "ruta", "tamano", "texto", "porcentaje", "fraccion", "carpeta", "categoria", "icono", "rama"),
                                     parent=self)
        self._extensiones = ModeloTabla(COLUMNAS_EXT, parent=self)
        self._categorias = ModeloLista(("categoria", "nombre", "archivos", "tamano", "texto", "fraccion"), parent=self)
        self._dup_modelo = ModeloArbol(COLUMNAS_DUP, parent=self)
        self._dup: list[duplicados.GrupoDuplicado] = []
        self._dup_carpeta = ""
        self._simbolicos = ModeloLista(("ruta", "rel", "destino", "roto", "absoluto", "fuera"), parent=self)
        self._comparacion = ModeloLista(("rel", "estado", "tipo", "tamA", "tamB", "textoA", "textoB", "profundidad"), parent=self)
        self._comp: dict = {}
        self._filtro_comp = ""
        self._carpeta_b = ""
        self._informe = ""
        self._ruta_informe = ""
        espacio.carpetaCambiada.connect(self._carpeta_cambiada)

    arbol = Property(QObject, lambda self: self._arbol, constant=True)
    contenido = Property(QObject, lambda self: self._contenido, constant=True)
    extensiones = Property(QObject, lambda self: self._extensiones, constant=True)
    categorias = Property(QObject, lambda self: self._categorias, constant=True)
    duplicados = Property(QObject, lambda self: self._dup_modelo, constant=True)
    simbolicos = Property(QObject, lambda self: self._simbolicos, constant=True)
    comparacion = Property(QObject, lambda self: self._comparacion, constant=True)

    def _carpeta_cambiada(self) -> None:
        """Otra carpeta de análisis: lo analizado de la anterior ya no vale."""
        self._analisis, self._actual = None, ""
        for m in (self._contenido, self._categorias, self._simbolicos):
            m.poner([])
        self._arbol.poner([])
        self._extensiones.poner([])
        self.analisisCambiado.emit()
        self.actualCambiado.emit()

    # ------------------------------------------------------------------ análisis
    @Property(bool, notify=analisisCambiado)
    def hayAnalisis(self) -> bool:
        return self._analisis is not None

    @Property(bool, notify=analisisCambiado)
    def ocultos(self) -> bool:
        return self._ocultos

    @Slot(bool)
    def fijarOcultos(self, valor: bool) -> None:
        if bool(valor) != self._ocultos:
            self._ocultos = bool(valor)
            self.analisisCambiado.emit()

    @Slot()
    def analizar(self) -> None:
        self._analizar(incremental=False)

    @Slot()
    def actualizar(self) -> None:
        """Análisis incremental (2026-11-03): con un análisis de la misma carpeta, solo se leen del disco las carpetas cuya
        fecha cambió (algo se creó, borró o renombró dentro); el resto se toma del análisis anterior. Sin análisis previo,
        es el completo."""
        self._analizar(incremental=True)

    def _analizar(self, incremental: bool) -> None:
        carpeta = self.espacio.carpeta
        if not os.path.isdir(carpeta):
            self.aviso.emit("Elija una carpeta de análisis válida (Ctrl+O).", "aviso")
            return
        previo = self._analisis if incremental else None
        # sin exclusiones: un analizador de espacio cuenta todo lo que ocupa (también node_modules o .git)
        self.tareas.funcion(f"{'Actualizando' if previo else 'Analizando'} {self.espacio.nombreCarpeta}", analisis.escanear, carpeta,
                            ocultos=self._ocultos, previo=previo, operacion="lectura",
                            al_terminar=self._analizado,
                            error={"descripcion": f"No se pudo analizar «{self.espacio.nombreCarpeta}»", "recurso": carpeta})

    @Slot(str)
    def reanalizarCarpeta(self, ruta: str) -> None:
        """Lee de nuevo del disco una rama entera del análisis (también lo editado en su sitio) y rehace las cuentas."""
        if self._analisis is None or self._analisis.buscar(ruta) is None:
            return
        actual = self._actual
        self.tareas.funcion(f"Reanalizando {os.path.basename(ruta) or ruta}", analisis.reescanear, self._analisis, ruta,
                            operacion="lectura", al_terminar=lambda a, r=actual: self._analizado(a, r),
                            error={"descripcion": f"No se pudo reanalizar «{os.path.basename(ruta)}»", "recurso": ruta})

    def _analizado(self, a: analisis.Analisis, volver: str = "") -> None:
        if a.raiz.ruta != os.path.normpath(self.espacio.carpeta):
            return
        volver = volver or (self._actual if self._analisis is not None else "")
        self._analisis = a
        self._arbol.poner([self._nodo_arbol(a.raiz, a.raiz.tamano)])
        total = sum(v[1] for v in a.extensiones.values()) or 1
        self._extensiones.poner([{"ext": ext, "categoria": analisis.NOMBRE_CATEGORIA[analisis.categoria(ext)], "archivos": str(n),
                                  "tamano": format_size(b), "porcentaje": _pct(b, total),
                                  "crudo": {"archivos": n, "tamano": b, "porcentaje": b},
                                  "icono": {"ext": "text-x-generic"}}
                                 for ext, (n, b) in sorted(a.extensiones.items(), key=lambda kv: -kv[1][1])])
        self._categorias.poner([{"categoria": c, "nombre": analisis.NOMBRE_CATEGORIA[c], "archivos": n, "tamano": b,
                                 "texto": f"{format_size(b)} · {n} archivo{'' if n == 1 else 's'}", "fraccion": b / total}
                                for c, (n, b) in sorted(a.categorias.items(), key=lambda kv: -kv[1][1])])
        self._simbolicos.poner([dict(s, rel=os.path.relpath(s["ruta"], a.raiz.ruta))
                                for s in duplicados.simbolicos(a.simbolicos, a.raiz.ruta)])
        leidas = (f" · {a.leidas} carpeta(s) leídas del disco, {a.reutilizadas} sin cambios" if a.reutilizadas else "")
        self.consola.registrar("ok", f"Análisis: {format_size(a.raiz.tamano)} en {a.raiz.archivos} archivos y "
                                     f"{a.raiz.carpetas} carpetas · {self.resumen}{leidas}")
        self.espacio.registrar("Laboratorio", f"Análisis: {format_size(a.raiz.tamano)}{leidas}", a.raiz.ruta)
        self.analisisCambiado.emit()
        self.irA(volver if volver and a.buscar(volver) is not None else a.raiz.ruta)

    def _nodo_arbol(self, n: analisis.Nodo, total: int) -> dict:
        return {"valores": [n.nombre, format_size(n.tamano), _pct(n.tamano, total), str(n.archivos)],
                "orden": [n.nombre, n.tamano, n.tamano, n.archivos],          # el orden por cabecera, con los valores crudos
                "icono": "folder" if not n.error else "folder-locked", "nivel": "negativo" if n.error else "",
                "ruta": n.ruta, "fraccion": n.tamano / total if total else 0, "tamano": n.tamano,
                "hijos": (lambda nodo, n=n, total=total: [self._nodo_arbol(h, total) for h in n.hijos]) if n.hijos else []}

    @Property("QVariantMap", notify=analisisCambiado)
    def cifras(self) -> dict:
        """Las cifras de la franja superior (vacío sin análisis)."""
        a = self._analisis
        if a is None:
            return {}
        rotos = sum(1 for s in self._simbolicos.todas() if s["roto"])
        return {"tamano": format_size(a.raiz.tamano), "archivos": a.raiz.archivos, "carpetas": a.raiz.carpetas,
                "ahorro": format_size(a.ahorro_hardlinks), "hayAhorro": a.ahorro_hardlinks > 0,
                "simbolicos": len(a.simbolicos), "rotos": rotos, "ilegibles": len(a.ilegibles),
                "desperdicio": format_size(sum(g.desperdicio for g in self._dup)) if self._dup else "",
                "gruposDuplicados": len(self._dup)}

    @Property(str, notify=analisisCambiado)
    def resumen(self) -> str:
        c = self.cifras
        if not c:
            return "Sin analizar (F5)"
        partes = [c["tamano"], f"{c['archivos']} archivos", f"{c['carpetas']} carpetas"]
        if c["hayAhorro"]:
            partes.append(f"{c['ahorro']} compartidos por hardlinks")
        if c["rotos"]:
            partes.append(f"{c['rotos']} enlaces rotos")
        if c["ilegibles"]:
            partes.append(f"{c['ilegibles']} sin permiso de lectura")
        return " · ".join(partes)

    # ------------------------------------------------------------------ mapa
    @Property(str, notify=actualCambiado)
    def actual(self) -> str:
        return self._actual

    @Property("QVariantList", notify=actualCambiado)
    def migas(self) -> list:
        a = self._analisis
        if a is None or not self._actual:
            return []
        salida = [{"nombre": a.raiz.nombre, "ruta": a.raiz.ruta}]
        if self._actual != a.raiz.ruta:
            ruta = a.raiz.ruta
            for parte in os.path.relpath(self._actual, a.raiz.ruta).split(os.sep):
                ruta = os.path.join(ruta, parte)
                salida.append({"nombre": parte, "ruta": ruta})
        return salida

    @Property("QVariantMap", notify=actualCambiado)
    def nodoActual(self) -> dict:
        n = self._analisis.buscar(self._actual) if self._analisis and self._actual else None
        if n is None:
            return {}
        total = self._analisis.raiz.tamano
        return {"nombre": n.nombre, "ruta": n.ruta, "tamano": format_size(n.tamano), "archivos": n.archivos,
                "carpetas": n.carpetas, "porcentaje": _pct(n.tamano, total), "error": n.error,
                "esRaiz": n.ruta == self._analisis.raiz.ruta}

    @Slot(str)
    def irA(self, ruta: str) -> None:
        """Entra en una carpeta analizada (clic en el mapa, en el árbol o en las migas)."""
        n = self._analisis.buscar(ruta) if self._analisis else None
        if n is None:
            return
        self._actual = n.ruta
        filas = [{"nombre": h.nombre, "ruta": h.ruta, "tamano": h.tamano, "texto": format_size(h.tamano),
                  "porcentaje": _pct(h.tamano, n.tamano), "fraccion": h.tamano / n.tamano if n.tamano else 0,
                  "carpeta": True, "categoria": "carpeta", "icono": "folder"} for h in n.hijos]
        filas += [{"nombre": nom, "ruta": os.path.join(n.ruta, nom), "tamano": t, "texto": format_size(t),
                   "porcentaje": _pct(t, n.tamano), "fraccion": t / n.tamano if n.tamano else 0, "carpeta": False,
                   "categoria": analisis.categoria(ext), "icono": info_service.tipo_e_icono(nom, False)[1]}
                  for nom, t, ext in n.sueltos]
        filas.sort(key=lambda f: -f["tamano"])
        # la rama: el mismo número (y color) que su segmento en el primer anillo; lo que allí va junto, -1 (gris)
        for i, f in enumerate(filas):
            f["rama"] = i if f["tamano"] > 0 and f["fraccion"] >= analisis.MINIMO_ANILLO else -1
        self._contenido.poner(filas[:500])
        self.actualCambiado.emit()

    @Slot()
    def subir(self) -> None:
        if self._analisis and self._actual and self._actual != self._analisis.raiz.ruta:
            self.irA(os.path.dirname(self._actual))

    @Slot(float, float, result="QVariantList")
    def mapa(self, ancho: float, alto: float) -> list:
        n = self._analisis.buscar(self._actual) if self._analisis and self._actual else None
        if n is None or ancho < 10 or alto < 10:
            return []
        rects = analisis.mapa(n, ancho, alto)
        for r in rects:
            r["texto"] = format_size(r["tamano"])
        return rects

    @Slot(result="QVariantList")
    def anillos(self) -> list:
        """Los anillos (*sunburst*) de la carpeta actual: cuatro niveles; cada segmento con su inicio y fin en la vuelta."""
        n = self._analisis.buscar(self._actual) if self._analisis and self._actual else None
        if n is None:
            return []
        segmentos = analisis.anillos(n)
        for g in segmentos:
            g["texto"] = format_size(g["tamano"])
        return segmentos

    @Slot(str, result="QVariantList")
    def propiedades(self, ruta: str) -> list:
        return [{"clave": k, "valor": v} for k, v in info_service.propiedades(ruta)] if ruta and os.path.lexists(ruta) else []

    @Property("QVariantMap", notify=analisisCambiado)
    def barrasExtensiones(self) -> dict:
        """Las doce extensiones que más pesan, para `Grafico` (barras: categorías y valores en MB)."""
        a = self._analisis
        if a is None:
            return {}
        top = sorted(a.extensiones.items(), key=lambda kv: -kv[1][1])[:12]
        return {"categorias": [e for e, _ in top], "valores": [round(b / 1048576, 2) for _, (_n, b) in top],
                "maximo": max([round(b / 1048576, 2) for _, (_n, b) in top] or [1]) * 1.1}

    @Slot(result=str)
    def rutaSugeridaExtensiones(self) -> str:
        return os.path.join(self.settings.reports_dir(), f"extensiones-{stamp_for_filename()}.csv")

    @Slot(str, result=str)
    def exportarExtensiones(self, ruta: str) -> str:
        """Las extensiones del análisis (archivos y bytes) en CSV, Markdown o Excel según la extensión de `ruta` (los
        formatos de la herramienta Extensiones de antes); devuelve el error, si lo hay."""
        a = self._analisis
        if a is None or not ruta:
            return "Analice primero la carpeta (F5)."
        total = sum(v[1] for v in a.extensiones.values()) or 1
        cabeceras = ["Extensión", "Categoría", "Archivos", "Tamaño (bytes)", "% del espacio"]
        filas = [[ext, analisis.NOMBRE_CATEGORIA[analisis.categoria(ext)], n, b, round(b * 100 / total, 2)]
                 for ext, (n, b) in sorted(a.extensiones.items(), key=lambda kv: -kv[1][1])]
        fmt = ruta.rsplit(".", 1)[-1].lower() if "." in os.path.basename(ruta) else "csv"
        try:
            if fmt == "md":
                export_service.save_markdown_table(f"Espacio por extensión — {a.raiz.ruta}", cabeceras, filas, ruta, intro=self.resumen)
            elif fmt == "xlsx":
                export_service.save_excel(cabeceras, filas, ruta, sheet_title="Extensiones")
            else:
                export_service.save_csv(cabeceras, filas, ruta)
        except (RuntimeError, OSError) as exc:
            return str(exc)
        self.espacio.history.add_report("Laboratorio", ruta, f"Extensiones ({fmt})")
        self.espacio.registrar("Laboratorio", "Extensiones exportadas", ruta)
        return ""

    # ------------------------------------------------------------- duplicados
    @Property(str, notify=duplicadosCambiados)
    def resumenDuplicados(self) -> str:
        if not self._dup_carpeta:
            return ""
        if not self._dup:
            return "Sin duplicados por contenido."
        copias = sum(len(g.copias) for g in self._dup)
        return (f"{len(self._dup)} grupos · {copias} copias · {format_size(sum(g.desperdicio for g in self._dup))} "
                "desperdiciados (lo que se recuperaría dejando una copia o uniéndolas con hardlinks)")

    @Property(bool, notify=duplicadosCambiados)
    def hayDuplicados(self) -> bool:
        return bool(self._dup)

    @Slot(int)
    def buscarDuplicados(self, minimo_kb: int = 1) -> None:
        carpeta = self.espacio.carpeta
        if not os.path.isdir(carpeta):
            return
        self.tareas.funcion(f"Buscando duplicados en {self.espacio.nombreCarpeta}", duplicados.buscar, carpeta,
                            minimo=max(1, int(minimo_kb)) * 1024 if minimo_kb > 0 else 1, ocultos=self._ocultos,
                            operacion="lectura", al_terminar=lambda g, c=carpeta: self._duplicados_listos(c, g),
                            error={"descripcion": "No se pudo buscar duplicados", "recurso": carpeta})

    def _duplicados_listos(self, carpeta: str, grupos: list) -> None:
        self._dup, self._dup_carpeta = grupos, carpeta
        nodos = []
        for i, g in enumerate(grupos, 1):
            hijos = []
            for c in g.copias:
                hijos.append({"valores": [os.path.relpath(c.ruta, carpeta), format_size(g.tamano), "", ""],
                              "icono": info_service.tipo_e_icono(c.ruta, False)[1], "ruta": c.ruta})
                hijos += [{"valores": [os.path.relpath(o, carpeta) + " (mismo inodo)", "", "", ""], "icono": "link",
                           "nivel": "inactivo", "ruta": o} for o in c.otros_nombres]
            nodos.append({"valores": [f"Grupo {i} — {os.path.basename(g.copias[0].ruta)}", format_size(g.tamano), str(len(g.copias)),
                                      format_size(g.desperdicio)], "icono": "edit-copy", "nivel": "neutro", "grupo": i - 1,
                          "hash": g.hash, "ruta": g.copias[0].ruta, "hijos": hijos})
        self._dup_modelo.poner(nodos)
        self.duplicadosCambiados.emit()
        self.analisisCambiado.emit()
        self.consola.registrar("ok", self.resumenDuplicados)

    def grupos_para_unir(self, indices: list[int] | None = None) -> list[tuple[str, list[str]]]:
        """Los grupos (todos, o los de esos índices) como (hash, todas sus rutas) para `pasos.planificar_union`."""
        elegidos = self._dup if not indices else [self._dup[i] for i in indices if 0 <= i < len(self._dup)]
        return [(g.hash, [c.ruta for c in g.copias] + [o for c in g.copias for o in c.otros_nombres]) for g in elegidos]

    def grupos_para_papelera(self, indices: list[int] | None = None) -> list[dict]:
        """Los grupos (todos, o los de esos índices) para `pasos.planificar_papelera`: se conserva la copia de ruta más
        corta (la original, casi siempre: «informe.pdf» antes que «respaldo/informe (1).pdf»); de las demás, todos los
        nombres de su inodo."""
        elegidos = self._dup if not indices else [self._dup[i] for i in indices if 0 <= i < len(self._dup)]
        salida = []
        for g in elegidos:
            if len(g.copias) < 2:
                continue
            copias = sorted(g.copias, key=lambda c: (len(c.ruta), c.ruta))
            salida.append({"conservar": copias[0].ruta, "tamano": g.tamano,
                           "quitar": [[c.ruta] + list(c.otros_nombres) for c in copias[1:]]})
        return salida

    @Slot(QModelIndex, result=int)
    def grupoDe(self, indice) -> int:
        """El grupo de una fila del árbol de duplicados (la del grupo o la de una de sus copias); −1 si ninguno."""
        while indice.isValid():
            d = self._dup_modelo.datos(indice)
            if "grupo" in d:
                return d["grupo"]
            indice = indice.parent()
        return -1

    @Slot(QModelIndex, result=str)
    def rutaDe(self, indice) -> str:
        return self._dup_modelo.datos(indice).get("ruta", "") if indice.isValid() else ""

    # ----------------------------------------------------------------- arbol
    @Slot(QModelIndex, result=str)
    def rutaArbol(self, indice) -> str:
        return self._arbol.datos(indice).get("ruta", "") if indice.isValid() else ""

    # --------------------------------------------------------------- comparar
    @Property(str, notify=comparacionCambiada)
    def carpetaB(self) -> str:
        return self._carpeta_b

    @Property(str, notify=comparacionCambiada)
    def carpetaBCorta(self) -> str:
        casa = os.path.expanduser("~")
        return "~" + self._carpeta_b[len(casa):] if self._carpeta_b.startswith(casa + os.sep) else self._carpeta_b

    @Slot(str, bool)
    def comparar(self, carpeta_b: str, por_contenido: bool) -> None:
        a = self.espacio.carpeta
        b = os.path.abspath(os.path.expanduser(carpeta_b.strip())) if carpeta_b.strip() else ""
        if not os.path.isdir(a) or not os.path.isdir(b):
            self.aviso.emit("Elija las dos carpetas que se comparan.", "aviso")
            return
        if os.path.normpath(a) == os.path.normpath(b):
            self.aviso.emit("Las dos carpetas son la misma.", "aviso")
            return
        self._carpeta_b = b
        self.comparacionCambiada.emit()
        self.tareas.funcion("Comparando carpetas", comparar.comparar, a, b, por_contenido=por_contenido, ocultos=self._ocultos,
                            operacion="lectura", al_terminar=self._comparado,
                            error={"descripcion": "No se pudo comparar las carpetas", "recurso": b})

    def _comparado(self, c: dict) -> None:
        self._comp = c
        self._poner_comparacion()

    def _poner_comparacion(self) -> None:
        filas = [dict(f, textoA=format_size(f["tamA"]) if f["tamA"] >= 0 and f["tipo"] == "archivo" else "",
                      textoB=format_size(f["tamB"]) if f["tamB"] >= 0 and f["tipo"] == "archivo" else "")
                 for f in self._comp.get("filas", []) if not self._filtro_comp or f["estado"] == self._filtro_comp]
        self._comparacion.poner(filas)
        self.comparacionCambiada.emit()

    @Slot(str)
    def filtrarComparacion(self, estado: str) -> None:
        self._filtro_comp = estado if estado in comparar.ESTADOS else ""
        self._poner_comparacion()

    @Property("QVariantMap", notify=comparacionCambiada)
    def cuentaComparacion(self) -> dict:
        return dict(self._comp.get("cuenta", {}), filtro=self._filtro_comp, hay=bool(self._comp))

    # ---------------------------------------------------------------- informe
    @Property(str, notify=analisisCambiado)
    def informe(self) -> str:
        return self._informe

    @Property(str, notify=analisisCambiado)
    def rutaInforme(self) -> str:
        return self._ruta_informe

    @Slot()
    def generarInforme(self) -> None:
        """El informe de auditoría de la carpeta en Markdown, guardado en la carpeta de reportes."""
        a = self._analisis
        if a is None:
            self.aviso.emit("Analice primero la carpeta (F5).", "aviso")
            return
        texto = self._texto_informe(a)
        ruta = os.path.join(self.settings.reports_dir(), f"auditoria-{stamp_for_filename()}.md")
        try:
            export_service.save_text(texto, ruta)
        except OSError as exc:
            from gui_comun import errores
            e = errores.predeterminado()
            if e is not None:
                e.desde_excepcion(exc, "No se pudo guardar el informe de auditoría", recurso=ruta)
            return
        self._informe, self._ruta_informe = texto, ruta
        self.espacio.history.add_report("Laboratorio", ruta, "Informe de auditoría")
        self.espacio.registrar("Laboratorio", "Informe de auditoría", ruta)
        self.analisisCambiado.emit()

    def _texto_informe(self, a: analisis.Analisis) -> str:
        lineas = ["# Informe de auditoría de una carpeta", "", f"- **Fecha:** {time.strftime('%Y-%m-%d %H:%M:%S')}",
                  f"- **Carpeta:** `{a.raiz.ruta}`", "- **Herramienta:** Filesystem Studio — laboratorio", "", "## Resumen", "",
                  "| Indicador | Valor |", "| --- | ---: |", f"| Tamaño (cada inodo una vez) | {format_size(a.raiz.tamano)} |",
                  f"| Archivos | {a.raiz.archivos} |", f"| Carpetas | {a.raiz.carpetas} |",
                  f"| Compartido por hardlinks | {format_size(a.ahorro_hardlinks)} |", f"| Enlaces simbólicos | {len(a.simbolicos)} |",
                  f"| Enlaces simbólicos rotos | {sum(1 for s in self._simbolicos.todas() if s['roto'])} |",
                  f"| Sin permiso de lectura | {len(a.ilegibles)} |"]
        if self._dup and self._dup_carpeta == a.raiz.ruta:
            lineas.append(f"| Duplicados por contenido | {len(self._dup)} grupos · {format_size(sum(g.desperdicio for g in self._dup))} |")
        lineas += ["", "## Carpetas que más ocupan", "", "| Carpeta | Tamaño | % |", "| --- | ---: | ---: |"]
        lineas += [f"| `{os.path.relpath(h.ruta, a.raiz.ruta)}` | {format_size(h.tamano)} | {_pct(h.tamano, a.raiz.tamano)} |" for h in a.raiz.hijos[:20]]
        lineas += ["", "## Por categoría", "", "| Categoría | Archivos | Tamaño |", "| --- | ---: | ---: |"]
        lineas += [f"| {analisis.NOMBRE_CATEGORIA[c]} | {n} | {format_size(b)} |" for c, (n, b) in sorted(a.categorias.items(), key=lambda kv: -kv[1][1])]
        lineas += ["", "## Archivos más grandes", ""]
        lineas += [f"- {format_size(t)} — `{os.path.relpath(r, a.raiz.ruta)}`" for t, r in a.mayores[:20]]
        rotos = [s for s in self._simbolicos.todas() if s["roto"]]
        if rotos:
            lineas += ["", "## Enlaces simbólicos rotos", ""] + [f"- `{s['rel']}` → `{s['destino']}`" for s in rotos]
        if self._dup and self._dup_carpeta == a.raiz.ruta:
            lineas += ["", "## Duplicados (los 20 que más desperdician)", ""]
            for g in self._dup[:20]:
                lineas.append(f"- {format_size(g.desperdicio)} · {len(g.copias)} copias: " +
                              ", ".join(f"`{os.path.relpath(c.ruta, a.raiz.ruta)}`" for c in g.copias))
        return "\n".join(lineas) + "\n"
