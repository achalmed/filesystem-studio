"""test_studio.py — Filesystem Studio (QML + Kirigami sobre gui-comun 2.x) abre su ventana sin pantalla con el Python
del sistema y encuentra sus backends en este mismo repo (sesión 9; fase 5 QML el 2026-11-02).

- los backends cuelgan de la raíz de este repo y existen; ninguno se busca por SCRIPTS_LINUX (retirada de core/env);
- `gui_comun` (lo común de los studios) se importa del repo `gui-comun/` (o instalado);
- la ventana principal se carga y se cierra con `QT_QPA_PLATFORM=offscreen`, y `studio/main.py --smoke` sale con 0;
- cada componente QML del studio se instancia sin errores; ningún color propio en el QML; ninguna marca dentro.
"""

from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path

import pytest

from conftest import PYTHON_SISTEMA, REPO, STUDIO, correr_python, entorno_gui, requiere_binding, requiere_sistema

QML = STUDIO / "fs_app" / "qml"

RUTAS = """
import sys, json; sys.path.insert(0, sys.argv[1])
from fs_app.utils import paths
import gui_comun
print(json.dumps({"gui_comun": gui_comun.__file__, **{n: str(getattr(paths, n)) for n in ['BACKEND_TREE', 'BACKEND_COUNT', 'BACKEND_FOLDERS', 'BACKEND_HL_CREATOR', 'BACKEND_HL_DETECTOR']}}))
"""

ABRIR = """
import sys, json; sys.path.insert(0, sys.argv[1])
from fs_app import aplicacion
from gui_comun.nucleo import Aplicacion
from gui_comun.qt import QTimer
app = Aplicacion("filesystem-studio", "Filesystem Studio", version="prueba", nombre_ajustes="FilesystemStudio")
piezas = aplicacion.construir(app); app.exponer("descripcionStudio", "prueba")
errores = []
app.motor.warnings.connect(lambda avisos: errores.extend(a.toString() for a in avisos))
ok = app.cargar(aplicacion.QML_DIR / "Main.qml")
raiz = app.motor.rootObjects()[0] if ok else None
titulo = raiz.property("title") if raiz else ""
QTimer.singleShot(600, app.app.quit); app.app.exec(); app.cerrar()
a = piezas["acciones"]
print(json.dumps({"ok": ok, "titulo": titulo, "errores": errores, "acciones": a.nombres(), "menus": [m["titulo"] for m in a.menus],
                  "atajos": {n: a[n].atajo for n in a.nombres()}, "operaciones": {n: [a[n].operacion, a[n].requiereConfirmacion] for n in a.nombres()},
                  "conflictos": a.conflictos()}))
"""

COMPONENTE = """
import sys, json, os; sys.path.insert(0, sys.argv[1])
from fs_app import aplicacion
from gui_comun.nucleo import Aplicacion
from gui_comun.qt import QTimer, QUrl
app = Aplicacion("filesystem-studio", "Filesystem Studio", version="prueba", nombre_ajustes="FilesystemStudio")
aplicacion.construir(app); app.exponer("descripcionStudio", "prueba")
app.motor.addImportPath(str(aplicacion.QML_DIR))
errores = []
app.motor.warnings.connect(lambda avisos: errores.extend(a.toString() for a in avisos))
nombre, carpeta = sys.argv[2], sys.argv[3]
ruta = os.path.join(os.environ["XDG_CACHE_HOME"], "Prueba_" + nombre + ".qml")
os.makedirs(os.path.dirname(ruta), exist_ok=True)
props = sys.argv[4]
open(ruta, "w").write('import QtQuick\\nimport GuiComun\\nimport "file://%s/%s"\\nVentanaBase { id: ventana; acciones: studio.acciones; visible: false; %s { id: objeto; %s } }\\n' % (str(aplicacion.QML_DIR), carpeta, nombre, props))
ok = app.cargar(ruta)
QTimer.singleShot(400, app.app.quit); app.app.exec(); app.cerrar()
print(json.dumps({"ok": ok, "errores": errores}))
"""


