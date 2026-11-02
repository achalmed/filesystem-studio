"""test_modelos_controladores.py — los modelos y los controladores de Filesystem Studio sobre carpetas temporales:
la carpeta de trabajo y las favoritas, el explorador perezoso, el árbol de texto, el escaneo de extensiones y su
exportación, el plan y la creación de carpetas con deshacer, la detección y la creación de hardlinks (simulada y
real) con su reporte, y los reportes. Nada toca el disco del autor (QSettings en XDG temporal)."""

from __future__ import annotations

import json
import os
import shutil
import time

import pytest

from conftest import arbol_de_prueba, requiere_binding


def _esperar(app, tareas, plazo=60.0):
    fin = time.time() + plazo
    while tareas.activa and time.time() < fin:
        app.processEvents()
        time.sleep(0.01)
    app.processEvents()
    assert not tareas.activa


@pytest.fixture
def entorno_temporal(tmp_path, monkeypatch):
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "config"))
    monkeypatch.setenv("XDG_CACHE_HOME", str(tmp_path / "cache"))
    return tmp_path


@pytest.fixture
def piezas(app, entorno_temporal):
    """Los controladores sobre un árbol temporal como carpeta de trabajo, con QSettings y reportes en temporal."""
    from gui_comun.consola import Consola
    from gui_comun.history_service import HistoryService
    from gui_comun.qt import QSettings
    from gui_comun.tareas import Tareas
    from fs_app.controladores.ajustes import Ajustes
    from fs_app.controladores.arbol import Arbol
    from fs_app.controladores.carpetas import Carpetas
    from fs_app.controladores.espacio import Espacio
    from fs_app.controladores.explorador import Explorador
    from fs_app.controladores.extensiones import Extensiones
    from fs_app.controladores.hardlinks import Hardlinks
    from fs_app.controladores.reportes import Reportes
    from fs_app.services.settings_service import SettingsService
    QSettings.setPath(QSettings.Format.NativeFormat, QSettings.Scope.UserScope, str(entorno_temporal / "config"))
    raiz = arbol_de_prueba(entorno_temporal / "trabajo")
    settings = SettingsService()
    settings.set_reports_dir(str(entorno_temporal / "reportes"))
    settings.set_favorite_paths([])
    settings.set_last_directory(str(raiz))
    consola = Consola()
    tareas = Tareas(consola)
    history = HistoryService()
    history.clear_undo_journal()
    espacio = Espacio(settings, history, consola)
    p = dict(settings=settings, consola=consola, tareas=tareas, history=history, espacio=espacio, raiz=raiz,
             explorador=Explorador(espacio), arbol=Arbol(espacio, settings, consola, tareas),
             extensiones=Extensiones(espacio, settings, consola, tareas), carpetas=Carpetas(espacio, settings, consola, tareas),
             hardlinks=Hardlinks(espacio, settings, consola, tareas), reportes=Reportes(espacio, settings, consola),
             ajustes=Ajustes(settings, espacio))
    yield p
    tareas.esperar()


@requiere_binding
def test_espacio_carpeta_y_favoritas(app, piezas):
    e, raiz = piezas["espacio"], piezas["raiz"]
    assert e.carpeta == str(raiz) and e.nombreCarpeta == "trabajo"
    assert "elementos" in e.resumen and "libres" in e.resumen
    assert e.fijarCarpeta(str(raiz / "no-existe")).startswith("No es una carpeta") and e.carpeta == str(raiz)
    assert e.fijarCarpeta(str(raiz / "docs")) == "" and e.nombreCarpeta == "docs"
    e.subir()
    assert e.carpeta == str(raiz)
    assert not e.esFavorita and e.favoritas == []
    e.alternarFavorita()
    assert e.esFavorita and e.favoritas[0]["ruta"] == str(raiz) and e.favoritas[0]["nombre"] == "fav:" + str(raiz)
    e.alternarFavorita()
    assert not e.esFavorita
    assert [h["nombre"] for h in e.herramientas] == ["explorar", "arbol", "extensiones", "carpetas", "detectar", "crear", "reportes"]
    e.fijarHerramienta("crear")
    assert e.herramienta == "crear" and e.indiceHerramienta == 5 and e.textoHerramienta == "Crear hardlinks"
    e.fijarHerramientaPorIndice(0)
    assert e.herramienta == "explorar"
    nombres = [x["nombre"] for x in e.entradas_paleta("")]
    assert "ir.detectar" in nombres


