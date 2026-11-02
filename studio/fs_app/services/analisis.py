"""services/analisis.py — el análisis del espacio de una carpeta (reingeniería 2026-11-02; sin Qt).

`escanear(raiz)` recorre la carpeta una vez (sin seguir enlaces simbólicos) y devuelve un `Analisis`: el árbol de
carpetas con su tamaño acumulado, sus archivos y carpetas; los bytes y archivos por extensión y por categoría; los
mayores archivos; los enlaces simbólicos. Cada inodo se cuenta **una sola vez** (como `du`): los hardlinks no inflan
el tamaño, y lo que ahorran se suma aparte.

`mapa(nodo, ancho, alto)` coloca el *treemap* cuadrado (*squarified*, Bruls, Huizing y van Wijk, 2000) de una carpeta
en dos niveles: sus hijos y, dentro de cada carpeta hija, los suyos. Coordenadas en píxeles de un lienzo de ese tamaño.
"""

from __future__ import annotations

import os
import stat
from dataclasses import dataclass, field

from gui_comun.workers.function_worker import OperationCancelled

CATEGORIAS = {
    "documentos": ("pdf", "doc", "docx", "odt", "rtf", "txt", "md", "qmd", "tex", "bib", "epub", "djvu", "xlsx", "xls",
                   "ods", "pptx", "ppt", "odp", "html", "htm"),
    "imagenes": ("png", "jpg", "jpeg", "gif", "svg", "webp", "tif", "tiff", "bmp", "heic", "ico", "raw", "cr2", "xcf", "kra"),
    "codigo": ("py", "sh", "js", "ts", "qml", "c", "h", "cpp", "rs", "go", "java", "r", "lua", "css", "scss", "sty", "cls",
               "yml", "yaml", "toml", "ini", "json", "xml", "sql"),
    "datos": ("csv", "tsv", "dta", "sav", "parquet", "feather", "rds", "rdata", "db", "sqlite", "h5", "nc", "dbf", "shp"),
    "multimedia": ("mp3", "wav", "flac", "ogg", "m4a", "opus", "mp4", "mkv", "avi", "mov", "webm", "m4v"),
    "comprimidos": ("zip", "tar", "gz", "bz2", "xz", "7z", "rar", "zst", "deb", "iso", "img"),
}
NOMBRE_CATEGORIA = {"documentos": "Documentos", "imagenes": "Imágenes", "codigo": "Código", "datos": "Datos",
                    "multimedia": "Audio y vídeo", "comprimidos": "Comprimidos", "otros": "Otros", "carpeta": "Carpetas"}
_POR_EXTENSION = {ext: cat for cat, exts in CATEGORIAS.items() for ext in exts}
_PROGRESO_CADA = 500


def extension(nombre: str) -> str:
    base = nombre.lower()
    if base.startswith(".") and base.count(".") == 1:
        return "(oculto)"
    if base.endswith(".tar.gz"):
        return "tar.gz"
    return base.rsplit(".", 1)[1] if "." in base else "(sin extensión)"


def categoria(ext: str) -> str:
    return _POR_EXTENSION.get(ext.split(".")[-1], "otros")


@dataclass
class Nodo:
    nombre: str
    ruta: str
    tamano: int = 0                     # bytes acumulados (cada inodo una vez)
    archivos: int = 0                   # acumulados
    carpetas: int = 0                   # acumuladas
    hijos: list["Nodo"] = field(default_factory=list)
    sueltos: list[tuple[str, int, str]] = field(default_factory=list)   # archivos propios: (nombre, bytes, ext)
    error: str = ""


@dataclass
class Analisis:
    raiz: Nodo
    extensiones: dict[str, list[int]] = field(default_factory=dict)      # ext → [archivos, bytes]
    categorias: dict[str, list[int]] = field(default_factory=dict)       # categoría → [archivos, bytes]
    mayores: list[tuple[int, str]] = field(default_factory=list)          # (bytes, ruta)
    simbolicos: list[str] = field(default_factory=list)
    ahorro_hardlinks: int = 0                                             # bytes que no se cuentan dos veces
    ilegibles: list[str] = field(default_factory=list)

    def buscar(self, ruta: str) -> Nodo | None:
        ruta = os.path.normpath(ruta)
        if ruta == self.raiz.ruta:
            return self.raiz
        if not ruta.startswith(self.raiz.ruta.rstrip("/") + "/"):
            return None
        nodo = self.raiz
        for parte in os.path.relpath(ruta, self.raiz.ruta).split(os.sep):
            nodo = next((h for h in nodo.hijos if h.nombre == parte), None)
            if nodo is None:
                return None
        return nodo


