"""services/pasos.py — las escrituras de Filesystem Studio en seis pasos visibles (reingeniería 2026-11-02; sin Qt):

    1 Plan          qué se va a hacer y con qué opciones
    2 Afectados     cada archivo o carpeta que se escribirá, con la acción
    3 Conflictos    lo que no se puede hacer o se omitirá, y por qué (no se ejecuta)
    4 Ejecutar      la escritura (la ventana confirma antes; `operacion="escritura"`)
    5 Verificar     una comprobación aparte del éxito: cada carpeta existe; cada par comparte inodo
    6 Informe       el resultado en Markdown, guardado en la carpeta de reportes

Seis operaciones: `carpetas` (crear carpetas en lote, `folder_service`), `hardlinks` (enlazar las copias idénticas de
un nombre: la herramienta del tema de los sitios, `plan_links` del creador), `unir` (unir con hardlinks los grupos de
duplicados por contenido elegidos), y desde el 2026-11-03 `papelera` (quitar duplicados mandando las copias sobrantes a
la papelera con `gio trash`, se recuperan desde ella), `renombrar` (renombrar en lote con una expresión regular y una
numeración) y `mover` (mover en lote a otra carpeta del mismo disco). `hardlinks` y `unir` enlazan con el
`_atomic_link` de `script_hardlinks-creator`; `renombrar` y `mover` se deshacen (cada archivo vuelve a su nombre si su
nombre de antes sigue libre). La forma del plan, la verificación y el informe son las comunes de `gui_comun.pasos`.
"""

from __future__ import annotations

import fnmatch
import os
import re
import shutil
import subprocess
import time

from gui_comun import pasos as _pasos
from gui_comun.format import format_size
from fs_app.services import folder_service, hardlink_service

NOMBRES = {"carpetas": "Crear carpetas en lote", "hardlinks": "Enlazar copias de un nombre con hardlinks",
           "unir": "Unir duplicados con hardlinks", "papelera": "Quitar duplicados (a la papelera)",
           "renombrar": "Renombrar en lote", "mover": "Mover en lote"}


def Plan(tipo: str, carpeta: str, descripcion: str, **kw) -> _pasos.Plan:
    """El plan común (`gui_comun.pasos.Plan`) con el título de la operación."""
    return _pasos.Plan(tipo, NOMBRES.get(tipo, tipo), carpeta, descripcion, **kw)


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
# --------------------------------------------------------- 2026-11-03: duplicados a la papelera, renombrar, mover
def planificar_papelera(carpeta: str, grupos: list[dict]) -> _pasos.Plan:
    """`grupos`: [{conservar, quitar: [[rutas de un inodo]…], tamano}] (del laboratorio). Cada copia sobrante va entera a
    la papelera (todos los nombres de su inodo: si quedara uno, el espacio no se liberaría); la que se conserva y sus
    hardlinks no se tocan. Sin `gio`, el plan queda bloqueado."""
    plan = Plan("papelera", carpeta, f"Mandar a la papelera las copias sobrantes de {len(grupos)} grupo(s) de duplicados: "
                                     "en cada grupo se conserva la de ruta más corta; el contenido sigue en ella. Se recuperan desde la "
                                     "papelera (Dolphin › Papelera).", interno=[])
    if not shutil.which("gio"):
        plan.conflictos.append({"ruta": carpeta, "motivo": "falta `gio` (paquete libglib2.0-bin): sin él no hay papelera", "bloquea": True})
    for g in grupos:
        conservar = g["conservar"]
        if not os.path.isfile(conservar):
            plan.conflictos.append({"ruta": conservar, "motivo": "la copia que se conserva ya no está: el grupo se omite"})
            continue
        for nombres in g["quitar"]:
            for ruta in nombres:
                if not os.path.lexists(ruta):
                    plan.conflictos.append({"ruta": ruta, "motivo": "ya no existe: se omite"})
                elif os.path.samefile(ruta, conservar):
                    plan.conflictos.append({"ruta": ruta, "motivo": "es un hardlink de la que se conserva: no libera espacio, se omite"})
                else:
                    plan.afectados.append({"ruta": ruta, "accion": "a la papelera",
                                           "detalle": f"se conserva {os.path.relpath(conservar, carpeta)} ({format_size(g['tamano'])})"})
                    plan.interno.append((ruta, conservar))
    return plan