@requiere_binding
def test_explorador_perezoso(app, piezas):
    from gui_comun.qt import Qt
    ex, raiz = piezas["explorador"], piezas["raiz"]
    m = ex.modelo
    nombres = [n["valores"][0] for n in m.todas()]
    assert nombres == ["docs", "src", "README"]                      # carpetas primero; sin ocultos
    ex.fijarOcultos(True)
    assert ".oculta" in [n["valores"][0] for n in ex.modelo.todas()] and ".bashrc" in [n["valores"][0] for n in ex.modelo.todas()]
    ex.fijarOcultos(False)
    docs = m.index(0, 0)
    assert m.hasChildren(docs) and m.rowCount(docs) == 4                 # a.md, b.md, _metadata.yml, enlazado.txt
    assert m.data(m.index(0, 0, docs), Qt.ItemDataRole.DisplayRole) == "_metadata.yml"      # por nombre
    assert "Markdown" in m.data(m.index(1, 2, docs), Qt.ItemDataRole.DisplayRole)             # el tipo, por extensión
    ex.seleccionar(m.index(1, 0, docs))
    assert ex.rutaSeleccionada == str(raiz / "docs" / "a.md") and not ex.seleccionEsCarpeta
    etiquetas = [p["etiqueta"] for p in ex.propiedades]
    assert etiquetas[:3] == ["Nombre", "Ruta", "Tipo"] and "Inodo" in etiquetas and "Enlaces duros" in etiquetas
    assert piezas["espacio"].contexto == "docs/a.md"
    ex.seleccionar(docs)
    assert ex.seleccionEsCarpeta
    ex.usarComoCarpeta()
    assert piezas["espacio"].carpeta == str(raiz / "docs")
    assert [n["valores"][0] for n in ex.modelo.todas()] == ["_metadata.yml", "a.md", "b.md", "enlazado.txt"]
    ex.activar(ex.modelo.index(-1, -1))                                   # un índice inválido no hace nada


@requiere_binding
@pytest.mark.skipif(shutil.which("tree") is None, reason="falta tree")
def test_arbol_vista_previa_y_guardar(app, piezas):
    a, raiz = piezas["arbol"], piezas["raiz"]
    a.profundidad, a.formato = 2, "txt"
    a.ejecutar()
    _esperar(app, piezas["tareas"])
    assert "# Proyecto : trabajo" in a.texto and "docs" in a.texto and a.hayTexto
    a.formato = "md"
    a.aplicar()
    _esperar(app, piezas["tareas"])
    salida = raiz / "estructura.md"
    assert salida.is_file() and salida.read_text(encoding="utf-8").startswith("# Estructura: trabajo") and a.ultimoArchivo == str(salida)
    assert any(r["module"] == "Árbol" for r in piezas["history"].reports())
    destino = piezas["raiz"].parent / "exportado.md"
    a.exportar(str(destino))
    _esperar(app, piezas["tareas"])
    assert destino.is_file()
    assert a.rutaSugerida().endswith("estructura.md") and a.filtrosExportar == ["Markdown (*.md)"]
    assert a.targets[0] == "all" and a.simularBackend


