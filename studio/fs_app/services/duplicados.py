"""services/duplicados.py — archivos duplicados por contenido, en tres fases (como Czkawka o dupeGuru; sin Qt):

1. se agrupan por tamaño (un archivo de tamaño único no puede tener copia);
2. dentro de cada tamaño, por el SHA-256 de los primeros 64 KiB;
3. dentro de cada grupo parcial, por el SHA-256 completo.

Los nombres de un mismo inodo (hardlinks) cuentan como **una sola copia**: no son duplicados, ya comparten los datos.
Cada grupo: hash, tamaño, las copias (una ruta por inodo, con sus otros nombres) y el espacio desperdiciado
(tamaño × (copias − 1)). No sigue enlaces simbólicos; los archivos vacíos no cuentan.
"""

from __future__ import annotations

import hashlib
import os
import stat
from dataclasses import dataclass, field

from gui_comun.workers.function_worker import OperationCancelled

PARCIAL = 64 * 1024
BLOQUE = 1024 * 1024


@dataclass
class Copia:
    ruta: str                      # el primer nombre del inodo
    inodo: int
    dispositivo: int
    otros_nombres: list[str] = field(default_factory=list)


@dataclass
class GrupoDuplicado:
    hash: str
    tamano: int
    copias: list[Copia] = field(default_factory=list)

    @property
    def desperdicio(self) -> int:
        return self.tamano * (len(self.copias) - 1)


def _hash(ruta: str, limite: int | None = None) -> str:
    h = hashlib.sha256()
    leido = 0
    with open(ruta, "rb") as f:
        while True:
            trozo = f.read(BLOQUE if limite is None else min(BLOQUE, limite - leido))
            if not trozo:
                break
            h.update(trozo)
            leido += len(trozo)
            if limite is not None and leido >= limite:
                break
    return h.hexdigest()


def buscar(raiz: str, minimo: int = 1, ocultos: bool = True, excluir: list[str] | None = None,
           progress_cb=None, cancel_cb=None, message_cb=None) -> list[GrupoDuplicado]:
    excluir = set(excluir or [])
    por_tamano: dict[int, dict[tuple[int, int], Copia]] = {}
    n = 0
    for base, dirs, archivos in os.walk(raiz):
        if cancel_cb and cancel_cb():
            raise OperationCancelled()
        dirs[:] = sorted(d for d in dirs if d not in excluir and (ocultos or not d.startswith(".")))
        for nombre in sorted(archivos):
            if not ocultos and nombre.startswith("."):
                continue
            ruta = os.path.join(base, nombre)
            try:
                st = os.lstat(ruta)
            except OSError:
                continue
            if not stat.S_ISREG(st.st_mode) or st.st_size < max(1, minimo):
                continue
            n += 1
            if progress_cb and n % 1000 == 0:
                progress_cb(-1, f"{n} archivos leídos")
            inodos = por_tamano.setdefault(st.st_size, {})
            clave = (st.st_dev, st.st_ino)
            if clave in inodos:
                inodos[clave].otros_nombres.append(ruta)
            else:
                inodos[clave] = Copia(ruta, st.st_ino, st.st_dev)

    candidatos = [(t, list(c.values())) for t, c in por_tamano.items() if len(c) > 1]
    total = len(candidatos) or 1
    grupos: list[GrupoDuplicado] = []
    for i, (tamano, copias) in enumerate(candidatos, 1):
        if cancel_cb and cancel_cb():
            raise OperationCancelled()
        if progress_cb:
            progress_cb(int(i * 100 / total), copias[0].ruta)
        parciales: dict[str, list[Copia]] = {}
        for c in copias:
            try:
                parciales.setdefault(_hash(c.ruta, PARCIAL), []).append(c)
            except OSError:
                continue
        for parcial, grupo in parciales.items():
            if len(grupo) < 2:
                continue
            if tamano <= PARCIAL:                     # los primeros 64 KiB son el archivo entero: ya es el hash completo
                completos = {parcial: grupo}
            else:
                completos: dict[str, list[Copia]] = {}
                for c in grupo:
                    try:
                        completos.setdefault(_hash(c.ruta), []).append(c)
                    except OSError:
                        continue
            for h, iguales in completos.items():
                if len(iguales) > 1:
                    grupos.append(GrupoDuplicado(h, tamano, sorted(iguales, key=lambda c: c.ruta)))
    grupos.sort(key=lambda g: (-g.desperdicio, g.copias[0].ruta))
    return grupos


# ------------------------------------------------------------------------------------------- enlaces simbólicos
def simbolicos(rutas: list[str], raiz: str) -> list[dict]:
    """Cada enlace simbólico con su destino, si está roto (el destino no existe) y si sale de la carpeta analizada."""
    raiz = os.path.realpath(raiz)
    salida = []
    for ruta in sorted(rutas):
        try:
            destino = os.readlink(ruta)
        except OSError:
            continue
        real = os.path.realpath(ruta)
        salida.append({"ruta": ruta, "destino": destino, "roto": not os.path.exists(ruta),
                       "absoluto": os.path.isabs(destino),
                       "fuera": not (real == raiz or real.startswith(raiz + os.sep))})
    return salida
