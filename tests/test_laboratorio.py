"""test_laboratorio.py — la reingeniería de 2026-11-02 sobre carpetas temporales (nunca `~/Documents` real):

- servicios puros: el análisis (cada inodo una vez, enlaces simbólicos aparte), el treemap (áreas proporcionales,
  dentro del lienzo), los duplicados por contenido (los hardlinks cuentan como una copia), la comparación de dos carpetas;
- el laboratorio: análisis, árbol, mapa, contenido, migas, extensiones, exportación, duplicados, comparación, informe;
- las operaciones en seis pasos: crear carpetas (plan, conflictos, ejecutar, verificar, informe, deshacer), enlazar las
  copias de un nombre (la herramienta del tema) y unir duplicados, con la verificación por inodo.
"""

from __future__ import annotations

import os
import time

import pytest

from conftest import arbol_de_prueba, requiere_binding


def _esperar(app, tareas, plazo=60.0):
    fin = time.time() + plazo
    quietos = 0
    while time.time() < fin and quietos < 5:
        app.processEvents()
        quietos = quietos + 1 if not tareas._vivos else 0
        time.sleep(0.02)
    app.processEvents()
    assert not tareas._vivos


def _grande(ruta, n: int, semilla: int) -> None:
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_bytes(bytes((semilla * 7 + i) % 251 for i in range(n)))


# ------------------------------------------------------------------------------------------- servicios puros
def test_analisis_cuenta_cada_inodo_una_vez(tmp_path):
    from fs_app.services import analisis
    raiz = arbol_de_prueba(tmp_path / "t")
    _grande(raiz / "datos" / "grande.csv", 100_000, 1)
    os.link(raiz / "datos" / "grande.csv", raiz / "docs" / "grande-enlazado.csv")
    os.symlink("../docs/a.md", raiz / "src" / "atajo.md")
    a = analisis.escanear(str(raiz))
    assert a.ahorro_hardlinks == 100_000 + 3                    # «hl\n» y el CSV: el segundo nombre de cada uno no cuenta
    assert a.raiz.tamano < 100_000 + 1000 and a.raiz.archivos == 13
    assert a.extensiones["csv"][0] == 2 and a.categorias["datos"][1] == 100_000
    assert [os.path.basename(s) for s in a.simbolicos] == ["atajo.md"]
    assert a.buscar(str(raiz / "src" / "modulo")).archivos == 2 and a.buscar("/otra") is None
    sin_ocultos = analisis.escanear(str(raiz), ocultos=False)
    assert sin_ocultos.raiz.archivos == a.raiz.archivos - 1      # .bashrc
    assert analisis.extension("x.TAR.GZ") == "tar.gz" and analisis.extension(".bashrc") == "(oculto)"
    assert analisis.extension("README") == "(sin extensión)" and analisis.categoria("pdf") == "documentos"


def test_treemap_proporcional_y_dentro_del_lienzo():
    from fs_app.services import analisis
    rects = analisis.squarify([60, 30, 10], 0, 0, 200, 100)
    areas = [w * h for _x, _y, w, h in rects]
    assert [round(a) for a in areas] == [12000, 6000, 2000]
    assert all(x >= 0 and y >= 0 and x + w <= 200.001 and y + h <= 100.001 for x, y, w, h in rects)
    assert analisis.squarify([0, 0], 0, 0, 10, 10) == [(0, 0, 0.0, 0.0), (0, 0, 0.0, 0.0)]
    raiz = analisis.Nodo("r", "/r", tamano=100, hijos=[analisis.Nodo("a", "/r/a", tamano=70, sueltos=[("x.pdf", 70, "pdf")])],
                         sueltos=[("y.png", 30, "png")])
    m = analisis.mapa(raiz, 400, 300)
    nivel1 = [e for e in m if e["nivel"] == 1]
    assert [e["nombre"] for e in nivel1] == ["a", "y.png"] and nivel1[0]["carpeta"] and nivel1[1]["categoria"] == "imagenes"
    assert [e["nombre"] for e in m if e["nivel"] == 2] == ["x.pdf"]          # dentro de la carpeta, lo suyo
    assert analisis.dominante(raiz.hijos[0]) == "documentos"