@requiere_sistema
def test_backends_en_este_repo(tmp_path):
    r = correr_python(RUTAS, entorno_gui(tmp_path))
    assert r.returncode == 0, r.stderr
    s = json.loads(r.stdout.strip().splitlines()[-1])
    assert s.pop("gui_comun").endswith("gui-comun/gui_comun/__init__.py")
    for nombre, ruta in s.items():
        p = Path(ruta)
        assert p.parent == REPO and p.is_dir(), f"{nombre}: {ruta} no es una suite de primer nivel de {REPO}"


def test_ningun_backend_por_core_env():
    """Ni SCRIPTS_LINUX (retirada de core/env) ni subir carpetas con parents[n] para llegar a otro repo."""
    malos = []
    for f in STUDIO.rglob("*.py"):
        for n, linea in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
            if "SCRIPTS_LINUX" in linea or re.search(r"parents\[[3-9]\]", linea):
                malos.append(f"{f.relative_to(REPO)}:{n}: {linea.strip()}")
    assert not malos, "\n".join(malos)


def test_sin_qtwidgets_ni_widgets_congelados():
    """El studio es QGuiApplication: nada de QtWidgets ni de gui_comun.widgets (congelado) en su código."""
    malos = []
    for f in STUDIO.rglob("*.py"):
        if "/services/" in str(f):           # export_service usa QtGui (QTextDocument, QPdfWriter); los servicios son de 1.x
            continue
        for n, linea in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
            if not linea.lstrip().startswith(("import ", "from ")):
                continue
            if "QtWidgets" in linea or "gui_comun.widgets" in linea or "gui_comun.diseno" in linea:
                malos.append(f"{f.relative_to(REPO)}:{n}: {linea.strip()}")
    assert not malos, "\n".join(malos)


@requiere_sistema
def test_abre_y_cierra_su_ventana(tmp_path):
    r = correr_python(ABRIR, entorno_gui(tmp_path))
    assert r.returncode == 0, f"código {r.returncode}\n{r.stderr[-3000:]}"
    datos = json.loads(r.stdout.strip().splitlines()[-1])
    assert datos["ok"], r.stderr[-3000:]
    assert "Filesystem Studio" in datos["titulo"]
    graves = [e for e in datos["errores"] if "TypeError" in e or "ReferenceError" in e or "is not a type" in e or "Cannot assign" in e]
    assert not graves, "\n".join(graves)
    # las órdenes de la reingeniería (docs/reingenieria.md §3), cada una registrada una sola vez; sin los paneles de VentanaStudio
    for n in ("archivo.abrir_carpeta", "archivo.subir", "archivo.inicio", "archivo.favorita", "archivo.dolphin", "archivo.terminal",
              "archivo.copiar", "lab.analizar", "lab.duplicados", "lab.hardlinks", "lab.informe", "lab.ocultos", "op.ejecutar",
              "op.deshacer", "op.descartar", "ver.salida", "herr.proyectos", "ventana.paleta", "app.ajustes", "app.acerca", "app.salir"):
        assert n in datos["acciones"], n
    for i, h in enumerate(("mapa", "extensiones", "duplicados", "hardlinks", "simbolicos", "comparar", "operaciones", "informes"), start=1):
        assert datos["atajos"][f"ver.instr.{h}"] == f"Ctrl+{i}", h
    assert not {"ventana.navegacion", "ventana.detalles", "ventana.inferior"} & set(datos["acciones"])
    assert datos["menus"] == ["&Archivo", "&Laboratorio", "&Operación", "&Ver", "&Herramientas", "A&justes", "Ay&uda"]
    assert datos["atajos"]["lab.analizar"] == "F5" and datos["atajos"]["op.ejecutar"] == "Ctrl+Return" and datos["conflictos"] == {}
    # F5 solo lee; Ctrl+Intro escribe (y la ventana confirma); deshacer borra (confirmado siempre)
    assert datos["operaciones"]["lab.analizar"] == ["lectura", False] and datos["operaciones"]["op.ejecutar"][0] == "escritura"
    assert datos["operaciones"]["op.deshacer"] == ["eliminacion", True]


@requiere_sistema
def test_main_smoke(tmp_path):
    r = subprocess.run([PYTHON_SISTEMA, str(STUDIO / "main.py"), "--smoke"], env=entorno_gui(tmp_path),
                       capture_output=True, text=True, timeout=120, cwd=tmp_path)
    assert r.returncode == 0, f"código {r.returncode}\n{r.stderr[-3000:]}"
    ruido = [l for l in r.stderr.splitlines() if "TypeError" in l or "ReferenceError" in l]
    assert not ruido, "\n".join(ruido)