def planificar_renombrar(carpeta: str, buscar: str, reemplazo: str, filtro: str = "*", recursivo: bool = False) -> _pasos.Plan:
    """Renombrar en lote los archivos de `carpeta` que casan con `filtro` (glob): el nombre nuevo es `re.sub(buscar,
    reemplazo, nombre)`, con `\\1` para los grupos y `{n}` para la numeración (1, 2, 3… con ceros a la izquierda según
    cuántos sean, en el orden alfabético de las rutas). Lo que no cambia no se toca. Un nombre con `/`, vacío, un destino
    que ya existe o dos archivos que irían al mismo nombre son conflictos (se omiten)."""
    patron = re.compile(buscar)
    candidatos = _archivos(carpeta, filtro, recursivo)
    plan = Plan("renombrar", carpeta, f"Renombrar en {carpeta} los archivos «{filtro}»{' (también en subcarpetas)' if recursivo else ''}: "
                                      f"«{buscar}» → «{reemplazo}». Se deshace mientras los nombres de antes sigan libres.", interno=[])
    ancho = len(str(len(candidatos)))
    pares = []
    for n, ruta in enumerate(candidatos, 1):
        viejo = os.path.basename(ruta)
        nuevo = patron.sub(reemplazo.replace("{n}", str(n).zfill(ancho)), viejo)
        if nuevo != viejo:
            pares.append((ruta, nuevo))
    _planificar_pares(plan, [(r, os.path.join(os.path.dirname(r), nuevo), nuevo) for r, nuevo in pares], "renombrar")
    return plan


def planificar_mover(carpeta: str, filtro: str, destino: str, recursivo: bool = False) -> _pasos.Plan:
    """Mover en lote a `destino` los archivos de `carpeta` que casan con `filtro`, conservando su nombre. Solo dentro del
    mismo disco (un `rename`): lo que está en otro se omite (moverlo sería copiarlo y borrarlo; para eso, Dolphin). Sin
    destino que exista, el plan queda bloqueado."""
    plan = Plan("mover", carpeta, f"Mover a {destino} los archivos «{filtro}» de {carpeta}{' (también de las subcarpetas)' if recursivo else ''}. "
                                  "Se deshace mientras los nombres de antes sigan libres.", interno=[])
    if not os.path.isdir(destino):
        plan.conflictos.append({"ruta": destino, "motivo": "la carpeta de destino no existe (créela antes)", "bloquea": True})
        return plan
    dispositivo = os.stat(destino).st_dev
    pares = []
    for ruta in _archivos(carpeta, filtro, recursivo):
        if os.path.normpath(os.path.dirname(ruta)) == os.path.normpath(destino):
            continue
        if os.stat(ruta, follow_symlinks=False).st_dev != dispositivo:
            plan.conflictos.append({"ruta": ruta, "motivo": "está en otro disco: moverlo sería copiarlo y borrarlo; se omite"})
            continue
        pares.append((ruta, os.path.join(destino, os.path.basename(ruta)), os.path.basename(ruta)))
    _planificar_pares(plan, pares, "mover")
    return plan


def _archivos(carpeta: str, filtro: str, recursivo: bool) -> list[str]:
    filtro = filtro.strip() or "*"
    salida = []
    for raiz, dirs, archivos in os.walk(carpeta):
        dirs[:] = sorted(d for d in dirs if not d.startswith(".")) if recursivo else []
        salida += [os.path.join(raiz, a) for a in archivos if fnmatch.fnmatch(a, filtro)
                   and os.path.isfile(os.path.join(raiz, a)) and not os.path.islink(os.path.join(raiz, a))]
    return sorted(salida)


def _planificar_pares(plan: _pasos.Plan, pares: list[tuple[str, str, str]], verbo: str) -> None:
    destinos: dict[str, int] = {}
    for _o, d, _n in pares:
        destinos[d] = destinos.get(d, 0) + 1
    origenes = {o for o, _d, _n in pares}
    for origen, destino, nuevo in pares:
        if not nuevo or "/" in nuevo or nuevo in (".", ".."):
            plan.conflictos.append({"ruta": origen, "motivo": f"el nombre nuevo «{nuevo}» no es válido: se omite"})
        elif destinos[destino] > 1:
            plan.conflictos.append({"ruta": origen, "motivo": f"otro archivo del lote iría también a «{nuevo}»: se omite"})
        elif os.path.lexists(destino):
            plan.conflictos.append({"ruta": origen, "motivo": f"«{os.path.relpath(destino, plan.carpeta)}» ya existe: se omite"
                                    + (" (es otro archivo del lote: renombre en dos pasos)" if destino in origenes else "")})
        else:
            plan.afectados.append({"ruta": origen, "accion": verbo, "detalle": f"→ {os.path.relpath(destino, plan.carpeta)}"})
            plan.interno.append((origen, destino))