def test_duplicados_por_contenido(tmp_path):
    from fs_app.services import duplicados
    raiz = arbol_de_prueba(tmp_path / "t")
    _grande(raiz / "a.bin", 200_000, 3)
    _grande(raiz / "src" / "a-copia.bin", 200_000, 3)
    _grande(raiz / "otro.bin", 200_000, 4)                       # mismo tamaño, distinto contenido
    grupos = duplicados.buscar(str(raiz))
    assert [(g.tamano, len(g.copias)) for g in grupos] == [(200_000, 2), (11, 3)]      # el que más desperdicia, primero
    assert grupos[0].desperdicio == 200_000
    assert not any("enlazado" in c.ruta for g in grupos for c in g.copias)            # un hardlink no es un duplicado
    assert duplicados.buscar(str(raiz), minimo=1024)[0].tamano == 200_000 and len(duplicados.buscar(str(raiz), minimo=1024)) == 1


def test_comparar_dos_carpetas(tmp_path):
    from fs_app.services import comparar
    a, b = tmp_path / "a", tmp_path / "b"
    for d in (a, b):
        (d / "sub").mkdir(parents=True)
        (d / "igual.txt").write_text("x", encoding="utf-8")
        os.utime(d / "igual.txt", (1_700_000_000, 1_700_000_000))
    (a / "solo-a.txt").write_text("a", encoding="utf-8")
    (b / "solo-b.txt").write_text("b", encoding="utf-8")
    (a / "distinto.txt").write_text("uno", encoding="utf-8")
    (b / "distinto.txt").write_text("dos!", encoding="utf-8")
    (a / "sub" / "mismo.txt").write_text("m", encoding="utf-8")
    os.link(a / "sub" / "mismo.txt", b / "sub" / "mismo.txt")
    r = comparar.comparar(str(a), str(b))
    estados = {f["rel"]: f["estado"] for f in r["filas"]}
    assert estados == {"distinto.txt": "distinto", "igual.txt": "igual", "solo-a.txt": "solo_a", "solo-b.txt": "solo_b",
                       "sub": "igual", "sub/mismo.txt": "mismo"}
    os.utime(b / "igual.txt", (1_800_000_000, 1_800_000_000))       # otra fecha, mismo contenido
    assert {f["rel"]: f["estado"] for f in comparar.comparar(str(a), str(b))["filas"]}["igual.txt"] == "distinto"
    assert {f["rel"]: f["estado"] for f in comparar.comparar(str(a), str(b), por_contenido=True)["filas"]}["igual.txt"] == "igual"


# ------------------------------------------------------------------------------------------- controladores
@pytest.fixture
def lab(app, tmp_path, monkeypatch):
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "config"))
    monkeypatch.setenv("XDG_CACHE_HOME", str(tmp_path / "cache"))
    from gui_comun import errores as gc_errores
    from gui_comun.consola import Consola
    from gui_comun.history_service import HistoryService
    from gui_comun.qt import QSettings
    from gui_comun.tareas import Tareas
    from fs_app.controladores.espacio import Espacio
    from fs_app.controladores.laboratorio import Laboratorio
    from fs_app.controladores.operacion import Operacion
    from fs_app.services.settings_service import SettingsService
    QSettings.setPath(QSettings.Format.NativeFormat, QSettings.Scope.UserScope, str(tmp_path / "config"))
    raiz = arbol_de_prueba(tmp_path / "trabajo")
    _grande(raiz / "datos" / "panel.csv", 50_000, 5)
    _grande(raiz / "respaldo" / "panel (copia).csv", 50_000, 5)
    os.symlink("/no/existe/de/verdad", raiz / "roto")
    settings = SettingsService()
    settings.set_reports_dir(str(tmp_path / "reportes"))
    settings.set_favorite_paths([])
    settings.set_last_directory(str(raiz))
    consola = Consola()
    errores = gc_errores.Errores(consola)
    gc_errores.fijar_predeterminado(errores)
    tareas = Tareas(consola, errores=errores)
    history = HistoryService()
    espacio = Espacio(settings, history, consola)
    laboratorio = Laboratorio(espacio, settings, consola, tareas)
    operacion = Operacion(espacio, laboratorio, settings, consola, tareas)
    yield dict(raiz=raiz, espacio=espacio, lab=laboratorio, op=operacion, tareas=tareas, history=history, errores=errores, tmp=tmp_path)
    tareas.esperar()
    gc_errores.fijar_predeterminado(None)


