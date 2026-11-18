"""services/analisis.py — el análisis del espacio de una carpeta (reingeniería 2026-11-02; sin Qt).

`escanear(raiz)` recorre la carpeta una vez (sin seguir enlaces simbólicos) y devuelve un `Analisis`: el árbol de
carpetas con su tamaño acumulado, sus archivos y carpetas; los bytes y archivos por extensión y por categoría; los
mayores archivos; los enlaces simbólicos. Cada inodo se cuenta **una sola vez** (como `du`): los hardlinks no inflan
el tamaño, y lo que ahorran se suma aparte.

`mapa(nodo, ancho, alto)` coloca el *treemap* cuadrado (*squarified*, Bruls, Huizing y van Wijk, 2000) de una carpeta
en dos niveles: sus hijos y, dentro de cada carpeta hija, los suyos. Coordenadas en píxeles de un lienzo de ese tamaño.
"""

from __future__ import annotations

import itertools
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
    # lo leído del disco (2026-11-03): lo que el análisis incremental reutiliza si la carpeta no cambió
    mtime: int = -1                                                      # st_mtime_ns de la carpeta al leerla
    crudos: list[tuple[str, int, str, tuple | None]] = field(default_factory=list)   # (nombre, bytes reales, ext, inodo si nlink > 1)
    enlaces: list[str] = field(default_factory=list)                     # los enlaces simbólicos de esta carpeta
    ilegibles: list[str] = field(default_factory=list)                   # entradas propias que no se pudieron leer


@dataclass
class Analisis:
    raiz: Nodo
    extensiones: dict[str, list[int]] = field(default_factory=dict)      # ext → [archivos, bytes]
    categorias: dict[str, list[int]] = field(default_factory=dict)       # categoría → [archivos, bytes]
    mayores: list[tuple[int, str]] = field(default_factory=list)          # (bytes, ruta)
    simbolicos: list[str] = field(default_factory=list)
    ahorro_hardlinks: int = 0                                             # bytes que no se cuentan dos veces
    ilegibles: list[str] = field(default_factory=list)
    ocultos: bool = True
    leidas: int = 0                                                       # carpetas leídas del disco en este análisis
    reutilizadas: int = 0                                                 # carpetas tomadas del análisis anterior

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
             progress_cb=None, cancel_cb=None, message_cb=None, previo: Analisis | None = None) -> Analisis:
    """Recorre `raiz` y devuelve su `Analisis`. Con `previo` (el análisis anterior de la misma carpeta, con las mismas
    opciones) es **incremental**: una carpeta cuya fecha de modificación no cambió conserva lo leído entonces (sus
    archivos con su tamaño) y solo se baja a sus subcarpetas; las demás se leen de nuevo. Una carpeta cambia de fecha
    cuando se crea, borra o renombra algo dentro; un archivo editado en su sitio no la cambia: para eso, el análisis
    completo (o «Reanalizar esta carpeta», que lee de nuevo esa rama entera)."""
    raiz = os.path.normpath(os.path.abspath(raiz))
    excluir = set(excluir or [])
    if previo is not None and (previo.raiz.ruta != raiz or previo.ocultos != ocultos):
        previo = None
    contador = [0]
    resultado = Analisis(raiz=Nodo(os.path.basename(raiz) or raiz, raiz), ocultos=ocultos)

    def leer(nodo: Nodo, antes: Nodo | None) -> None:
        if cancel_cb and cancel_cb():
            raise OperationCancelled()
        try:
            mtime = os.stat(nodo.ruta, follow_symlinks=False).st_mtime_ns
        except OSError as exc:
            nodo.error = exc.strerror or str(exc)
            nodo.ilegibles.append(nodo.ruta)
            return
        if antes is not None and antes.mtime == mtime and not antes.error:
            # sin cambios en sus entradas: se reutiliza lo leído y se baja a las subcarpetas (pudieron cambiar dentro)
            resultado.reutilizadas += 1
            nodo.mtime, nodo.crudos, nodo.enlaces, nodo.ilegibles = mtime, list(antes.crudos), list(antes.enlaces), list(antes.ilegibles)
            for h in antes.hijos:
                hijo = Nodo(h.nombre, h.ruta)
                leer(hijo, h)
                nodo.hijos.append(hijo)
            return
        resultado.leidas += 1
        nodo.mtime = mtime
        previos = {h.nombre: h for h in antes.hijos} if antes is not None else {}
        try:
            entradas = list(os.scandir(nodo.ruta))
        except OSError as exc:
            nodo.error = exc.strerror or str(exc)
            nodo.ilegibles.append(nodo.ruta)
            return
        for e in entradas:
            if not ocultos and e.name.startswith("."):
                continue
            try:
                st = e.stat(follow_symlinks=False)
            except OSError:
                nodo.ilegibles.append(e.path)
                continue
            if stat.S_ISLNK(st.st_mode):
                nodo.enlaces.append(e.path)
                continue
            if stat.S_ISDIR(st.st_mode):
                if e.name in excluir:
                    continue
                hijo = Nodo(e.name, e.path)
                leer(hijo, previos.get(e.name))
                nodo.hijos.append(hijo)
                continue
            if not stat.S_ISREG(st.st_mode):
                continue
            contador[0] += 1
            if progress_cb and contador[0] % _PROGRESO_CADA == 0:
                progress_cb(-1, f"{contador[0]:,} archivos · {nodo.ruta}".replace(",", " "))
            nodo.crudos.append((e.name, st.st_size, extension(e.name), (st.st_dev, st.st_ino) if st.st_nlink > 1 else None))

    leer(resultado.raiz, previo.raiz if previo is not None else None)
    totalizar(resultado, max_mayores)
    if progress_cb:
        progress_cb(100, f"{resultado.raiz.archivos} archivos analizados")
    return resultado