@requiere_binding
def test_extensiones_escaneo_y_exportacion(app, piezas):
    from gui_comun.qt import Qt
    e, raiz = piezas["extensiones"], piezas["raiz"]
    e.excluirCarpetas = ".oculta"
    e.ejecutar()
    _esperar(app, piezas["tareas"])
    assert e.hayDatos and "Archivos: 11" in e.resumen and "Extensiones distintas: 5" in e.resumen
    m = e.modelo
    primera = m.data(m.index(0, 0), Qt.ItemDataRole.DisplayRole)
    assert primera == ".yml"                                              # 3 de 11
    m.ordenar(0, False)
    assert m.data(m.index(0, 0), Qt.ItemDataRole.DisplayRole) == ".md"          # por la extensión cruda: md, py, sin_extension, txt, yml
    m.filtrar("md")
    assert m.filas == 1
    e.fijarFila(0)
    assert e.seleccion["extension"] == ".md" and e.seleccion["cantidad"] == "2"
    m.filtrar("")
    assert e.distribucion.filas == 5
    rutas = {}
    for fmt in ("csv", "md"):
        rutas[fmt] = e.rutaSugerida(fmt)
        assert rutas[fmt].endswith("." + fmt) and "extensiones-trabajo-" in rutas[fmt]
        assert e.exportar(rutas[fmt], fmt) == "" and os.path.isfile(rutas[fmt])
    assert open(rutas["csv"], encoding="utf-8").readline().startswith("Extensión,Cantidad")
    assert "| .yml |" in open(rutas["md"], encoding="utf-8").read()
    assert sum(1 for r in piezas["history"].reports() if r["module"] == "Extensiones") == 2
    assert e.exportar("", "csv").startswith("No hay")                      # sin ruta: error, no excepción


@requiere_binding
def test_carpetas_plan_creacion_y_deshacer(app, piezas):
    c, raiz = piezas["carpetas"], piezas["raiz"]
    c.lista = "docs\nnueva/sub\notra\n# comentario\n../fuera\n"
    c.ejecutar()
    assert c.seCrearan == 2 and c.puedeAplicar and "rechazadas: 1" in c.resumen
    estados = [f["estado"] for f in c.plan.todas()]
    assert estados == ["ya existe", "se creará", "se creará", "rechazada"]
    c.simulacion = True
    c.aplicar()
    _esperar(app, piezas["tareas"])
    assert c.resumen.startswith("[SIMULACIÓN]") and not (raiz / "nueva").exists() and not c.hayDeshacer
    c.simulacion = False
    c.ejecutar()
    c.aplicar()
    _esperar(app, piezas["tareas"])
    assert (raiz / "nueva" / "sub").is_dir() and (raiz / "otra").is_dir() and c.hayDeshacer
    assert [f["estado"] for f in c.plan.todas()] == ["ya existía", "creada", "creada", "rechazada"]
    (raiz / "otra" / "lleno.txt").write_text("x", encoding="utf-8")
    c.deshacer()
    _esperar(app, piezas["tareas"])
    assert not (raiz / "nueva").exists() and (raiz / "otra").is_dir() and not c.hayDeshacer
    lista = raiz.parent / "lista.csv"
    lista.write_text("uno,x\n# no\ndos,y\n", encoding="utf-8")
    assert c.importar(str(lista)) == "" and c.lista == "uno\ndos" and c.seCrearan == 2
    assert c.importar(str(raiz.parent / "no-existe.txt")).startswith("No se pudo importar")


