"""services/pasos.py — las escrituras de Filesystem Studio en seis pasos visibles (reingeniería 2026-11-02; sin Qt):

    1 Plan          qué se va a hacer y con qué opciones
    2 Afectados     cada archivo o carpeta que se escribirá, con la acción
    3 Conflictos    lo que no se puede hacer o se omitirá, y por qué (no se ejecuta)
    4 Ejecutar      la escritura (la ventana confirma antes; `operacion="escritura"`)
    5 Verificar     una comprobación aparte del éxito: cada carpeta existe; cada par comparte inodo
    6 Informe       el resultado en Markdown, guardado en la carpeta de reportes

Tres operaciones: `carpetas` (crear carpetas en lote, `folder_service`), `hardlinks` (enlazar las copias idénticas de
un nombre: la herramienta del tema de los sitios, `plan_links` del creador) y `unir` (unir con hardlinks los grupos de
duplicados por contenido elegidos). Las dos últimas enlazan con el `_atomic_link` de `script_hardlinks-creator`.
"""

from __future__ import annotations

import os
import time
from dataclasses import dataclass, field

from gui_comun.format import format_size
from fs_app.services import folder_service, hardlink_service

NOMBRES = {"carpetas": "Crear carpetas en lote", "hardlinks": "Enlazar copias de un nombre con hardlinks",
           "unir": "Unir duplicados con hardlinks"}


@dataclass
class Plan:
    tipo: str
    carpeta: str
    descripcion: str
    afectados: list[dict] = field(default_factory=list)       # {ruta, accion, detalle}
    conflictos: list[dict] = field(default_factory=list)      # {ruta, motivo}
    interno: object = None                                    # los nombres o el LinkPlan
    hecho_en: float = field(default_factory=time.time)

    @property
    def titulo(self) -> str:
        return NOMBRES.get(self.tipo, self.tipo)


# ---------------------------------------------------------------------------------------------------- planes
def planificar_carpetas(base: str, nombres: list[str]) -> Plan:
    plan = Plan("carpetas", base, f"Crear {len(nombres)} carpeta(s) dentro de {base} (las intermedias que falten "
                                  "también); las que ya existen se omiten.", interno=list(nombres))
    for item in folder_service.plan_folders(base, nombres):
        ruta = os.path.join(base, item.name)
        if item.status == folder_service.ST_OK:
            plan.afectados.append({"ruta": ruta, "accion": "crear", "detalle": ""})
        elif item.status == folder_service.ST_EXISTS:
            plan.conflictos.append({"ruta": ruta, "motivo": "ya existe: se omite"})
        else:
            plan.conflictos.append({"ruta": item.name, "motivo": item.note or "nombre no válido"})
    return plan


def _desde_link_plan(tipo: str, lp, descripcion: str) -> Plan:
    plan = Plan(tipo, lp.directory, descripcion, interno=lp)
    for g in lp.groups:
        for c in g.candidates:
            if c.valid:
                plan.afectados.append({"ruta": c.path, "accion": "enlazar",
                                       "detalle": f"pasa a ser un hardlink de {os.path.relpath(g.source, lp.directory)} ({format_size(g.size)})"})
            else:
                plan.conflictos.append({"ruta": c.path, "motivo": c.reason})
        for r in g.already_linked:
            plan.conflictos.append({"ruta": r, "motivo": "ya es un hardlink de la fuente: se omite"})
    return plan


def planificar_hardlinks(carpeta: str, nombre: str, exclusiones: list[str], **kw) -> Plan:
    lp = hardlink_service.plan_links(carpeta, nombre, exclusions=exclusiones, **kw)
    return _desde_link_plan("hardlinks", lp, f"Buscar las copias de «{nombre}» en {carpeta} con el mismo contenido "
                                             "(SHA-256) y convertirlas en hardlinks de la primera: ocupan una vez y, si se edita "
                                             "una, cambian todas.")


