"""fs_app/aplicacion.py — arma Filesystem Studio: la aplicación (gui_comun.nucleo), los servicios, los controladores,
el registro de acciones (menú, barra, menú contextual, paleta, atajos) y carga `qml/Main.qml`.

Toda operación existe una sola vez, aquí, en `Acciones`. «Ejecutar» (F5) y «Aplicar» (Ctrl+Intro) son dos acciones
cuyo texto, icono y disponibilidad cambian con la herramienta activa (`Espacio.herramienta`); lo que necesita un
diálogo lo pide a QML por `Interfaz.pedir(nombre)`, y QML llama de vuelta a los controladores. Python no construye
interfaz.
"""

from __future__ import annotations

import subprocess
from pathlib import Path

from gui_comun.acciones import Acciones, StandardKey
from gui_comun.consola import Consola
from gui_comun.history_service import HistoryService
from gui_comun.nucleo import Aplicacion
from gui_comun.qt import QObject, Signal, Slot
from gui_comun.tareas import Tareas

from fs_app.controladores.ajustes import Ajustes
from fs_app.controladores.arbol import Arbol
from fs_app.controladores.carpetas import Carpetas
from fs_app.controladores.espacio import HERRAMIENTAS, Espacio
from fs_app.controladores.explorador import Explorador
from fs_app.controladores.extensiones import Extensiones
from fs_app.controladores.hardlinks import Hardlinks
from fs_app.controladores.reportes import Reportes
from fs_app.services.settings_service import SettingsService
from fs_app.utils.paths import QML_DIR, RECURSOS_DIR, REPO

APP_ID = "filesystem-studio"
NOMBRE = "Filesystem Studio"
APP_VERSION = "2.0.0"
ORG_NAME = "EdisonAchalma"
APP_NAME = "FilesystemStudio"            # el applicationName de QSettings de 1.x: las preferencias se conservan
DESCRIPCION = ("Una carpeta de trabajo y siete herramientas sobre ella: explorar, dibujar su estructura, contar los archivos "
               "por extensión, crear carpetas en lote, detectar o crear hardlinks y revisar los reportes. Las cinco "
               "herramientas de terminal del repositorio siguen funcionando por su cuenta.")
ACENTO = "verde"                          # el icono del lanzador: la única marca del studio


def datos_lanzador() -> dict:
    return dict(app_id=APP_ID, nombre=NOMBRE, comentario="Árboles de carpetas, extensiones, carpetas en lote y hardlinks",
                orden=["/usr/bin/python3", str(Path(__file__).resolve().parents[1] / "main.py")],
                logo_svg=(RECURSOS_DIR / "marca.svg").read_text(encoding="utf-8"), acento=ACENTO,
                categorias="Utility;FileTools;", palabras="archivos;carpetas;árbol;hardlinks;extensiones;")


class Interfaz(QObject):
    """Lo que Python pide a QML (abrir un diálogo, enfocar el filtro, ir a una pestaña) y poco más."""

    pedir = Signal(str, "QVariantMap")

    @Slot(str)
    def abrir(self, nombre: str) -> None:
        self.pedir.emit(nombre, {})


