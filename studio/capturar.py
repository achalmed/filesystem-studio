#!/usr/bin/python3
"""studio/capturar.py — una captura de Filesystem Studio para la documentación, sin tocar el escritorio ni las
preferencias del autor: configuración y caché en una carpeta temporal, el esquema de color que se pida (con el tema de
Kvantum a juego), la carpeta y el instrumento que se indiquen. Con `--muestra`, sobre la carpeta inventada de
`muestra.py` y con `HOME` temporal: ninguna ruta de la máquina en pantalla.

    /usr/bin/python3 studio/capturar.py docs/figuras/filesystem-studio-mapa-oscuro.png --muestra --instrumento mapa \
        --esquema ~/.local/share/color-schemes/LliphiOscuro.colors
    /usr/bin/python3 studio/capturar.py salida.png --muestra --instrumento operaciones --operacion unir
"""

import argparse
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))


def _poner_forma(raiz, forma: str, color: str = "", arbol: bool = False) -> None:
    """La forma del mapa (rectángulos o anillos), el color de los anillos y el árbol en la VistaMapa de la ventana."""
    from gui_comun.qt import QObject
    for hijo in raiz.findChildren(QObject):
        if hijo.property("forma") in ("rectangulos", "anillos"):
            if forma:
                hijo.setProperty("forma", forma)
            if color:
                hijo.setProperty("modo", color)
            hijo.setProperty("conArbol", arbol)


