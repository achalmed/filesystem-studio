"""services/comparar.py — dos carpetas lado a lado (como FreeFileSync o Meld; sin Qt): cada ruta relativa con su
estado: `solo_a`, `solo_b`, `distinto`, `igual` o `mismo` (el mismo inodo: un hardlink de una a otra), y el tipo
(archivo, carpeta, enlace). Por omisión, distinto = otro tamaño u otra fecha de modificación; con `por_contenido`, los de
igual tamaño se comparan por SHA-256."""

from __future__ import annotations

import hashlib
import os
import stat

from gui_comun.workers.function_worker import OperationCancelled

ESTADOS = ("solo_a", "solo_b", "distinto", "igual", "mismo")


def _inventario(raiz: str, ocultos: bool, cancel_cb) -> dict[str, os.stat_result]:
    salida = {}
    for base, dirs, archivos in os.walk(raiz):
        if cancel_cb and cancel_cb():
            raise OperationCancelled()
        if not ocultos:
            dirs[:] = [d for d in dirs if not d.startswith(".")]
        for nombre in dirs + archivos:
            if not ocultos and nombre.startswith("."):
                continue
            ruta = os.path.join(base, nombre)
            try:
                salida[os.path.relpath(ruta, raiz)] = os.lstat(ruta)
            except OSError:
                continue
    return salida


def _tipo(st) -> str:
    return "enlace" if stat.S_ISLNK(st.st_mode) else "carpeta" if stat.S_ISDIR(st.st_mode) else "archivo"


def _sha(ruta: str) -> str:
    h = hashlib.sha256()
    with open(ruta, "rb") as f:
        for trozo in iter(lambda: f.read(1024 * 1024), b""):
            h.update(trozo)
    return h.hexdigest()


def comparar(a: str, b: str, por_contenido: bool = False, ocultos: bool = True,
             progress_cb=None, cancel_cb=None, message_cb=None) -> dict:
    ia, ib = _inventario(a, ocultos, cancel_cb), _inventario(b, ocultos, cancel_cb)
    filas = []
    todas = sorted(set(ia) | set(ib))
    for i, rel in enumerate(todas, 1):
        if cancel_cb and cancel_cb():
            raise OperationCancelled()
        if progress_cb and i % 500 == 0:
            progress_cb(int(i * 100 / len(todas)), rel)
        sa, sb = ia.get(rel), ib.get(rel)
        tipo = _tipo(sa or sb)
        if sa is None or sb is None:
            estado = "solo_a" if sb is None else "solo_b"
        elif _tipo(sa) != _tipo(sb):
            estado = "distinto"
        elif tipo == "carpeta":
            estado = "igual"
        elif (sa.st_dev, sa.st_ino) == (sb.st_dev, sb.st_ino):
            estado = "mismo"
        elif sa.st_size != sb.st_size:
            estado = "distinto"
        elif por_contenido and tipo == "archivo":
            try:
                estado = "igual" if _sha(os.path.join(a, rel)) == _sha(os.path.join(b, rel)) else "distinto"
            except OSError:
                estado = "distinto"
        else:
            estado = "igual" if int(sa.st_mtime) == int(sb.st_mtime) else "distinto"
        filas.append({"rel": rel, "estado": estado, "tipo": tipo, "tamA": sa.st_size if sa else -1, "tamB": sb.st_size if sb else -1,
                      "profundidad": rel.count(os.sep)})
    cuenta = {e: sum(1 for f in filas if f["estado"] == e) for e in ESTADOS}
    return {"a": a, "b": b, "filas": filas, "cuenta": cuenta, "por_contenido": por_contenido}