def construir(app: Aplicacion) -> dict:
    """Crea servicios, controladores y acciones, y los expone al QML. Devuelve lo creado (para las pruebas)."""
    settings = SettingsService()
    history = HistoryService()
    consola = Consola()
    tareas = Tareas(consola)
    interfaz = Interfaz()
    espacio = Espacio(settings, history, consola)
    explorador = Explorador(espacio)
    arbol = Arbol(espacio, settings, consola, tareas)
    extensiones = Extensiones(espacio, settings, consola, tareas)
    carpetas = Carpetas(espacio, settings, consola, tareas)
    hardlinks = Hardlinks(espacio, settings, consola, tareas)
    reportes = Reportes(espacio, settings, consola)
    ajustes = Ajustes(settings, espacio)
    acciones = Acciones()
    acciones.estandar(NOMBRE)
    pedir = lambda nombre: (lambda *_: interfaz.pedir.emit(nombre, {}))

    # la ruta sobre la que actúan Dolphin, terminal y copiar: el elemento seleccionado en Explorar o la carpeta de trabajo
    def objetivo() -> str:
        h = espacio.herramienta
        if h == "explorar" and explorador.rutaSeleccionada:
            return explorador.rutaSeleccionada
        if h in ("detectar", "crear") and hardlinks.rutaSeleccionada:
            return hardlinks.rutaSeleccionada
        return espacio.carpeta

    # --- Archivo
    acciones.registrar("archivo.abrir_carpeta", "&Abrir carpeta de trabajo…", "folder-open", StandardKey.Open, "Archivo", al_disparar=pedir("carpeta"),
                       descripcion="La carpeta sobre la que trabajan todas las herramientas")
    acciones.registrar("archivo.subir", "Carpeta &superior", "go-up", "Alt+Up", "Archivo", al_disparar=espacio.subir)
    acciones.registrar("archivo.inicio", "Carpeta de &inicio", "go-home", "Alt+Home", "Archivo", al_disparar=espacio.inicio)
    acciones.registrar("archivo.favorita", "Carpeta &favorita", "folder-favorites", "Ctrl+D", "Archivo", marcable=True, al_disparar=espacio.alternarFavorita,
                       descripcion="Añade o quita la carpeta de trabajo de las favoritas (panel de navegación)")
    acciones.registrar("archivo.dolphin", "Abrir en &Dolphin", "system-file-manager", None, "Archivo", al_disparar=lambda *_: espacio.abrirDolphin(objetivo()),
                       descripcion="Abre la carpeta (o la del elemento seleccionado) en el gestor de archivos")
    acciones.registrar("archivo.terminal", "Abrir &terminal aquí", "utilities-terminal", "Shift+F4", "Archivo", al_disparar=lambda *_: espacio.abrirTerminal(objetivo()))
    acciones.registrar("archivo.copiar", "&Copiar ruta", "edit-copy", "Ctrl+Shift+C", "Archivo", al_disparar=lambda *_: espacio.copiarRuta(objetivo()))
    # --- Editar
    acciones.registrar("editar.filtrar", "&Filtrar", "edit-find", StandardKey.Find, "Editar", al_disparar=pedir("filtrar"),
                       descripcion="Filtra la tabla o el árbol de la herramienta activa")
    acciones.registrar("editar.todo", "Seleccionar &todo", "edit-select-all", StandardKey.SelectAll, "Editar", al_disparar=pedir("seleccionar_todo"))
    acciones.registrar("editar.importar", "&Importar lista de carpetas…", "document-import", "Ctrl+I", "Editar", al_disparar=pedir("importar"),
                       descripcion="TXT (una por línea), CSV (primera columna) o Markdown (elementos de lista)")
    # --- Ver › Herramienta
    for i, (nombre, texto, icono, *_r) in enumerate(HERRAMIENTAS, start=1):
        acciones.registrar(f"ver.herr.{nombre}", f"&{i} {texto}", icono, f"Ctrl+{i}", "Ver › Herramienta", marcable=True,
                           al_disparar=lambda *_, n=nombre: espacio.fijarHerramienta(n))
    acciones.registrar("ver.ocultos", "Mostrar archivos &ocultos", "view-hidden", "Alt+.", "Ver", marcable=True,
                       al_disparar=lambda marcada: explorador.fijarOcultos(bool(marcada)))
    acciones.registrar("ver.expandir", "&Expandir todo", "expand-all", "Ctrl+Shift+Plus", "Ver", al_disparar=pedir("expandir"))
    acciones.registrar("ver.contraer", "&Contraer todo", "collapse-all", "Ctrl+Shift+Minus", "Ver", al_disparar=pedir("contraer"))
    # --- Herramienta (lo que hace la herramienta activa)
    acciones.registrar("herr.ejecutar", "&Ejecutar", "system-run", StandardKey.Refresh, "Herramienta", al_disparar=lambda *_: ejecutar())
    acciones.registrar("herr.aplicar", "&Aplicar", "dialog-ok-apply", "Ctrl+Return", "Herramienta", habilitada=False, al_disparar=pedir("aplicar"),
                       descripcion="Escribe lo planificado, tras confirmar con el recuento")
    acciones.registrar("herr.cancelar", "&Cancelar la operación", "process-stop", None, "Herramienta", habilitada=False, al_disparar=tareas.cancelar)
    acciones.registrar("herr.deshacer", "&Deshacer la última creación de carpetas", "edit-undo", StandardKey.Undo, "Herramienta", habilitada=False,
                       al_disparar=carpetas.deshacer, descripcion="Elimina las carpetas que creó la última vez, solo si siguen vacías")
    acciones.registrar("herr.exportar", "E&xportar…", "document-export", "Ctrl+E", "Herramienta", al_disparar=pedir("exportar"),
                       descripcion="El resultado de la herramienta activa a un archivo (los formatos dependen de ella)")
    acciones.registrar("herr.reporte", "Generar &reporte de auditoría", "text-markdown", None, "Herramienta", al_disparar=hardlinks.generarReporte,
                       descripcion="El reporte Markdown de la última detección de hardlinks, guardado en la carpeta de reportes")
    acciones.registrar("herr.proyectos", "Actualizar estructuras de &proyectos…", "view-list-tree", None, "Herramienta", al_disparar=pedir("proyectos"),
                       descripcion="Ejecuta script_proyect_tree sobre los grupos de proyectos del espacio de trabajo")
    # --- Explorar y Reportes (contextuales)
    acciones.registrar("explorar.abrir", "A&brir", "document-open", None, "Explorar", al_disparar=lambda *_: espacio.abrir(objetivo()))
    acciones.registrar("explorar.usar", "&Usar como carpeta de trabajo", "folder-open", None, "Explorar", al_disparar=explorador.usarComoCarpeta)
    acciones.registrar("explorar.propiedades", "&Propiedades", "document-properties", "Alt+Return", "Explorar", al_disparar=pedir("propiedades"))
    acciones.registrar("explorar.favorita", "Añadir a fa&voritas", "folder-favorites", None, "Explorar",
                       al_disparar=lambda *_: espacio.alternarFavoritaDe(objetivo()) if explorador.seleccionEsCarpeta else None)
    acciones.registrar("reporte.abrir", "&Abrir reporte", "document-open", None, "Reportes", al_disparar=pedir("reporte_abrir"))
    acciones.registrar("reporte.carpeta", "Abrir su &carpeta", "folder-open", None, "Reportes", al_disparar=pedir("reporte_carpeta"))
    acciones.registrar("reporte.quitar", "&Quitar de la lista", "list-remove", StandardKey.Delete, "Reportes", al_disparar=pedir("reporte_quitar"),
                       descripcion="Solo del historial; el archivo no se borra")
    # --- Ayuda
    acciones.registrar("ayuda.manual", "&Manual de Filesystem Studio", "help-contents", StandardKey.HelpContents, "Ayuda",
                       al_disparar=lambda *_: subprocess.Popen(["xdg-open", str(REPO / "studio" / "README.md")]))

    acciones.definir_menus([
        ("&Archivo", ["archivo.abrir_carpeta", "archivo.subir", "archivo.inicio", "archivo.favorita", "|", "archivo.dolphin", "archivo.terminal",
                      "archivo.copiar", "|", "app.salir"]),
        ("&Editar", ["editar.filtrar", "editar.todo", "|", "editar.importar"]),
        ("&Ver", ["ventana.navegacion", "ventana.detalles", "ventana.inferior", "|",
                  ("&Herramienta", [f"ver.herr.{n}" for n, *_r in HERRAMIENTAS]), "|",
                  "ver.ocultos", "ver.expandir", "ver.contraer", "|", "ventana.pantalla_completa"]),
        ("&Herramienta", ["herr.ejecutar", "herr.aplicar", "herr.cancelar", "|", "herr.deshacer", "|", "herr.exportar", "herr.reporte", "|",
                          "explorar.abrir", "explorar.usar", "explorar.propiedades", "|", "reporte.abrir", "reporte.carpeta", "reporte.quitar", "|",
                          "herr.proyectos", "ventana.paleta"]),
        ("A&justes", ["app.ajustes"]),
        ("Ay&uda", ["ayuda.manual", "app.acerca"]),
    ])
    acciones.definir_barra(["herr.ejecutar", "herr.aplicar", "|", "herr.exportar"])
    acciones.anadir_fuente(espacio.entradas_paleta)

    # ------------------------------------------------- Ejecutar y Aplicar según la herramienta activa
    EJECUTAR = {"explorar": explorador.recargar, "arbol": arbol.ejecutar, "extensiones": extensiones.ejecutar, "carpetas": carpetas.ejecutar,
                "detectar": hardlinks.detectar, "crear": hardlinks.planificar, "reportes": reportes.recargar}

    def ejecutar():
        EJECUTAR[espacio.herramienta]()

    def herramienta_cambiada():
        h = espacio.herramienta
        _n, _t, _i, (texto_e, icono_e), aplicar = next(x for x in HERRAMIENTAS if x[0] == h)
        a = acciones.accion("herr.ejecutar")
        a.texto, a.icono = texto_e, icono_e
        b = acciones.accion("herr.aplicar")
        b.texto, b.icono = (aplicar or ("&Aplicar", "dialog-ok-apply"))
        b.visible = aplicar is not None
        for nombre in acciones.nombres():
            if nombre.startswith("ver.herr."):
                acciones.marcar(nombre, nombre == f"ver.herr.{h}")
        acciones.habilitar("editar.importar", h == "carpetas")
        acciones.habilitar("herr.reporte", h == "detectar" and hardlinks.hayDeteccion)
        acciones.habilitar("herr.proyectos", h == "arbol")
        acciones.habilitar("ver.ocultos", h == "explorar")
        for nombre in ("ver.expandir", "ver.contraer"):
            acciones.habilitar(nombre, h in ("explorar", "detectar", "crear"))
        for nombre in ("explorar.abrir", "explorar.usar", "explorar.propiedades", "explorar.favorita"):
            acciones.habilitar(nombre, h == "explorar" and bool(explorador.rutaSeleccionada))
        acciones.habilitar("explorar.usar", h == "explorar" and explorador.seleccionEsCarpeta)
        acciones.habilitar("explorar.favorita", h == "explorar" and explorador.seleccionEsCarpeta)
        for nombre in ("reporte.abrir", "reporte.carpeta", "reporte.quitar"):
            acciones.habilitar(nombre, h == "reportes")
        acciones.habilitar("herr.exportar", h in ("arbol", "extensiones", "detectar", "reportes"))
        aplicar_cambiado()

    def aplicar_cambiado():
        h = espacio.herramienta
        puede = {"arbol": True, "carpetas": carpetas.puedeAplicar, "crear": hardlinks.puedeAplicar}.get(h, False)
        acciones.habilitar("herr.aplicar", bool(puede) and not tareas.activa)
        acciones.habilitar("herr.deshacer", carpetas.hayDeshacer)
        acciones.habilitar("herr.cancelar", tareas.activa)
        acciones.habilitar("herr.ejecutar", not tareas.activa)
        acciones.habilitar("herr.reporte", h == "detectar" and hardlinks.hayDeteccion and not tareas.activa)

    espacio.herramientaCambiada.connect(herramienta_cambiada)
    espacio.favoritasCambiadas.connect(lambda: acciones.marcar("archivo.favorita", espacio.esFavorita))
    explorador.seleccionCambiada.connect(herramienta_cambiada)
    explorador.cambiado.connect(lambda: acciones.marcar("ver.ocultos", explorador.ocultos))
    carpetas.planCambiado.connect(aplicar_cambiado)
    hardlinks.planCambiado.connect(aplicar_cambiado)
    hardlinks.deteccionCambiada.connect(aplicar_cambiado)
    tareas.cambiada.connect(aplicar_cambiado)
    herramienta_cambiada()
    acciones.marcar("archivo.favorita", espacio.esFavorita)

    piezas = dict(settings=settings, history=history, consola=consola, tareas=tareas, interfaz=interfaz, espacio=espacio,
                  explorador=explorador, arbol=arbol, extensiones=extensiones, carpetas=carpetas, hardlinks=hardlinks,
                  reportes=reportes, ajustes=ajustes, acciones=acciones)
    for nombre, objeto in piezas.items():
        app.exponer(nombre, objeto)
    app._piezas = piezas           # que vivan lo que la aplicación
    return piezas


def main(argv: list[str]) -> int:
    from gui_comun import lanzador
    atendido = lanzador.desde_main(argv, **datos_lanzador())         # --instalar-lanzador / --quitar-lanzador
    if atendido is not None:
        return atendido
    app = Aplicacion(APP_ID, NOMBRE, version=APP_VERSION, organizacion=ORG_NAME, nombre_ajustes=APP_NAME)
    construir(app)
    app.exponer("descripcionStudio", DESCRIPCION)
    return app.ejecutar(QML_DIR / "Main.qml", humo="--smoke" in argv)