@requiere_binding
def test_laboratorio_analisis_mapa_y_extensiones(app, lab):
    l, raiz = lab["lab"], lab["raiz"]
    assert not l.hayAnalisis and l.resumen.startswith("Sin analizar") and l.mapa(400, 300) == []
    l.analizar()
    _esperar(app, lab["tareas"])
    assert l.hayAnalisis and l.actual == str(raiz) and l.nodoActual["esRaiz"]
    c = l.cifras
    assert c["archivos"] == 13 and c["simbolicos"] == 1 and c["rotos"] == 1 and c["hayAhorro"]
    assert "enlaces rotos" in l.resumen and l.simbolicos.fila(0)["roto"]
    assert [m["nombre"] for m in l.migas] == ["trabajo"]
    assert l.contenido.fila(0)["nombre"] in ("datos", "respaldo") and l.contenido.fila(0)["carpeta"]
    rects = l.mapa(600, 400)
    assert rects and all(r["w"] >= 0 and r["x"] + r["w"] <= 600.01 for r in rects) and "texto" in rects[0]
    l.irA(str(raiz / "src" / "modulo"))
    assert [m["nombre"] for m in l.migas] == ["trabajo", "src", "modulo"] and l.nodoActual["archivos"] == 2
    l.subir()
    assert l.actual == str(raiz / "src")
    l.irA("/no/existe")
    assert l.actual == str(raiz / "src")
    assert l.extensiones.rowCount() > 3 and l.barrasExtensiones["categorias"][0] == "csv"
    for ext in ("csv", "md", "xlsx"):
        ruta = str(lab["tmp"] / f"ext.{ext}")
        error = l.exportarExtensiones(ruta)
        assert error == "" or ext == "xlsx", error               # Excel solo si hay openpyxl
        if not error:
            assert os.path.getsize(ruta) > 0
    assert any(p["clave"] for p in l.propiedades(str(raiz / "docs" / "a.md")))
    # otra carpeta: lo analizado deja de valer
    lab["espacio"].fijarCarpeta(str(raiz / "docs"))
    assert not l.hayAnalisis and l.mapa(400, 300) == []


@requiere_binding
def test_laboratorio_duplicados_comparar_e_informe(app, lab, tmp_path):
    l, raiz = lab["lab"], lab["raiz"]
    l.analizar()
    l.buscarDuplicados(1)
    _esperar(app, lab["tareas"])
    assert l.hayDuplicados and "desperdiciados" in l.resumenDuplicados and l.cifras["gruposDuplicados"] == 1
    assert l.grupos_para_unir([0])[0][1][0].endswith("panel.csv")
    l.buscarDuplicados(0)
    _esperar(app, lab["tareas"])
    assert l.cifras["gruposDuplicados"] == 2                     # con los pequeños, también los _metadata.yml
    otra = tmp_path / "otra"
    otra.mkdir()
    (otra / "README").write_text("distinto\n", encoding="utf-8")
    l.comparar(str(otra), False)
    _esperar(app, lab["tareas"])
    cuenta = l.cuentaComparacion
    assert cuenta["hay"] and cuenta["distinto"] == 1 and cuenta["solo_a"] > 5
    l.filtrarComparacion("distinto")
    assert l.comparacion.filas == 1 and l.comparacion.fila(0)["rel"] == "README"
    l.comparar(str(raiz), False)                                 # la misma: aviso, nada
    l.generarInforme()
    assert l.rutaInforme.endswith(".md") and os.path.isfile(l.rutaInforme)
    assert "## Carpetas que más ocupan" in l.informe and "## Enlaces simbólicos rotos" in l.informe and "## Duplicados" in l.informe