def planificar_union(carpeta: str, grupos: list[tuple[str, list[str]]]) -> Plan:
    lp = hardlink_service.plan_from_groups(carpeta, grupos)
    return _desde_link_plan("unir", lp, f"Unir {len(grupos)} grupo(s) de duplicados por contenido: cada copia pasa a ser un "
                                        "hardlink de la primera. El contenido no cambia; desde entonces, editar una edita todas.")


# ------------------------------------------------------------------------------------------------- ejecución
def ejecutar(plan: Plan, progress_cb=None, cancel_cb=None, message_cb=None) -> dict:
    """La escritura. Devuelve {hechos, errores, creadas (las rutas para deshacer), detalle}."""
    if plan.tipo == "carpetas":
        r = folder_service.create_folders(plan.carpeta, plan.interno, progress_cb=progress_cb, cancel_cb=cancel_cb,
                                          message_cb=message_cb)
        return {"hechos": r.count(folder_service.ST_OK), "errores": r.count(folder_service.ST_FAILED),
                "creadas": list(r.created_paths), "detalle": f"{r.count(folder_service.ST_OK)} creadas"}
    s = hardlink_service.apply_link_plan(plan.interno, progress_cb=progress_cb, cancel_cb=cancel_cb, message_cb=message_cb)
    invalidos = sum(1 for g in plan.interno.groups for c in g.candidates if not c.valid)
    return {"hechos": s["links_created"], "errores": s["errors"] - invalidos, "creadas": [],
            "detalle": f"{s['links_created']} enlaces en {s['groups_created']} grupo(s)"}


def verificar(plan: Plan) -> tuple[bool, str, list[dict]]:
    """La comprobación posterior, independiente de lo que dijo la ejecución: lo esperado está en el disco."""
    filas = []
    if plan.tipo == "carpetas":
        for a in plan.afectados:
            ok = os.path.isdir(a["ruta"])
            filas.append({"ruta": a["ruta"], "ok": ok, "detalle": "existe" if ok else "no existe"})
    else:
        for g in plan.interno.groups:
            for c in g.candidates:
                if not c.valid:
                    continue
                try:
                    ok = os.path.samefile(g.source, c.path)
                except OSError:
                    ok = False
                filas.append({"ruta": c.path, "ok": ok, "detalle": "mismo inodo que la fuente" if ok else "no comparte inodo"})
    malos = [f for f in filas if not f["ok"]]
    texto = (f"{len(filas)} de {len(filas)} comprobados" if not malos else f"{len(malos)} de {len(filas)} no quedaron como se esperaba")
    return not malos, texto, filas


def informe(plan: Plan, resultado: dict, verificacion: tuple[bool, str, list[dict]]) -> str:
    ok, texto, filas = verificacion
    lineas = [f"# {plan.titulo}", "", f"- **Fecha:** {time.strftime('%Y-%m-%d %H:%M:%S')}", f"- **Carpeta:** `{plan.carpeta}`",
              "- **Herramienta:** Filesystem Studio — operaciones en seis pasos", "", "## 1. Plan", "", plan.descripcion, "",
              "## 2. Afectados", ""]
    lineas += [f"- {a['accion']}: `{a['ruta']}`" + (f" — {a['detalle']}" if a["detalle"] else "") for a in plan.afectados] or ["(ninguno)"]
    lineas += ["", "## 3. Conflictos (no se ejecutaron)", ""]
    lineas += [f"- `{c['ruta']}` — {c['motivo']}" for c in plan.conflictos] or ["(ninguno)"]
    lineas += ["", "## 4. Ejecución", "", f"- Hechos: {resultado.get('hechos', 0)}", f"- Errores: {resultado.get('errores', 0)}",
               f"- {resultado.get('detalle', '')}", "", "## 5. Verificación", "", f"**{'Superada' if ok else 'NO superada'}**: {texto}.", ""]
    lineas += [f"- {'✓' if f['ok'] else '✗'} `{f['ruta']}` — {f['detalle']}" for f in filas if not f["ok"]][:200]
    return "\n".join(lineas) + "\n"


def nombre_informe(plan: Plan) -> str:
    return f"operacion-{plan.tipo}-{time.strftime('%Y%m%d-%H%M%S')}.md"