def totalizar(resultado: Analisis, max_mayores: int = 40) -> Analisis:
    """Las cuentas del análisis, en memoria (sin tocar el disco): el tamaño acumulado de cada carpeta con cada inodo una
    vez (como `du`: un hardlink no ocupa de nuevo y lo que ahorra se suma aparte), los bytes y archivos por extensión y
    por categoría, los mayores archivos, los enlaces simbólicos y lo ilegible."""
    vistos: set[tuple[int, int]] = set()
    resultado.extensiones, resultado.categorias = {}, {}
    resultado.simbolicos, resultado.ilegibles, resultado.ahorro_hardlinks = [], [], 0
    mayores: list[tuple[int, str]] = []

    def sumar(nodo: Nodo) -> None:
        nodo.tamano = nodo.archivos = nodo.carpetas = 0
        nodo.sueltos = []
        resultado.simbolicos.extend(nodo.enlaces)
        resultado.ilegibles.extend(nodo.ilegibles)
        # en orden de nombre: el nombre de un inodo que cuenta es siempre el mismo, se lea como se lea (incremental o no)
        nodo.crudos.sort(key=lambda c: c[0])
        nodo.hijos.sort(key=lambda h: h.nombre)
        for nombre, real, ext, clave in nodo.crudos:
            if clave is not None and clave in vistos:
                resultado.ahorro_hardlinks += real
                tamano = 0                                   # otro nombre del mismo inodo: no ocupa de nuevo
            else:
                if clave is not None:
                    vistos.add(clave)
                tamano = real
            nodo.sueltos.append((nombre, tamano, ext))
            nodo.tamano += tamano
            nodo.archivos += 1
            fila = resultado.extensiones.setdefault(ext, [0, 0])
            fila[0] += 1
            fila[1] += tamano
            cat = resultado.categorias.setdefault(categoria(ext), [0, 0])
            cat[0] += 1
            cat[1] += tamano
            if tamano:
                mayores.append((tamano, os.path.join(nodo.ruta, nombre)))
                if len(mayores) > max_mayores * 4:
                    mayores.sort(reverse=True)
                    del mayores[max_mayores:]
        for h in nodo.hijos:
            sumar(h)
            nodo.tamano += h.tamano
            nodo.archivos += h.archivos
            nodo.carpetas += h.carpetas + 1
        nodo.hijos.sort(key=lambda h: -h.tamano)
        nodo.sueltos.sort(key=lambda x: -x[1])

    sumar(resultado.raiz)
    mayores.sort(reverse=True)
    resultado.mayores = mayores[:max_mayores]
    _memo_dominante.clear()
    return resultado