def escanear(raiz: str, ocultos: bool = True, excluir: list[str] | None = None, max_mayores: int = 40,
             progress_cb=None, cancel_cb=None, message_cb=None) -> Analisis:
    raiz = os.path.normpath(os.path.abspath(raiz))
    excluir = set(excluir or [])
    vistos: set[tuple[int, int]] = set()
    contador = [0]
    resultado = Analisis(raiz=Nodo(os.path.basename(raiz) or raiz, raiz))
    mayores: list[tuple[int, str]] = []

    def recorrer(nodo: Nodo) -> None:
        if cancel_cb and cancel_cb():
            raise OperationCancelled()
        try:
            entradas = list(os.scandir(nodo.ruta))
        except OSError as exc:
            nodo.error = exc.strerror or str(exc)
            resultado.ilegibles.append(nodo.ruta)
            return
        for e in entradas:
            if not ocultos and e.name.startswith("."):
                continue
            try:
                st = e.stat(follow_symlinks=False)
            except OSError:
                resultado.ilegibles.append(e.path)
                continue
            if stat.S_ISLNK(st.st_mode):
                resultado.simbolicos.append(e.path)
                continue
            if stat.S_ISDIR(st.st_mode):
                if e.name in excluir:
                    continue
                hijo = Nodo(e.name, e.path)
                recorrer(hijo)
                nodo.hijos.append(hijo)
                nodo.tamano += hijo.tamano
                nodo.archivos += hijo.archivos
                nodo.carpetas += hijo.carpetas + 1
                continue
            if not stat.S_ISREG(st.st_mode):
                continue
            contador[0] += 1
            if progress_cb and contador[0] % _PROGRESO_CADA == 0:
                progress_cb(-1, f"{contador[0]:,} archivos · {nodo.ruta}".replace(",", " "))
            clave = (st.st_dev, st.st_ino)
            if st.st_nlink > 1 and clave in vistos:
                resultado.ahorro_hardlinks += st.st_size
                tamano = 0                                   # otro nombre del mismo inodo: no ocupa de nuevo
            else:
                if st.st_nlink > 1:
                    vistos.add(clave)
                tamano = st.st_size
            ext = extension(e.name)
            nodo.sueltos.append((e.name, tamano, ext))
            nodo.tamano += tamano
            nodo.archivos += 1
            fila = resultado.extensiones.setdefault(ext, [0, 0])
            fila[0] += 1
            fila[1] += tamano
            cat = resultado.categorias.setdefault(categoria(ext), [0, 0])
            cat[0] += 1
            cat[1] += tamano
            if tamano:
                mayores.append((tamano, e.path))
                if len(mayores) > max_mayores * 4:
                    mayores.sort(reverse=True)
                    del mayores[max_mayores:]
        nodo.hijos.sort(key=lambda h: -h.tamano)
        nodo.sueltos.sort(key=lambda s: -s[1])

    recorrer(resultado.raiz)
    mayores.sort(reverse=True)
    resultado.mayores = mayores[:max_mayores]
    if progress_cb:
        progress_cb(100, f"{resultado.raiz.archivos} archivos analizados")
    return resultado


# ------------------------------------------------------------------------------------------------ treemap
def _peor(fila: list[float], lado: float) -> float:
    s = sum(fila)
    if s <= 0 or lado <= 0:
        return float("inf")
    return max(max(lado * lado * r / (s * s), (s * s) / (lado * lado * r)) for r in fila if r > 0)