def main() -> int:
    parser = argparse.ArgumentParser(description="Captura de Filesystem Studio")
    parser.add_argument("salida")
    parser.add_argument("--esquema", help="archivo .colors de KDE (relanza con XDG_CONFIG_HOME temporal)")
    parser.add_argument("--carpeta", default="", help="carpeta de trabajo (por omisión, la raíz del espacio de trabajo)")
    parser.add_argument("--instrumento", default="mapa", help="mapa · extensiones · duplicados · hardlinks · simbolicos · comparar · operaciones · informes")
    parser.add_argument("--muestra", action="store_true", help="la carpeta inventada de muestra.py, con HOME temporal")
    parser.add_argument("--entrar", default="", help="carpeta (relativa) en la que entra el mapa")
    parser.add_argument("--ver", default="", choices=("", "estructura"), help="en Informes: el árbol de la carpeta con sus opciones")
    parser.add_argument("--operacion", default="", choices=("", "carpetas", "hardlinks", "unir", "papelera", "renombrar"), help="planifica esa operación")
    parser.add_argument("--paso", type=int, default=-1, help="el paso de la operación que se muestra (0 planear … 5 deshacer)")
    parser.add_argument("--paleta", default=None, help="abre la paleta de órdenes con este texto")
    parser.add_argument("--forma", default="", choices=("", "rectangulos", "anillos"), help="el mapa en rectángulos o en anillos")
    parser.add_argument("--color", default="", choices=("", "carpeta", "tipo"), help="el color de los anillos: por carpeta o por tipo")
    parser.add_argument("--arbol", action="store_true", help="el árbol de carpetas a la izquierda del mapa")
    parser.add_argument("--aplicar", action="store_true", help="aplica la operación planificada (solo con --muestra: sobre la copia temporal)")
    parser.add_argument("--ancho", type=int, default=1360)
    parser.add_argument("--alto", type=int, default=860)
    args = parser.parse_args()

    if "FS_STUDIO_CAPTURA" not in os.environ:          # primera pasada: entorno temporal (y esquema) y relanzar
        from fs_app import aplicacion  # noqa: F401  (localiza gui_comun)
        from gui_comun.galeria.esquema import entorno_con_esquema
        carpeta = Path(tempfile.mkdtemp(prefix="filesystem-studio-captura-"))
        (carpeta / "config").mkdir(parents=True, exist_ok=True)
        config_usuario = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config")
        for nombre in ("kdeglobals", "kcminputrc", "Kvantum"):      # el aspecto del usuario, copiado; sus preferencias no
            origen = config_usuario / nombre
            if origen.is_dir():
                shutil.copytree(origen, carpeta / "config" / nombre, dirs_exist_ok=True)
            elif origen.is_file():
                shutil.copy2(origen, carpeta / "config" / nombre)
        if args.esquema:
            env = entorno_con_esquema(Path(args.esquema).expanduser(), carpeta / "config")
            tema = Path(args.esquema).stem                 # Kvantum a juego con el esquema (con QApplication pinta los controles)
            if (carpeta / "config" / "Kvantum" / tema).is_dir():
                (carpeta / "config" / "Kvantum" / "kvantum.kvconfig").write_text(f"[General]\ntheme={tema}\n", encoding="utf-8")
        else:
            env = dict(os.environ, XDG_CONFIG_HOME=str(carpeta / "config"))
        env["XDG_CACHE_HOME"] = str(carpeta / "cache")
        env["FS_STUDIO_CAPTURA"] = "1"
        env.setdefault("QT_QPA_PLATFORMTHEME", "kde")     # sin pantalla, la paleta de Qt también lee el kdeglobals temporal
        if args.muestra:                                  # reingeniería 2026-11-02: datos inventados, HOME temporal
            import muestra
            env["FS_STUDIO_MUESTRA"] = str(muestra.crear(carpeta / "casa"))
            env["XDG_DATA_HOME"] = env.get("XDG_DATA_HOME") or str(Path.home() / ".local" / "share")    # las fuentes del usuario
            env["HOME"] = str(carpeta / "casa")
        orden = [sys.executable, str(AQUI / "capturar.py")] + [a for a in sys.argv[1:] if not a.startswith("--esquema") and a != args.esquema]
        codigo = subprocess.run(orden, env=env).returncode
        shutil.rmtree(carpeta, ignore_errors=True)        # el temporal está en /tmp, que es RAM
        return codigo

    from fs_app import aplicacion
    from gui_comun.nucleo import Aplicacion
    from gui_comun.qt import QTimer

    app = Aplicacion(aplicacion.APP_ID, aplicacion.NOMBRE, version=aplicacion.APP_VERSION, nombre_ajustes=aplicacion.APP_NAME)
    piezas = aplicacion.construir(app)
    app.exponer("descripcionStudio", aplicacion.DESCRIPCION)
    espacio, tareas = piezas["espacio"], piezas["tareas"]
    piezas["settings"].set_reports_dir(str(Path(os.environ["XDG_CACHE_HOME"]) / "reportes"))
    from fs_app.utils.paths import DOCS_ROOT
    carpeta = os.environ.get("FS_STUDIO_MUESTRA") or (os.path.expanduser(args.carpeta) if args.carpeta else str(DOCS_ROOT))
    espacio.fijarCarpeta(carpeta)
    if not app.cargar(aplicacion.QML_DIR / "Main.qml"):
        return 1
    raiz = app.motor.rootObjects()[0]
    raiz.setProperty("width", args.ancho)
    raiz.setProperty("height", args.alto)
    raiz.setProperty("instrumento", "hardlinks" if args.instrumento == "enlaces" else args.instrumento)
    lab, op, hl, interfaz = piezas["laboratorio"], piezas["operacion"], piezas["hardlinks"], piezas["interfaz"]
    lab.analizar()
    pasos = []                                   # lo que se hace tras el análisis, en orden

    if args.instrumento in ("duplicados", "operaciones") or args.operacion in ("unir", "papelera"):
        pasos.append(lambda: lab.buscarDuplicados(4))
    if args.instrumento in ("enlaces", "hardlinks"):
        pasos.append(hl.detectar)
    if args.instrumento == "comparar":
        pasos.append(lambda: lab.comparar(carpeta + "-v2", False))
    if args.instrumento == "informes" and args.ver == "estructura":
        pasos.append(lambda: (interfaz.pedir.emit("instrumento", {"nombre": "informes", "ver": "estructura"}), piezas["arbol"].ejecutar()))
    elif args.instrumento == "informes":
        pasos.append(lab.generarInforme)
    if args.operacion == "carpetas":
        op.lista = "capitulos/anexos\nfiguras/finales\ndatos/externos\ncapitulos\n../fuera"
        pasos.append(op.planificarCarpetas)
    elif args.operacion == "hardlinks":
        op.nombre = "estilo.csl"
        pasos.append(op.planificarHardlinks)
    elif args.operacion == "unir":
        pasos.append(lambda: op.planificarUnion([]))
    elif args.operacion == "papelera":
        pasos.append(lambda: op.planificarPapelera([]))
    elif args.operacion == "renombrar":
        op.buscar, op.reemplazo, op.filtro, op.recursivo = r"\s+", "-", "*", True
        pasos.append(op.planificarRenombrar)
    if args.forma or args.color or args.arbol:
        pasos.append(lambda: _poner_forma(raiz, args.forma, args.color, args.arbol))
    if args.aplicar and args.operacion and os.environ.get("FS_STUDIO_MUESTRA"):       # nunca fuera de la muestra
        pasos.append(op.ejecutar)
    if args.entrar:
        pasos.append(lambda: lab.irA(os.path.join(carpeta, args.entrar)))

    def siguiente():
        if tareas.activa or tareas.cuantas:
            QTimer.singleShot(100, siguiente)
            return
        if pasos:
            pasos.pop(0)()
            QTimer.singleShot(150, siguiente)
            return
        if args.paso >= 0:
            QTimer.singleShot(100, lambda: _ver_paso(raiz, args.paso))
        if args.paleta is not None:
            QTimer.singleShot(900, lambda: interfaz.pedir.emit("paleta", {"texto": args.paleta}))
        app.capturar(args.salida, espera_ms=1800)

    QTimer.singleShot(400, siguiente)
    codigo = app.app.exec()
    app.cerrar()
    print("CAPTURA", args.salida)
    return codigo


def _ver_paso(raiz, paso: int) -> None:
    """El paso de la operación que se ve en la captura (la propiedad `pasoVisto` de la vista de operaciones)."""
    from gui_comun.qt import QObject
    for hijo in raiz.findChildren(QObject):
        if hijo.property("pasoVisto") is not None and hijo.property("operacion") is not None:
            hijo.setProperty("pasoVisto", paso)


if __name__ == "__main__":
    sys.exit(main())