def deshacer_pares(pares: list[tuple[str, str]], progress_cb=None, cancel_cb=None, message_cb=None) -> tuple[int, list]:
    """Vuelve cada (origen, destino) de un renombrado o un movimiento: el destino a su origen, solo si el destino sigue y
    el origen está libre. Devuelve (vueltos, los que no se pudieron)."""
    vueltos, quedan = 0, []
    for origen, destino in reversed(pares):
        if os.path.lexists(destino) and not os.path.lexists(origen):
            try:
                os.rename(destino, origen)
                vueltos += 1
                continue
            except OSError:
                pass
        quedan.append((origen, destino))
    return vueltos, quedan


def ejecutar(plan: _pasos.Plan, progress_cb=None, cancel_cb=None, message_cb=None) -> dict:
    """La escritura. Devuelve {hechos, errores, creadas (las rutas para deshacer), pares (renombrados o movidos, para
    deshacer), detalle}."""
    if plan.tipo == "papelera":
        hechos, errores = 0, 0
        for i, (ruta, _conservar) in enumerate(plan.interno, 1):
            if cancel_cb and cancel_cb():
                break
            r = subprocess.run(["gio", "trash", "--", ruta], capture_output=True, text=True, timeout=60)
            if r.returncode == 0:
                hechos += 1
            else:
                errores += 1
                if message_cb:
                    message_cb("err", f"{ruta}: {r.stderr.strip()}")
            if progress_cb:
                progress_cb(int(i * 100 / len(plan.interno)), ruta)
        return {"hechos": hechos, "errores": errores, "creadas": [], "pares": [],
                "detalle": f"{hechos} copia(s) a la papelera"}
    if plan.tipo in ("renombrar", "mover"):
        hechos, errores, pares = 0, 0, []
        for i, (origen, destino) in enumerate(plan.interno, 1):
            if cancel_cb and cancel_cb():
                break
            if os.path.lexists(destino):            # apareció después de planificar: no se pisa
                errores += 1
                if message_cb:
                    message_cb("err", f"{destino} ya existe: no se pisa")
                continue
            try:
                os.rename(origen, destino)
                hechos += 1
                pares.append((origen, destino))
            except OSError as exc:
                errores += 1
                if message_cb:
                    message_cb("err", f"{origen}: {exc.strerror}")
            if progress_cb:
                progress_cb(int(i * 100 / len(plan.interno)), origen)
        return {"hechos": hechos, "errores": errores, "creadas": [], "pares": pares,
                "detalle": f"{hechos} archivo(s) {'renombrados' if plan.tipo == 'renombrar' else 'movidos'}"}
    if plan.tipo == "carpetas":
        r = folder_service.create_folders(plan.carpeta, plan.interno, progress_cb=progress_cb, cancel_cb=cancel_cb,
                                          message_cb=message_cb)
        return {"hechos": r.count(folder_service.ST_OK), "errores": r.count(folder_service.ST_FAILED),
                "creadas": list(r.created_paths), "detalle": f"{r.count(folder_service.ST_OK)} creadas"}
    s = hardlink_service.apply_link_plan(plan.interno, progress_cb=progress_cb, cancel_cb=cancel_cb, message_cb=message_cb)
    invalidos = sum(1 for g in plan.interno.groups for c in g.candidates if not c.valid)
    return {"hechos": s["links_created"], "errores": s["errors"] - invalidos, "creadas": [],
            "detalle": f"{s['links_created']} enlaces en {s['groups_created']} grupo(s)"}


def verificar(plan: _pasos.Plan) -> tuple[bool, str, list[dict]]:
    """La comprobación posterior, independiente de lo que dijo la ejecución: lo esperado está en el disco."""
    filas = []
    if plan.tipo == "papelera":
        for ruta, conservar in plan.interno:
            ok = not os.path.lexists(ruta) and os.path.isfile(conservar)
            filas.append({"ruta": ruta, "ok": ok, "detalle": "en la papelera; la copia que se conserva sigue" if ok
                          else ("sigue en su sitio" if os.path.lexists(ruta) else "¡la copia que se conserva ya no está!")})
        return _pasos.verificacion(filas)
    if plan.tipo in ("renombrar", "mover"):
        for origen, destino in plan.interno:
            ok = os.path.lexists(destino) and not os.path.lexists(origen)
            filas.append({"ruta": destino, "ok": ok, "detalle": f"antes {os.path.relpath(origen, plan.carpeta)}" if ok else "no quedó como se esperaba"})
        return _pasos.verificacion(filas)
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
    return _pasos.verificacion(filas)


def informe(plan: _pasos.Plan, resultado: dict, verificacion: tuple[bool, str, list[dict]]) -> str:
    """El informe común de los seis pasos (`gui_comun.pasos.informe`)."""
    return _pasos.informe(plan, resultado, verificacion, herramienta="Filesystem Studio")


nombre_informe = _pasos.nombre_informe