@requiere_binding
def test_operacion_carpetas_en_seis_pasos(app, lab):
    op, raiz, tareas = lab["op"], lab["raiz"], lab["tareas"]
    assert op.paso == 0 and not op.puedeEjecutar and op.planificarCarpetas()        # sin lista
    op.lista = "nueva/sub\ndocs\n../fuera\n# comentario\notra"
    assert op.planificarCarpetas() == ""
    assert op.paso == 1 and op.tipo == "carpetas" and op.puedeEjecutar
    # la banda de los seis pasos (2026-11-18): planear, simular y respaldar quedan hechos con el plan
    assert op.pasos == ["Planear", "Simular", "Respaldar", "Aplicar", "Verificar", "Deshacer"]
    assert op.alcanzado == 3 and "vacías" in op.respaldo and "aún no" in op.comoDeshacer
    assert sorted(a["rel"] for a in op.afectados.todas()) == ["nueva/sub", "otra"]
    assert {c["motivo"] for c in op.conflictos.todas()} == {"ya existe: se omite", "ruta insegura"}
    assert "Se crearán 2" in op.consecuencias() and "2 se omiten" in op.consecuencias()
    assert not (raiz / "nueva").exists()                        # planificar no escribe
    verificadas = []
    tareas.verificada.connect(lambda n, ok, d: verificadas.append(ok))
    op.ejecutar()
    _esperar(app, tareas)
    assert (raiz / "nueva" / "sub").is_dir() and (raiz / "otra").is_dir()
    assert op.paso == 6 and op.resultado["verificado"] and verificadas == [True]
    assert op.comprobados.filas == 2 and all(f["ok"] for f in op.comprobados.todas())
    assert os.path.isfile(op.rutaInforme) and "## 5. Verificación" in op.informe and "**Superada**" in op.informe
    assert not op.puedeEjecutar and op.hayDeshacer
    assert op.alcanzado == 5 and op.comoDeshacer.startswith("Se puede deshacer")
    (raiz / "otra" / "algo.txt").write_text("x", encoding="utf-8")          # una ya no está vacía: se deja
    op.deshacer()
    _esperar(app, tareas)
    assert not (raiz / "nueva").exists() and (raiz / "otra").is_dir() and op.hayDeshacer
    assert op.alcanzado == 5                                     # deshecho a medias: el paso 6 no se da por hecho
    op.descartar()
    assert op.paso == 0 and op.afectados.filas == 0


@requiere_binding
def test_operacion_hardlinks_y_union_verificadas_por_inodo(app, lab):
    op, l, raiz, tareas = lab["op"], lab["lab"], lab["raiz"], lab["tareas"]
    op.nombre = "_metadata.yml"
    assert op.planificarHardlinks() == ""
    _esperar(app, tareas)
    assert op.tipo == "hardlinks" and op.afectados.filas == 2 and op.conflictos.filas == 0
    op.ejecutar()
    _esperar(app, tareas)
    assert os.path.samefile(raiz / "docs" / "_metadata.yml", raiz / "src" / "_metadata.yml")
    assert op.resultado["verificado"] and op.paso == 6
    # unir: el par de CSV duplicados
    l.buscarDuplicados(1)
    _esperar(app, tareas)
    assert op.planificarUnion([]) == ""
    afectados = [a["rel"] for a in op.afectados.todas()]
    assert afectados == ["respaldo/panel (copia).csv"] and "editar uno edita todos" in op.consecuencias()
    op.ejecutar()
    _esperar(app, tareas)
    assert os.path.samefile(raiz / "datos" / "panel.csv", raiz / "respaldo" / "panel (copia).csv") and op.resultado["verificado"]
    # un plan nuevo sobre lo ya unido: todo son conflictos («ya es un hardlink»), nada que ejecutar
    l.buscarDuplicados(1)
    _esperar(app, tareas)
    assert not l.hayDuplicados and op.planificarUnion([])


