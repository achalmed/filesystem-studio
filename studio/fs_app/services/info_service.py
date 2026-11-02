"""
services/info_service.py — consultas de solo lectura sobre el sistema de archivos que la interfaz necesita (2026-11-02,
fase 5): el contenido de una carpeta para el explorador, las propiedades de un elemento (lo que era
`dialogs/properties_dialog.py`) y el espacio de la partición (lo que el tablero consultaba en la vista).
Nada escribe. Sin Qt salvo `QMimeDatabase` (QtCore) para el tipo y el icono.
"""

from __future__ import annotations

import os
import pwd
import shutil
import stat
from datetime import datetime

from gui_comun.format import format_size
from gui_comun.qt import QMimeDatabase

_MIME = QMimeDatabase()


def tipo_e_icono(ruta: str, es_carpeta: bool) -> tuple[str, str]:
    """(descripción legible, nombre de icono freedesktop) por extensión; sin leer el contenido."""
    if es_carpeta:
        return "Carpeta", "folder"
    mime = _MIME.mimeTypeForFile(ruta, QMimeDatabase.MatchMode.MatchExtension)
    return mime.comment() or mime.name(), mime.iconName() or "text-x-generic"


def listar(ruta: str, ocultos: bool = False) -> list[dict]:
    """Las entradas de primer nivel de `ruta`: carpetas primero, por nombre; cada una con lo que muestra el explorador."""
    entradas = []
    try:
        with os.scandir(ruta) as it:
            for e in it:
                if not ocultos and e.name.startswith("."):
                    continue
                try:
                    es_carpeta = e.is_dir()
                    st = e.stat(follow_symlinks=False)
                except OSError:
                    continue
                tipo, icono = tipo_e_icono(e.path, es_carpeta)
                if e.is_symlink():
                    tipo = f"Enlace simbólico · {tipo}"
                    icono = "emblem-symbolic-link"
                entradas.append({
                    "nombre": e.name, "ruta": e.path, "es_carpeta": es_carpeta,
                    "tamano": "—" if es_carpeta else format_size(st.st_size), "bytes": 0 if es_carpeta else st.st_size,
                    "tipo": tipo, "icono": icono,
                    "modificado": datetime.fromtimestamp(st.st_mtime).strftime("%Y-%m-%d %H:%M"),
                })
    except OSError:
        return []
    entradas.sort(key=lambda d: (not d["es_carpeta"], d["nombre"].lower()))
    return entradas


def contar(ruta: str, ocultos: bool = False) -> int:
    try:
        with os.scandir(ruta) as it:
            return sum(1 for e in it if ocultos or not e.name.startswith("."))
    except OSError:
        return 0


def propiedades(ruta: str) -> list[tuple[str, str]]:
    """Las propiedades de un archivo o carpeta, como pares (etiqueta, valor), en el orden que se muestran."""
    try:
        st = os.stat(ruta)
    except OSError as exc:
        return [("Error", str(exc))]
    es_carpeta = os.path.isdir(ruta)
    try:
        propietario = pwd.getpwuid(st.st_uid).pw_name
    except KeyError:
        propietario = str(st.st_uid)
    tipo, _icono = tipo_e_icono(ruta, es_carpeta)
    return [
        ("Nombre", os.path.basename(ruta) or ruta),
        ("Ruta", ruta),
        ("Tipo", tipo),
        ("Tamaño", "—" if es_carpeta else f"{format_size(st.st_size)} ({st.st_size:,} bytes)"),
        ("Inodo", str(st.st_ino)),
        ("Enlaces duros", str(st.st_nlink)),
        ("Permisos", stat.filemode(st.st_mode)),
        ("Propietario", propietario),
        ("Modificado", datetime.fromtimestamp(st.st_mtime).strftime("%Y-%m-%d %H:%M:%S")),
        ("Accedido", datetime.fromtimestamp(st.st_atime).strftime("%Y-%m-%d %H:%M:%S")),
    ]


def espacio(ruta: str) -> dict:
    """Usado, libre y total de la partición de `ruta` (bytes y texto); vacío si no se puede."""
    try:
        u = shutil.disk_usage(ruta)
    except OSError:
        return {}
    return {"usado": u.used, "libre": u.free, "total": u.total, "porcentaje": int(u.used * 100 / max(u.total, 1)),
            "texto": f"{format_size(u.free)} libres de {format_size(u.total)}"}