def squarify(valores: list[float], x: float, y: float, w: float, h: float) -> list[tuple[float, float, float, float]]:
    """Rectángulos de áreas proporcionales a `valores` (ordenados de mayor a menor) dentro de x, y, w, h."""
    total = sum(valores)
    if total <= 0 or w <= 0 or h <= 0:
        return [(x, y, 0.0, 0.0) for _ in valores]
    areas = [v * w * h / total for v in valores]
    rects: list[tuple[float, float, float, float]] = []
    i = 0
    while i < len(areas):
        lado = min(w, h)
        fila = [areas[i]]
        j = i + 1
        while j < len(areas) and _peor(fila + [areas[j]], lado) <= _peor(fila, lado):
            fila.append(areas[j])
            j += 1
        s = sum(fila)
        if w >= h:                                   # la fila va en una columna a la izquierda
            ancho = s / h if h else 0
            yy = y
            for a in fila:
                alto = a / ancho if ancho else 0
                rects.append((x, yy, ancho, alto))
                yy += alto
            x, w = x + ancho, w - ancho
        else:                                        # en una fila arriba
            alto = s / w if w else 0
            xx = x
            for a in fila:
                ancho = a / alto if alto else 0
                rects.append((xx, y, ancho, alto))
                xx += ancho
            y, h = y + alto, h - alto
        i = j
    return rects


def dominante(nodo: Nodo, _memo: dict[int, str] = {}) -> str:
    """La categoría que más bytes ocupa dentro de una carpeta (para colorear las subcarpetas del mapa)."""
    clave = id(nodo)
    if clave in _memo:
        return _memo[clave]
    pesos: dict[str, int] = {}

    def sumar(n: Nodo) -> None:
        for _nom, tam, ext in n.sueltos:
            c = categoria(ext)
            pesos[c] = pesos.get(c, 0) + tam
        for h in n.hijos:
            sumar(h)
    sumar(nodo)
    _memo[clave] = max(pesos, key=pesos.get) if pesos else "otros"
    return _memo[clave]


def _elementos(nodo: Nodo, max_elementos: int) -> list[dict]:
    """Los hijos de un nodo como elementos del mapa: carpetas y archivos, los menores juntos en «otros»."""
    elementos = [{"nombre": h.nombre, "ruta": h.ruta, "tamano": h.tamano, "carpeta": True, "categoria": "carpeta",
                  "nodo": h} for h in nodo.hijos if h.tamano > 0]
    elementos += [{"nombre": n, "ruta": os.path.join(nodo.ruta, n), "tamano": t, "carpeta": False,
                   "categoria": categoria(ext), "ext": ext} for n, t, ext in nodo.sueltos if t > 0]
    elementos.sort(key=lambda e: -e["tamano"])
    if len(elementos) > max_elementos:
        resto = elementos[max_elementos - 1:]
        elementos = elementos[:max_elementos - 1] + [{"nombre": f"{len(resto)} elementos más", "ruta": nodo.ruta,
                                                       "tamano": sum(e["tamano"] for e in resto), "carpeta": False,
                                                       "categoria": "otros", "resto": True}]
    return elementos


def mapa(nodo: Nodo, ancho: float, alto: float, max_elementos: int = 60, max_hijos: int = 24,
         margen: float = 2.0, cabecera: float = 16.0) -> list[dict]:
    """El treemap de dos niveles de `nodo` en un lienzo de `ancho` × `alto`: cada elemento con x, y, w, h, nivel (1 o 2),
    nombre, ruta, tamano, carpeta y categoría (la de un archivo, por su extensión; la de una carpeta, «carpeta»)."""
    salida: list[dict] = []
    elementos = _elementos(nodo, max_elementos)
    for e, (x, y, w, h) in zip(elementos, squarify([e["tamano"] for e in elementos], 0, 0, ancho, alto)):
        hijo = e.pop("nodo", None)
        salida.append(dict(e, x=x, y=y, w=w, h=h, nivel=1, fraccion=e["tamano"] / nodo.tamano if nodo.tamano else 0))
        # segundo nivel: dentro de una carpeta con sitio, sus propios elementos bajo una franja para el nombre
        if hijo is not None and w > 40 and h > cabecera + 24:
            dentro = _elementos(hijo, max_hijos)
            for d, (dx, dy, dw, dh) in zip(dentro, squarify([d["tamano"] for d in dentro], x + margen, y + cabecera,
                                                            w - 2 * margen, h - cabecera - margen)):
                sub = d.pop("nodo", None)
                if sub is not None:
                    d["dominante"] = dominante(sub)
                salida.append(dict(d, x=dx, y=dy, w=dw, h=dh, nivel=2, fraccion=d["tamano"] / nodo.tamano if nodo.tamano else 0))
    return salida