# --------------------------------------------------------------------- pendientes del 2026-11-03
def test_analisis_incremental_reutiliza_lo_que_no_cambio(tmp_path):
    from fs_app.services import analisis
    raiz = arbol_de_prueba(tmp_path / "trabajo")
    (raiz / "hondo" / "a" / "b").mkdir(parents=True)
    (raiz / "hondo" / "a" / "b" / "x.bin").write_bytes(b"x" * 1000)
    primero = analisis.escanear(str(raiz))
    assert primero.leidas > 3 and primero.reutilizadas == 0
    # nada cambió: todo se reutiliza y las cifras son las mismas
    segundo = analisis.escanear(str(raiz), previo=primero)
    assert segundo.leidas == 0 and segundo.reutilizadas == primero.leidas
    assert (segundo.raiz.tamano, segundo.raiz.archivos, segundo.raiz.carpetas) == (primero.raiz.tamano, primero.raiz.archivos, primero.raiz.carpetas)
    assert segundo.extensiones == primero.extensiones and segundo.mayores == primero.mayores
    # un archivo nuevo en una carpeta honda: se lee solo esa carpeta
    (raiz / "hondo" / "a" / "b" / "nuevo.csv").write_bytes(b"1" * 4000)
    tercero = analisis.escanear(str(raiz), previo=segundo)
    assert tercero.leidas == 1 and tercero.raiz.tamano == primero.raiz.tamano + 4000
    assert tercero.buscar(str(raiz / "hondo")).tamano == 5000 and tercero.extensiones["csv"][1] >= 4000
    # editado en su sitio: la carpeta no cambia de fecha (el incremental no lo ve) … y reanalizar la rama sí
    os.utime(raiz / "hondo" / "a" / "b", ns=(1, tercero.buscar(str(raiz / "hondo" / "a" / "b")).mtime))
    (raiz / "hondo" / "a" / "b" / "x.bin").write_bytes(b"x" * 3000)
    os.utime(raiz / "hondo" / "a" / "b", ns=(1, tercero.buscar(str(raiz / "hondo" / "a" / "b")).mtime))
    cuarto = analisis.escanear(str(raiz), previo=tercero)
    assert cuarto.raiz.tamano == tercero.raiz.tamano                     # el límite documentado
    analisis.reescanear(cuarto, str(raiz / "hondo"))
    assert cuarto.raiz.tamano == tercero.raiz.tamano + 2000 and cuarto.buscar(str(raiz / "hondo")).tamano == 7000
    # otras opciones (sin ocultos): no se reutiliza un análisis hecho con otras
    assert analisis.escanear(str(raiz), ocultos=False, previo=cuarto).reutilizadas == 0


def test_hardlinks_una_vez_tras_reanalizar_una_rama(tmp_path):
    from fs_app.services import analisis
    raiz = tmp_path / "r"
    (raiz / "a").mkdir(parents=True)
    (raiz / "b").mkdir()
    (raiz / "a" / "f.bin").write_bytes(b"z" * 5000)
    os.link(raiz / "a" / "f.bin", raiz / "b" / "g.bin")
    a = analisis.escanear(str(raiz))
    assert a.raiz.tamano == 5000 and a.ahorro_hardlinks == 5000
    analisis.reescanear(a, str(raiz / "b"))
    assert a.raiz.tamano == 5000 and a.ahorro_hardlinks == 5000          # la rama releída no cuenta dos veces el inodo


def test_anillos_reparten_la_vuelta():
    from fs_app.services import analisis
    hoja = analisis.Nodo("h", "/r/a/h", tamano=300, sueltos=[("x.pdf", 300, "pdf")])
    a = analisis.Nodo("a", "/r/a", tamano=600, hijos=[hoja], sueltos=[("y.png", 300, "png")])
    raiz = analisis.Nodo("r", "/r", tamano=1000, hijos=[a], sueltos=[("z.csv", 399, "csv"), ("w.txt", 1, "txt")])
    s = analisis.anillos(raiz, minimo=0.01)
    nivel1 = [x for x in s if x["nivel"] == 1]
    assert [x["nombre"] for x in nivel1] == ["a", "z.csv", "lo más pequeño"]          # w.txt (0,1 %) va junto
    assert abs(nivel1[0]["fin"] - 0.6) < 1e-9 and abs(nivel1[-1]["fin"] - 1.0) < 1e-9
    nivel2 = [x for x in s if x["nivel"] == 2]
    assert [x["nombre"] for x in nivel2] == ["h", "y.png"] and abs(nivel2[-1]["fin"] - 0.6) < 1e-9   # dentro de «a»
    assert nivel2[0]["carpeta"] and nivel2[1]["categoria"] == "imagenes"
    assert [x["nombre"] for x in s if x["nivel"] == 3] == ["x.pdf"]
    assert analisis.anillos(raiz, niveles=1)[-1]["nivel"] == 1
    # la rama (2026-11-18, colorear por carpeta como Filelight): el número del primer anillo, heredado hacia fuera
    assert [x["rama"] for x in nivel1] == [0, 1, -1]
    assert {x["rama"] for x in s if x["nivel"] > 1} == {0}


