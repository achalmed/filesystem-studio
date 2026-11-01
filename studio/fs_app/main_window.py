"""
fs_app/main_window.py — Ventana principal de Filesystem Studio.

Carga fs_app/ui/mainwindow.ui (Qt Designer), construye la barra lateral de
navegación por funcionalidades, apila las páginas y acopla la Consola.
Mantiene vivo el registro de workers activos (evita que el recolector
destruya un QThread en ejecución).
"""

from PySide6.QtCore import QSize, Qt
from PySide6.QtWidgets import QApplication, QListWidgetItem, QMessageBox

from fs_app.context import AppContext
from fs_app.controllers.dashboard_controller import DashboardController
from fs_app.controllers.explorer_controller import ExplorerController
from fs_app.controllers.folders_controller import FoldersController
from fs_app.controllers.hardlinks_controller import HardlinksController
from fs_app.controllers.reports_controller import ReportsController
from fs_app.controllers.stats_controller import StatsController
from fs_app.controllers.tree_controller import TreeController
from fs_app.dialogs.preferences_dialog import PreferencesDialog
from gui_comun.history_service import HistoryService
from fs_app.services.settings_service import SettingsService
from fs_app.utils.icons import get_icon, svg_icono
from fs_app.utils.theming import apply_theme
from fs_app.utils.ui_loader import load_ui
from gui_comun.theming import disenador_de
from gui_comun.widgets.console_dock import ConsoleDock
from gui_comun.widgets.marco import montar_studio

# Botones que llevan la acción principal de su página: van con el color del acento
_PRIMARIOS = {"tree": ("btnPreview",), "stats": ("btnScan",), "folders": ("btnCreate",),
              "hardlinks": ("btnDetect", "btnApply")}

APP_VERSION = "1.0.0"


class MainWindow:
    """Envoltorio sobre el QMainWindow definido en mainwindow.ui."""

    def __init__(self, settings: SettingsService):
        self.settings = settings
        self.history = HistoryService()
        self.ui = load_ui("mainwindow.ui")
        self.ui.setWindowIcon(get_icon("app"))

        # Consola acoplada abajo (transversal a todas las páginas)
        self.console = ConsoleDock(self.ui)
        self.ui.addDockWidget(Qt.BottomDockWidgetArea, self.console)

        self._workers: list = []
        self.context = AppContext(self.settings, self.history, self)

        # ------------------------------------------------ páginas y sidebar
        self.controllers: dict[str, object] = {}
        self._page_order: list[str] = []
        pages = [
            ("dashboard", "Inicio", "dashboard", DashboardController),
            ("explorer", "Explorador", "explorer", ExplorerController),
            ("tree", "Árbol", "tree", TreeController),
            ("stats", "Estadísticas", "stats", StatsController),
            ("folders", "Carpetas", "folders", FoldersController),
            ("hardlinks", "Hardlinks", "links", HardlinksController),
            ("reports", "Reportes", "reports", ReportsController),
        ]

        icon_size = self.settings.icon_size()
        self.ui.sidebar.setIconSize(QSize(icon_size, icon_size))
        for page_id, label, icon_name, controller_cls in pages:
            controller = controller_cls(self.context)
            self.controllers[page_id] = controller
            self._page_order.append(page_id)
            self.ui.stack.addWidget(controller.widget)
            item = QListWidgetItem(get_icon(icon_name), label)
            item.setSizeHint(QSize(0, 44))
            self.ui.sidebar.addItem(item)

        self.ui.sidebar.currentRowChanged.connect(self._on_page_changed)
        self.ui.sidebar.setCurrentRow(0)

        # ------------------------------------------- marco común (gui_comun)
        self._montar_marco()

        # ------------------------------------------------------------ menús
        self.ui.actionSalir.triggered.connect(self.ui.close)
        self.ui.actionPreferencias.triggered.connect(self._open_preferences)
        self.ui.actionConsola.toggled.connect(self.console.setVisible)
        self.console.visibilityChanged.connect(
            self.ui.actionConsola.setChecked)
        self.ui.actionAcercaDe.triggered.connect(self._about)

        self.ui.statusbar.showMessage("Listo", 3000)

    # ---------------------------------------------------------------- API
    def show(self) -> None:
        self.ui.show()

    def navigate(self, page_id: str) -> None:
        if page_id in self._page_order:
            self.ui.sidebar.setCurrentRow(self._page_order.index(page_id))

    def send_path(self, page_id: str, path: str) -> None:
        """Navega a una página y le entrega una ruta como objetivo."""
        self.navigate(page_id)
        controller = self.controllers.get(page_id)
        if controller and hasattr(controller, "set_target_path"):
            controller.set_target_path(path)

    def run_function_worker(self, worker, task_name: str) -> None:
        self.console.attach_function_worker(worker, task_name)
        self._track(worker)
        worker.start()

    def run_process_worker(self, worker, task_name: str) -> None:
        self.console.attach_process_worker(worker, task_name)
        self._track(worker)
        worker.start()

    def _track(self, worker) -> None:
        self._workers.append(worker)
        worker.finished.connect(lambda: self._untrack(worker))

    def _untrack(self, worker) -> None:
        if worker in self._workers:
            self._workers.remove(worker)

    # ------------------------------------------------------------- private
    def _montar_marco(self) -> None:
        """Barra lateral con marca, paleta (Ctrl+K), avisos y consola plegada hasta que se pida (gui_comun)."""
        app = QApplication.instance()
        disenador = disenador_de(app) or apply_theme(app, self.settings.theme())
        self.marco = montar_studio(
            self, nombre="Filesystem Studio", subtitulo="Archivos y carpetas", logo_svg=svg_icono("explorer"),
            disenador=disenador, primarios=_PRIMARIOS, peligro=("btnUndo",),
            herramientas={"tree": "Generar un árbol de directorios", "stats": "Analizar extensiones de una carpeta",
                          "folders": "Crear carpetas en lote", "hardlinks": "Detectar o crear hardlinks",
                          "explorer": "Explorar una carpeta", "reports": "Ver los reportes guardados"})

    def _on_page_changed(self, row: int) -> None:
        self.ui.stack.setCurrentIndex(row)
        page_id = self._page_order[row]
        controller = self.controllers.get(page_id)
        if controller and hasattr(controller, "refresh"):
            controller.refresh()

    def _open_preferences(self) -> None:
        dialog = PreferencesDialog(self.settings, parent=self.ui)
        if dialog.exec():
            self.console.log("ok", "Preferencias guardadas.")
            self.marco.avisar("Preferencias guardadas", "", "ok")

    def _about(self) -> None:
        QMessageBox.about(
            self.ui, "Acerca de Filesystem Studio",
            f"<b>Filesystem Studio</b> v{APP_VERSION}<br><br>"
            "Suite unificada de gestión del sistema de archivos:<br>"
            "árboles de directorios, estadísticas por extensión, creación "
            "masiva de carpetas y hardlinks.<br><br>"
            "Los scripts originales son suites de <code>filesystem-studio</code> y siguen "
            "siendo utilizables desde la línea de comandos.<br><br>"
            "Autor: Edison Achalma (@achalmed)")