def reescanear(resultado: Analisis, ruta: str, max_mayores: int = 40, progress_cb=None, cancel_cb=None,
               message_cb=None) -> Analisis:
    """Lee de nuevo del disco la rama `ruta` entera (un archivo editado en su sitio incluido) y rehace las cuentas del
    análisis en memoria. Devuelve el mismo `Analisis`, actualizado."""
    nodo = resultado.buscar(ruta)
    if nodo is None:
        raise ValueError(f"No está en el análisis: {ruta}")
    nuevo = escanear(nodo.ruta, ocultos=resultado.ocultos, max_mayores=max_mayores, progress_cb=progress_cb,
                     cancel_cb=cancel_cb, message_cb=message_cb)
    for campo in ("hijos", "crudos", "enlaces", "ilegibles", "mtime", "error"):
        setattr(nodo, campo, getattr(nuevo.raiz, campo))
    resultado.leidas, resultado.reutilizadas = nuevo.leidas, 0
    return totalizar(resultado, max_mayores)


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


_memo_dominante: dict[int, str] = {}


def dominante(nodo: Nodo, _memo: dict[int, str] = _memo_dominante) -> str:
    """La categoría que más bytes ocupa dentro de una carpeta (para colorear las subcarpetas del mapa). La memoria se
    vacía al totalizar (un nodo nuevo podría reutilizar el `id` de uno viejo)."""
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


# ------------------------------------------------------------------------------------------- anillos (sunburst)
# lo que ocupa menos de esta fracción de la vuelta se junta, por anillo, en «lo más pequeño» (también en la lista de
# lo más pesado, que da a cada elemento del primer anillo su rama: el mismo color en los dos sitios)
MINIMO_ANILLO = 0.004


def anillos(nodo: Nodo, niveles: int = 4, minimo: float = MINIMO_ANILLO) -> list[dict]:
    """La vista de anillos (*sunburst*, como Filelight o Baobab) de `nodo`: la carpeta en el centro y, en cada anillo
    hacia fuera, un nivel más; cada segmento ocupa del círculo la fracción de su tamaño. Cada elemento: nivel (1…
    `niveles`), inicio y fin (fracción de la vuelta, de 0 a 1), nombre, ruta, tamano, carpeta, categoría (la del archivo
    por su extensión; la de una carpeta, «carpeta», y su `dominante`) y fraccion (del total de `nodo`). Lo que ocupa
    menos de `minimo` de la vuelta se junta por anillo en «otros» (gris), para no dibujar hilos. Desde el 2026-11-18,
    `rama`: el número del elemento del primer anillo del que sale cada segmento (0, 1, 2… de mayor a menor; -1 en lo
    junto del primer anillo), para colorear por carpeta como Filelight."""
    salida: list[dict] = []
    total = nodo.tamano

    ramas = itertools.count()

    def bajar(n: Nodo, nivel: int, inicio: float, ancho: float, rama: int = -1) -> None:
        if nivel > niveles or n.tamano <= 0 or ancho <= 0:
            return
        elementos = [(h.tamano, h) for h in n.hijos if h.tamano > 0] + [(t, (nom, ext)) for nom, t, ext in n.sueltos if t > 0]
        elementos.sort(key=lambda e: -e[0])
        x = inicio
        resto = 0
        for tamano, cosa in elementos:
            fr = ancho * tamano / n.tamano
            if fr < minimo:
                resto += tamano
                continue
            r = next(ramas) if nivel == 1 else rama
            if isinstance(cosa, Nodo):
                salida.append({"nivel": nivel, "inicio": x, "fin": x + fr, "nombre": cosa.nombre, "ruta": cosa.ruta,
                               "tamano": tamano, "carpeta": True, "categoria": "carpeta", "dominante": dominante(cosa),
                               "fraccion": tamano / total if total else 0, "rama": r})
                bajar(cosa, nivel + 1, x, fr, r)
            else:
                nombre, ext = cosa
                salida.append({"nivel": nivel, "inicio": x, "fin": x + fr, "nombre": nombre, "ruta": os.path.join(n.ruta, nombre),
                               "tamano": tamano, "carpeta": False, "categoria": categoria(ext), "dominante": "",
                               "fraccion": tamano / total if total else 0, "rama": r})
            x += fr
        if resto:
            fr = ancho * resto / n.tamano
            salida.append({"nivel": nivel, "inicio": x, "fin": x + fr, "nombre": "lo más pequeño", "ruta": n.ruta,
                           "tamano": resto, "carpeta": False, "categoria": "otros", "dominante": "", "resto": True,
                           "fraccion": resto / total if total else 0, "rama": rama})

    bajar(nodo, 1, 0.0, 1.0)
    return salida