@requiere_binding
def test_laboratorio_actualizar_reanalizar_y_anillos(app, lab):
    l, raiz, tareas = lab["lab"], lab["raiz"], lab["tareas"]
    l.analizar()
    _esperar(app, tareas)
    total = l._analisis.raiz.tamano
    assert l.anillos() and abs(max(s["fin"] for s in l.anillos() if s["nivel"] == 1) - 1.0) < 1e-6
    # lo más pesado lleva la rama (y el color) de su segmento del primer anillo
    ramas = {s["ruta"]: s["rama"] for s in l.anillos() if s["nivel"] == 1 and not s.get("resto")}
    for f in l.contenido.todas():
        assert f["rama"] == ramas.get(f["ruta"], -1), f["nombre"]
    l.irA(str(raiz / "datos"))
    (raiz / "datos" / "nuevo.bin").write_bytes(b"n" * 2500)
    l.actualizar()
    _esperar(app, tareas)
    assert l._analisis.raiz.tamano == total + 2500 and l._analisis.reutilizadas > 0
    assert l.actual == str(raiz / "datos")                               # se queda en la carpeta en que estaba
    l.reanalizarCarpeta(str(raiz / "datos"))
    _esperar(app, tareas)
    assert l._analisis.raiz.tamano == total + 2500 and l.actual == str(raiz / "datos")
    # el árbol se ordena por cabecera con los valores crudos (tamaño), no por el texto («9 KB» > «10 MB»)
    l.arbol.ordenar(1, True)
    raiz_indice = l.arbol.index(0, 0)
    tamanos = [l.arbol.datos(l.arbol.index(i, 0, raiz_indice))["tamano"] for i in range(l.arbol.rowCount(raiz_indice))]
    assert tamanos == sorted(tamanos, reverse=True)


@requiere_binding
def test_quitar_duplicados_a_la_papelera_en_seis_pasos(app, lab, monkeypatch):
    """Con la papelera de una carpeta temporal (XDG_DATA_HOME): la copia sobrante va a ella y la primera se conserva."""
    import shutil
    if not shutil.which("gio"):
        pytest.skip("sin gio")
    op, l, raiz, tareas = lab["op"], lab["lab"], lab["raiz"], lab["tareas"]
    monkeypatch.setenv("XDG_DATA_HOME", str(lab["tmp"] / "datos"))
    l.buscarDuplicados(1)
    _esperar(app, tareas)
    assert op.planificarPapelera([]) == ""
    assert op.tipo == "papelera" and op.estadoOperacion == "eliminacion" and op.puedeEjecutar
    assert [a["rel"] for a in op.afectados.todas()] == ["respaldo/panel (copia).csv"]
    assert "papelera" in op.consecuencias() and "se conserva una copia" in op.consecuencias()
    op.ejecutar()
    _esperar(app, tareas)
    assert not (raiz / "respaldo" / "panel (copia).csv").exists() and (raiz / "datos" / "panel.csv").is_file()
    assert op.resultado["verificado"] and op.paso == 6 and "papelera" in op.informe
    papelera = lab["tmp"] / "datos" / "Trash" / "files"
    assert [p.name for p in papelera.iterdir()] == ["panel (copia).csv"]                 # recuperable