@requiere_binding
def test_hardlinks_detectar_reporte_y_crear(app, piezas):
    h, raiz = piezas["hardlinks"], piezas["raiz"]
    h.detectar()
    _esperar(app, piezas["tareas"])
    assert h.hayDeteccion and "Conjuntos: 1" in h.resumenDeteccion
    conjunto = h.deteccion.index(0, 0)
    datos = h.deteccion.datos(conjunto)
    assert datos["enlaces"] == 2 and len(datos["rutas"]) == 2 and h.deteccion.rowCount(conjunto) == 2
    h.seleccionarDeteccion(h.deteccion.index(0, 0, conjunto))
    assert h.rutaSeleccionada.endswith("enlazado.txt") and h.seleccion["ruta"] == h.rutaSeleccionada
    for fmt in ("csv", "json"):
        ruta = h.rutaSugeridaDeteccion(fmt)
        assert h.exportarDeteccion(ruta, fmt) == "" and os.path.isfile(ruta)
    assert json.load(open(h.rutaSugeridaDeteccion("json").rsplit("/", 1)[0] + "/" + sorted(os.listdir(piezas["settings"].reports_dir()))[1]))["total_groups"] == 1
    h.generarReporte()
    _esperar(app, piezas["tareas"])
    assert h.reporteMd.startswith("# Reporte de Auditoría") and os.path.isfile(h.rutaReporte)
    assert any(r.get("description") == "Reporte de auditoría" for r in piezas["history"].reports())
    # crear: tres copias idénticas de _metadata.yml en inodos distintos
    h.nombre = "_metadata.yml"
    h.exclusiones = ".oculta"
    h.planificar()
    _esperar(app, piezas["tareas"])
    assert h.puedeAplicar and h.seEnlazaran == 2 and "1 grupo(s)" in h.resumenPlan
    grupo = h.plan.index(0, 0)
    assert h.plan.rowCount(grupo) == 3 and [h.plan.datos(h.plan.index(i, 0, grupo))["valores"][1] for i in range(3)] == ["fuente", "se enlazará", "se enlazará"]
    h.simulacion = True
    h.aplicar()
    _esperar(app, piezas["tareas"])
    assert h.resumenPlan.startswith("[SIMULACIÓN] Enlaces creados: 2")
    inodos = {os.stat(raiz / p / "_metadata.yml").st_ino for p in ("docs", "src", "src/modulo")}
    assert len(inodos) == 3
    h.simulacion = False
    h.aplicar()
    _esperar(app, piezas["tareas"])
    assert h.resumenPlan.startswith("Enlaces creados: 2") and not h.puedeAplicar
    inodos = {os.stat(raiz / p / "_metadata.yml").st_ino for p in ("docs", "src", "src/modulo")}
    assert len(inodos) == 1                                               # ahora son hard links
    assert h.elegirArchivo(str(raiz / "docs" / "a.md")) is None and h.nombre == "a.md" and piezas["espacio"].carpeta == str(raiz / "docs")


@requiere_binding
def test_reportes(app, piezas):
    r, history, raiz = piezas["reportes"], piezas["history"], piezas["raiz"]
    assert r.modelo.filas == 0
    md = raiz.parent / "informe.md"
    md.write_text("# Informe\n\nhola\n", encoding="utf-8")
    history.add_report("Hardlinks", str(md), "Reporte de auditoría")
    history.add_report("Árbol", str(raiz.parent / "no-existe.txt"))
    r.recargar()
    assert r.modelo.filas == 2
    filas = r.tabla.todas()
    assert filas[0]["nombre"] == "no-existe.txt (no existe)" and filas[0]["habilitado"] is False
    r.fijarFila(1)
    assert r.filaActual == 1 and r.datos(1)["ruta"] == str(md) and r.esMarkdown(1) and r.contenido(1).startswith("# Informe")
    assert r.contenido(0) == "" and r.datos(9) == {}
    html = r.rutaSugerida(1, "html")
    assert r.exportar(1, html, "html") == "" and os.path.isfile(html) and r.modelo.filas == 3
    assert r.exportar(0, str(raiz.parent / "x.html"), "html") != ""
    r.modelo.filtrar("informe")
    assert r.modelo.filas == 2 and r.modelo.filaOrigen(0) in (0, 1)
    r.modelo.filtrar("")
    r.quitar(0)
    assert r.modelo.filas == 2


@requiere_binding
def test_ajustes(app, piezas):
    a, s = piezas["ajustes"], piezas["settings"]
    a.profundidad = 4
    a.excluirCarpetas = ".git\n\nbuild\n"
    a.anadirFavorita(str(piezas["raiz"]))
    assert s.default_depth() == 4 and s.exclude_dirs() == [".git", "build"] and a.favoritas.filas == 1
    assert piezas["espacio"].esFavorita
    a.quitarFavorita(0)
    assert a.favoritas.filas == 0 and not piezas["espacio"].esFavorita
    a.guardar()
