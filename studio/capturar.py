#!/usr/bin/python3
"""studio/capturar.py — una captura de Filesystem Studio con datos reales para la documentación, sin tocar el
escritorio ni las preferencias del autor: configuración y caché en una carpeta temporal, el esquema de color que se
pida, la carpeta de trabajo y la herramienta que se indiquen.

    /usr/bin/python3 studio/capturar.py docs/figuras/filesystem-studio-oscuro.png --carpeta ~/Documents/web --herramienta detectar
    /usr/bin/python3 studio/capturar.py docs/figuras/filesystem-studio-claro.png --esquema ~/Documents/lliphi/generado/esquema/LliphiClaro.colors
    /usr/bin/python3 studio/capturar.py salida.png --herramienta extensiones --paleta "hard"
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


def main() -> int:
    parser = argparse.ArgumentParser(description="Captura de Filesystem Studio con datos reales")
    parser.add_argument("salida")
    parser.add_argument("--esquema", help="archivo .colors de KDE (relanza con XDG_CONFIG_HOME temporal)")
    parser.add_argument("--carpeta", default="", help="carpeta de trabajo (por omisión, la raíz del espacio de trabajo)")
    parser.add_argument("--herramienta", default="detectar", help="explorar · arbol · extensiones · carpetas · detectar · crear · reportes")
    parser.add_argument("--fila", type=int, default=0, help="fila que queda seleccionada en el centro")
    parser.add_argument("--paleta", default=None, help="abre la paleta de órdenes con este texto")
    parser.add_argument("--ancho", type=int, default=1280)
    parser.add_argument("--alto", type=int, default=800)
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
        else:
            env = dict(os.environ, XDG_CONFIG_HOME=str(carpeta / "config"))
        env["XDG_CACHE_HOME"] = str(carpeta / "cache")
        env["FS_STUDIO_CAPTURA"] = "1"
        env.setdefault("QT_QPA_PLATFORMTHEME", "kde")     # sin pantalla, la paleta de Qt también lee el kdeglobals temporal
        orden = [sys.executable, str(AQUI / "capturar.py")] + [a for a in sys.argv[1:] if not a.startswith("--esquema") and a != args.esquema]
        return subprocess.run(orden, env=env).returncode

    from fs_app import aplicacion
    from gui_comun.nucleo import Aplicacion
    from gui_comun.qt import QTimer

    app = Aplicacion(aplicacion.APP_ID, aplicacion.NOMBRE, version=aplicacion.APP_VERSION, nombre_ajustes=aplicacion.APP_NAME)
    piezas = aplicacion.construir(app)
    app.exponer("descripcionStudio", aplicacion.DESCRIPCION)
    espacio, tareas = piezas["espacio"], piezas["tareas"]
    piezas["settings"].set_reports_dir(str(Path(os.environ["XDG_CACHE_HOME"]) / "reportes"))
    from fs_app.utils.paths import DOCS_ROOT
    espacio.fijarCarpeta(os.path.expanduser(args.carpeta) if args.carpeta else str(DOCS_ROOT))
    if not app.cargar(aplicacion.QML_DIR / "Main.qml"):
        return 1
    raiz = app.motor.rootObjects()[0]
    raiz.setProperty("width", args.ancho)
    raiz.setProperty("height", args.alto)
    espacio.fijarHerramienta(args.herramienta)
    ejecutar = {"explorar": piezas["explorador"].recargar, "arbol": piezas["arbol"].ejecutar, "extensiones": piezas["extensiones"].ejecutar,
                "carpetas": piezas["carpetas"].ejecutar, "detectar": piezas["hardlinks"].detectar, "crear": piezas["hardlinks"].planificar,
                "reportes": piezas["reportes"].recargar}
    if args.herramienta == "crear" and not piezas["hardlinks"].nombre:
        piezas["hardlinks"].nombre = "_metadata.yml"
    if args.herramienta == "carpetas" and not piezas["carpetas"].lista:
        piezas["carpetas"].lista = "docs\nsrc/modulo\nsrc/pruebas\n# comentario\n../fuera"
    ejecutar[args.herramienta]()

    def listo():
        if tareas.activa:
            QTimer.singleShot(100, listo)
            return
        raiz.setProperty("mostrarDetalles", True)
        raiz.setProperty("mostrarInferior", True)
        if args.fila >= 0:
            QTimer.singleShot(300, lambda: piezas["interfaz"].pedir.emit("seleccionar_fila", {"fila": args.fila}))
        if args.paleta is not None:
            QTimer.singleShot(900, lambda: piezas["interfaz"].pedir.emit("paleta", {"texto": args.paleta}))
        app.capturar(args.salida, espera_ms=1800)

    QTimer.singleShot(400, listo)
    codigo = app.app.exec()
    app.cerrar()
    print("CAPTURA", args.salida)
    return codigo


if __name__ == "__main__":
    sys.exit(main())