@requiere_binding
def test_papelera_bloqueada_sin_gio_y_hardlink_de_la_conservada(app, lab, tmp_path, monkeypatch):
    from fs_app.services import pasos
    a, b = tmp_path / "a.txt", tmp_path / "b.txt"
    a.write_text("x", encoding="utf-8")
    os.link(a, b)
    monkeypatch.setattr(pasos.shutil, "which", lambda _n: None)
    plan = pasos.planificar_papelera(str(tmp_path), [{"conservar": str(a), "tamano": 1, "quitar": [[str(b)], [str(tmp_path / "no")]]}])
    assert plan.bloqueado and not plan.afectados
    motivos = " ".join(c["motivo"] for c in plan.conflictos)
    assert "gio" in motivos and "hardlink de la que se conserva" in motivos and "ya no existe" in motivos


@requiere_binding
def test_renombrar_en_lote_con_conflictos_y_deshacer(app, lab):
    op, raiz, tareas = lab["op"], lab["raiz"], lab["tareas"]
    fotos = raiz / "fotos"
    fotos.mkdir()
    for n in ("IMG_001.jpg", "IMG_002.jpg", "IMG_003.jpg", "nota.txt"):
        (fotos / n).write_text(n, encoding="utf-8")
    (fotos / "viaje-2.jpg").write_text("ya estaba", encoding="utf-8")
    lab["espacio"].fijarCarpeta(str(fotos))
    op.buscar, op.reemplazo, op.filtro = r"^IMG_0*(\d+)", r"viaje-\1", "*.jpg"
    assert op.planificarRenombrar() == ""
    assert op.tipo == "renombrar" and sorted(a["rel"] for a in op.afectados.todas()) == ["IMG_001.jpg", "IMG_003.jpg"]
    assert [c["rel"] for c in op.conflictos.todas()] == ["IMG_002.jpg"]                    # viaje-2.jpg ya existe
    op.ejecutar()
    _esperar(app, tareas)
    assert sorted(p.name for p in fotos.iterdir()) == ["IMG_002.jpg", "nota.txt", "viaje-1.jpg", "viaje-2.jpg", "viaje-3.jpg"]
    assert op.resultado["verificado"] and op.hayDeshacer and "renombrado" in op.textoDeshacer
    op.deshacer()
    _esperar(app, tareas)
    assert sorted(p.name for p in fotos.iterdir()) == ["IMG_001.jpg", "IMG_002.jpg", "IMG_003.jpg", "nota.txt", "viaje-2.jpg"]
    assert not op.hayDeshacer
    # la numeración {n}, con ceros según cuántos sean; un patrón no válido se explica
    op.buscar, op.reemplazo, op.filtro = r"^.*$", "foto-{n}.jpg", "IMG_*"
    assert op.planificarRenombrar() == ""
    assert [a["detalle"] for a in op.afectados.todas()] == ["→ foto-1.jpg", "→ foto-2.jpg", "→ foto-3.jpg"]
    op.buscar = "("
    assert "no son válidos" in op.planificarRenombrar()


@requiere_binding
def test_mover_en_lote_y_destino_que_falta(app, lab):
    op, raiz, tareas = lab["op"], lab["raiz"], lab["tareas"]
    origen = raiz / "bandeja"
    (origen / "sub").mkdir(parents=True)
    for n in ("a.pdf", "b.pdf", "c.txt", "sub/d.pdf"):
        (origen / n).write_text(n, encoding="utf-8")
    destino = raiz / "archivados"
    lab["espacio"].fijarCarpeta(str(origen))
    op.filtro, op.destino, op.recursivo = "*.pdf", str(destino), True
    assert op.planificarMover() == "" and op.bloqueado and not op.puedeEjecutar         # el destino no existe
    destino.mkdir()
    (destino / "b.pdf").write_text("ya", encoding="utf-8")
    assert op.planificarMover() == ""
    assert sorted(a["rel"] for a in op.afectados.todas()) == ["a.pdf", "sub/d.pdf"] and [c["rel"] for c in op.conflictos.todas()] == ["b.pdf"]
    op.ejecutar()
    _esperar(app, tareas)
    assert sorted(p.name for p in destino.iterdir()) == ["a.pdf", "b.pdf", "d.pdf"] and (origen / "b.pdf").exists()
    assert op.resultado["verificado"]
    op.deshacer()
    _esperar(app, tareas)
    assert (origen / "a.pdf").exists() and (origen / "sub" / "d.pdf").exists() and sorted(p.name for p in destino.iterdir()) == ["b.pdf"]
