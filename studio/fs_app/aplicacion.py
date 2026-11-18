"""fs_app/aplicacion.py — arma Filesystem Studio: la aplicación (gui_comun.nucleo), los servicios, los controladores,
el registro de acciones (menú, paleta, atajos) y carga `qml/Main.qml`.

Reingeniería 2026-11-02: un laboratorio de sistemas de archivos (`docs/reingenieria.md`). Toda operación existe una
sola vez, aquí, en `Acciones`, con su estado (lectura, escritura, eliminación); F5 analiza siempre (no cambia de
sentido con la herramienta) y Ctrl+Intro aplica (el paso 4) la operación planificada, tras confirmar. Lo que necesita
la interfaz se pide a QML por `Interfaz.pedir(nombre)`. Python no construye interfaz.
"""

from __future__ import annotations

from pathlib import Path

from gui_comun.acciones import Acciones, StandardKey
from gui_comun.consola import Consola
from gui_comun.history_service import HistoryService
from gui_comun.nucleo import Aplicacion
from gui_comun.qt import QObject, Signal, Slot
from gui_comun.tareas import Tareas

from fs_app.controladores.ajustes import Ajustes
from fs_app.controladores.arbol import Arbol
from fs_app.controladores.espacio import Espacio
from fs_app.controladores.hardlinks import Hardlinks
from fs_app.controladores.laboratorio import Laboratorio
from fs_app.controladores.operacion import Operacion
from fs_app.controladores.reportes import Reportes
from fs_app.services.settings_service import SettingsService
from fs_app.utils.paths import QML_DIR, RECURSOS_DIR, REPO

APP_ID = "filesystem-studio"
NOMBRE = "Filesystem Studio"
APP_VERSION = "3.0.0"
ORG_NAME = "EdisonAchalma"
APP_NAME = "FilesystemStudio"            # el applicationName de QSettings de 1.x: las preferencias se conservan
DESCRIPCION = ("Un laboratorio de sistemas de archivos: el espacio de una carpeta en anillos (o en rectángulos), "
               "lo que ocupa cada tipo de archivo, los duplicados por contenido, los hardlinks y los enlaces simbólicos, "
               "la comparación de dos carpetas, las escrituras en seis pasos (planear, simular, respaldar, aplicar, "
               "verificar, deshacer) y los informes de auditoría. Las cinco herramientas de terminal del repositorio siguen "
               "funcionando por su cuenta.")

# los instrumentos (Ver › Instrumento, Ctrl+1…8): nombre interno, texto del menú, icono del tema
INSTRUMENTOS = (("mapa", "&Mapa del espacio", "office-chart-pie"), ("extensiones", "&Extensiones", "office-chart-bar"),
                ("duplicados", "&Duplicados", "edit-copy"), ("hardlinks", "&Hardlinks", "link"),
                ("simbolicos", "Enlaces &simbólicos", "emblem-symbolic-link"), ("comparar", "&Comparar", "document-compare"),
                ("operaciones", "&Operaciones", "system-run"), ("informes", "&Informes", "text-markdown"))
ACENTO = "verde"                          # el icono del lanzador: la única marca del studio