COMPONENTES = sorted((p.parent.name, p.stem) for p in QML.glob("*/*.qml"))
# lo que cada componente necesita (2026-11-02: reciben su controlador y, si confirman, la ventana)
_LAB = "laboratorio: studio.laboratorio"
PROPIEDADES = {"VistaMapa": _LAB, "VistaExtensiones": _LAB, "VistaDuplicados": _LAB, "VistaHardlinks": _LAB, "VistaSimbolicos": _LAB,
               "VistaComparar": _LAB, "BandaOperacion": "operacion: studio.operacion; acciones: studio.acciones",
               "VistaInformes": _LAB, "MapaEspacio": _LAB + "; width: 400; height: 300",
               "AnillosEspacio": _LAB + "; width: 400; height: 300",
               "VistaOperaciones": "operacion: studio.operacion; ventana: ventana"}


@requiere_sistema
@pytest.mark.parametrize("carpeta,nombre", COMPONENTES, ids=[f"{c}/{n}" for c, n in COMPONENTES])
def test_cada_componente_qml(carpeta, nombre, tmp_path):
    r = correr_python(COMPONENTE, entorno_gui(tmp_path), nombre, carpeta, PROPIEDADES.get(nombre, ""))
    assert r.returncode == 0, r.stderr[-3000:]
    datos = json.loads(r.stdout.strip().splitlines()[-1])
    assert datos["ok"], r.stderr[-3000:]
    graves = [e for e in datos["errores"] if "TypeError" in e or "ReferenceError" in e or "is not a type" in e or "Cannot assign" in e]
    assert not graves, "\n".join(graves)


def test_sin_colores_propios_en_qml():
    malos = []
    for qml in QML.rglob("*.qml"):
        for n, linea in enumerate(qml.read_text(encoding="utf-8").splitlines(), 1):
            sin_comentario = linea.split("//")[0]
            if re.search(r'"#[0-9a-fA-F]{3,8}"', sin_comentario) or re.search(r'\bfont\.(pointSize|pixelSize|family)\s*:\s*["\d]', sin_comentario):
                malos.append(f"{qml.relative_to(STUDIO)}:{n}: {linea.strip()}")
    assert not malos, "\n".join(malos)


def test_sin_marca_dentro_de_la_ventana():
    """Ningún nombre ni logotipo del studio dentro de la ventana (rediseno.md): el título lo pone KWin."""
    codigo = "\n".join(l.split("//")[0] for l in (QML / "Main.qml").read_text(encoding="utf-8").splitlines())
    assert "logotipo" not in codigo.lower() and "logo_svg" not in codigo and "marca.svg" not in codigo
    assert 'text: "Filesystem Studio"' not in codigo
    assert not [l for l in codigo.splitlines() if "text:" in l and "Filesystem Studio" in l]


def test_controles_sin_texto_con_nombre_accesible():
    """Cada ToolButton de solo icono y cada campo del QML propio declaran Accessible.name (o lo hereda de BotonAccion)."""
    malos = []
    for qml in QML.rglob("*.qml"):
        texto = qml.read_text(encoding="utf-8")
        for m in re.finditer(r"QQC2\.(ToolButton|TextField|TextArea|SpinBox|ComboBox) \{([^{}]*(?:\{[^{}]*\}[^{}]*)*)\}", texto):
            cuerpo = m.group(2)
            if "Accessible.name" not in cuerpo and "Kirigami.FormData.label" not in cuerpo and "text:" not in cuerpo:
                malos.append(f"{qml.relative_to(STUDIO)}: {m.group(1)} sin Accessible.name: {cuerpo.strip()[:60]}")
    assert not malos, "\n".join(malos)


def test_lanzador_y_suite_con_python_del_sistema():
    assert '"/usr/bin/python3"' in (STUDIO / "fs_app" / "aplicacion.py").read_text(encoding="utf-8")
    assert "/usr/bin/python3" in (REPO / "install.sh").read_text(encoding="utf-8")
    assert "/usr/bin/python3" in (STUDIO / "suite.yml").read_text(encoding="utf-8")
    assert (STUDIO / "main.py").read_text(encoding="utf-8").startswith("#!/usr/bin/python3")