def datos_lanzador() -> dict:
    return dict(app_id=APP_ID, nombre=NOMBRE, comentario="El espacio de una carpeta, duplicados, hardlinks y operaciones verificadas",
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
    arbol = Arbol(espacio, settings, consola, tareas)
    hardlinks = Hardlinks(espacio, settings, consola, tareas)
    reportes = Reportes(espacio, settings, consola)
    laboratorio = Laboratorio(espacio, settings, consola, tareas)
    operacion = Operacion(espacio, laboratorio, settings, consola, tareas)
    ajustes = Ajustes(settings, espacio)
    acciones = Acciones()
    # sin los conmutadores de paneles de VentanaStudio; F11 pantalla completa
    acciones.estandar(NOMBRE, paneles=False, atajos={"ventana.pantalla_completa": "F11"})
    pedir = lambda nombre, **datos: (lambda *_: interfaz.pedir.emit(nombre, datos))

    # --- Archivo
    acciones.registrar("archivo.abrir_carpeta", "&Elegir la carpeta de análisis…", "folder-open", StandardKey.Open, "Archivo",
                       al_disparar=pedir("carpeta"), descripcion="La carpeta que se analiza y sobre la que se opera")
    acciones.registrar("archivo.subir", "Carpeta &superior", "go-up", "Alt+Up", "Archivo",
                       al_disparar=lambda *_: laboratorio.subir() if laboratorio.hayAnalisis and not laboratorio.nodoActual.get("esRaiz", True) else espacio.subir(),
                       descripcion="En el mapa, sube un nivel; si ya está arriba, cambia a la carpeta superior")
    acciones.registrar("archivo.inicio", "Carpeta &personal", "go-home", "Alt+Home", "Archivo", al_disparar=espacio.inicio)
    acciones.registrar("archivo.favorita", "Carpeta &favorita", "folder-favorites", "Ctrl+D", "Archivo", marcable=True,
                       al_disparar=lambda *_: espacio.alternarFavorita())
    acciones.registrar("archivo.dolphin", "Mostrar en &Dolphin", "system-file-manager", None, "Archivo", operacion="lectura",
                       al_disparar=lambda *_: espacio.abrirDolphin(laboratorio.actual or espacio.carpeta),
                       descripcion="Abre Dolphin con la carpeta del mapa señalada")
    acciones.registrar("archivo.terminal", "Abrir &terminal aquí", "utilities-terminal", "Shift+F4", "Archivo",
                       al_disparar=lambda *_: espacio.abrirTerminal(laboratorio.actual or espacio.carpeta))
    acciones.registrar("archivo.copiar", "&Copiar la ruta", "edit-copy", "Ctrl+Shift+C", "Archivo",
                       al_disparar=lambda *_: espacio.copiarRuta(laboratorio.actual or espacio.carpeta))
    # --- Laboratorio
    acciones.registrar("lab.analizar", "&Analizar", "view-refresh", "F5", "Laboratorio", al_disparar=laboratorio.analizar, operacion="lectura",
                       descripcion="Recorre la carpeta: tamaños, tipos, enlaces (cada inodo una vez, como du)")
    acciones.registrar("lab.actualizar", "Actualizar &lo que cambió", "view-refresh", "Shift+F5", "Laboratorio", al_disparar=laboratorio.actualizar,
                       operacion="lectura", descripcion="Lee del disco solo las carpetas con cambios (algo creado, borrado o renombrado "
                                                         "dentro); lo editado en su sitio, con «Reanalizar esta carpeta» o el análisis completo")
    acciones.registrar("lab.duplicados", "Buscar &duplicados", "edit-copy", "Ctrl+Shift+D", "Laboratorio", operacion="lectura",
                       al_disparar=lambda *_: (interfaz.pedir.emit("instrumento", {"nombre": "duplicados"}), laboratorio.buscarDuplicados(4)),
                       descripcion="Archivos de contenido idéntico (tamaño, 64 KiB, SHA-256), desde 4 KiB")
    acciones.registrar("lab.hardlinks", "Detectar &hardlinks", "link", "Ctrl+Shift+H", "Laboratorio", operacion="lectura",
                       al_disparar=lambda *_: (interfaz.pedir.emit("instrumento", {"nombre": "hardlinks"}), hardlinks.detectar()))
    acciones.registrar("lab.informe", "Informe de &auditoría", "text-markdown", "Ctrl+Shift+R", "Laboratorio", operacion="escritura",
                       al_disparar=lambda *_: (interfaz.pedir.emit("instrumento", {"nombre": "informes"}), laboratorio.generarInforme()),
                       descripcion="Tamaños, tipos, duplicados y enlaces de la carpeta, en Markdown, en la carpeta de reportes")
    acciones.registrar("lab.ocultos", "Incluir archivos &ocultos", "view-hidden", "Alt+.", "Laboratorio", marcable=True, marcada=True,
                       al_disparar=lambda marcada: laboratorio.fijarOcultos(bool(marcada)))
    # --- Operación (las escrituras en seis pasos)
    acciones.registrar("op.ejecutar", "&Aplicar la operación planificada…", "system-run", "Ctrl+Return", "Operación", habilitada=False,
                       al_disparar=pedir("ejecutar"), operacion="escritura",
                       descripcion="El paso 4: escribe lo planificado tras confirmar; luego verifica y deja el informe")
    acciones.registrar("op.deshacer", "&Deshacer la última operación", "edit-undo", StandardKey.Undo, "Operación", habilitada=False,
                       al_disparar=operacion.deshacer, operacion="eliminacion",
                       consecuencias=lambda: (f"Los {len(operacion._deshacer_pares)} archivo(s) renombrados o movidos por la última operación "
                                              "vuelven a su nombre y su carpeta de antes, solo los que tengan ese nombre libre."
                                              if operacion._deshacer_pares else
                                              f"Se borran las {len(operacion._deshacer)} carpeta(s) que creó la última operación, solo las "
                                              "que sigan vacías; las que ya tienen algo se dejan."),
                       descripcion="Borra las carpetas creadas (si siguen vacías) o devuelve a su nombre lo renombrado o movido")
    acciones.registrar("op.descartar", "Descartar el &plan", "edit-clear", None, "Operación", al_disparar=operacion.descartar)
    # --- Ver
    for i, (nombre, texto, icono) in enumerate(INSTRUMENTOS, start=1):
        acciones.registrar(f"ver.instr.{nombre}", texto, icono, f"Ctrl+{i}", "Ver › Instrumento", marcable=True,
                           al_disparar=lambda *_, n=nombre: interfaz.pedir.emit("instrumento", {"nombre": n}))
    acciones.registrar("ver.salida", "&Salida", "utilities-terminal", "F4", "Ver", marcable=True, al_disparar=lambda *_: interfaz.pedir.emit("salida", {}),
                       descripcion="La salida de cada operación y el registro")
    # --- Herramientas
    acciones.registrar("herr.proyectos", "&Árbol de la carpeta (estructura)", "view-list-tree", None, "Herramientas", operacion="lectura",
                       al_disparar=lambda *_: (interfaz.pedir.emit("instrumento", {"nombre": "informes", "ver": "estructura"}), arbol.ejecutar()))
    # --- Ayuda
    acciones.registrar("ayuda.manual", "&Manual de Filesystem Studio", "help-contents", StandardKey.HelpContents, "Ayuda",
                       al_disparar=lambda *_: app.escritorio.abrirConAplicacion(str(REPO / "studio" / "README.md")))

    acciones.definir_menus([
        ("&Archivo", ["archivo.abrir_carpeta", "archivo.subir", "archivo.inicio", "archivo.favorita", "|", "archivo.dolphin",
                      "archivo.terminal", "archivo.copiar", "|", "app.salir"]),
        ("&Laboratorio", ["lab.analizar", "lab.actualizar", "lab.duplicados", "lab.hardlinks", "|", "lab.informe", "|", "lab.ocultos"]),
        ("&Operación", ["op.ejecutar", "op.deshacer", "op.descartar"]),
        ("&Ver", [f"ver.instr.{n}" for n, _t, _i in INSTRUMENTOS]
                 + ["|", "ver.salida", "ventana.pantalla_completa"]),
        ("&Herramientas", ["ventana.paleta", "herr.proyectos"]),
        ("A&justes", ["app.ajustes"]),
        ("Ay&uda", ["ayuda.manual", "app.acerca"]),
    ])
    acciones.anadir_fuente(espacio.entradas_paleta)

    def estado():
        acciones.habilitar("op.ejecutar", operacion.puedeEjecutar)
        acciones.habilitar("op.deshacer", operacion.hayDeshacer and not tareas.activa)
        acciones.habilitar("op.descartar", operacion.paso > 0)
        acciones.habilitar("lab.analizar", not tareas.activa)
        acciones.habilitar("lab.actualizar", not tareas.activa)
        acciones.marcar("archivo.favorita", espacio.esFavorita)
    operacion.cambiada.connect(estado)
    tareas.cambiada.connect(estado)
    espacio.favoritasCambiadas.connect(estado)
    estado()

    piezas = dict(settings=settings, history=history, consola=consola, tareas=tareas, interfaz=interfaz, espacio=espacio,
                  arbol=arbol, hardlinks=hardlinks, reportes=reportes, laboratorio=laboratorio, operacion=operacion,
                  ajustes=ajustes, acciones=acciones)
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
