"""
controllers/dashboard_controller.py — Página inicial «Dashboard».

Contenido dinámico (se reconstruye al entrar a la página), por eso se
construye en código y no en .ui: cifras (espacio, operaciones, reportes),
mosaicos de las herramientas y las listas de actividad, favoritas y reportes,
con las piezas comunes de gui_comun.widgets.tarjetas.
"""

import shutil
import subprocess

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QHBoxLayout, QListWidgetItem, QVBoxLayout, QWidget

from fs_app.controllers.base import PageController
from fs_app.utils.icons import get_icon
from gui_comun.format import format_size
from gui_comun.widgets.tarjetas import (Cifra, ListaConVacio, Mosaico, Tarjeta, encabezado, pagina_desplazable,
                                        rejilla_pareja, seccion)

# (título, para qué sirve, icono, página)
_HERRAMIENTAS = [
    ("Árbol de directorios", "Dibuja la estructura de una carpeta y la exporta", "tree", "tree"),
    ("Extensiones", "Cuenta archivos y espacio por tipo, con gráfico", "stats", "stats"),
    ("Carpetas en lote", "Crea muchas carpetas desde una lista, con vista previa", "folders", "folders"),
    ("Hardlinks", "Detecta enlaces duros o créalos sin duplicar espacio", "links", "hardlinks"),
    ("Explorador", "Navega una carpeta y envíala a otra herramienta", "explorer", "explorer"),
    ("Reportes", "Abre los informes que generaron las herramientas", "reports", "reports"),
]


class DashboardController(PageController):
    def __init__(self, ctx):
        super().__init__(ctx)
        contenido = QWidget()
        root = QVBoxLayout(contenido)
        root.setSpacing(14)
        root.addWidget(encabezado("Inicio", "Árboles, extensiones, carpetas en lote y hardlinks, en un solo lugar."))

        # ------------------------------------------------------------ cifras
        cifras = QHBoxLayout()
        cifras.setSpacing(12)
        self.cifra_disco = Cifra("Espacio usado", detalle="Partición de la primera carpeta favorita", barra=True)
        self.cifra_ops = Cifra("Operaciones recientes", detalle="Lo último que hicieron las herramientas")
        self.cifra_reportes = Cifra("Reportes guardados", detalle="Informes en Markdown, HTML o PDF")
        for c in (self.cifra_disco, self.cifra_ops, self.cifra_reportes):
            cifras.addWidget(c, 1)
        root.addLayout(cifras)

        # ------------------------------------------------------ herramientas
        root.addSpacing(4)
        root.addWidget(seccion("Herramientas"))
        rejilla = rejilla_pareja(3)
        for i, (titulo, descripcion, icono, page_id) in enumerate(_HERRAMIENTAS):
            rejilla.addWidget(Mosaico(get_icon(icono), titulo, descripcion,
                                      lambda p=page_id: self.ctx.navigate(p)), i // 3, i % 3)
        root.addLayout(rejilla)

        # ------------------------------------------- actividad, favoritas, reportes
        root.addSpacing(4)
        fila = QHBoxLayout()
        fila.setSpacing(12)
        self.ops = ListaConVacio("Todavía no hay operaciones.\nLo que hagan las herramientas aparecerá aquí.")
        self.favs = ListaConVacio("Sin carpetas favoritas.\nSe añaden en Preferencias (Ctrl+,).")
        self.favs.lista.itemActivated.connect(self._open_favorite)
        self.favs.lista.itemDoubleClicked.connect(self._open_favorite)
        self.reports = ListaConVacio("Sin reportes todavía.\nCada herramienta puede guardar uno.")
        self.reports.lista.itemActivated.connect(self._open_report)
        self.reports.lista.itemDoubleClicked.connect(self._open_report)
        for titulo, lista in (("Actividad reciente", self.ops), ("Carpetas favoritas · doble clic para explorar", self.favs),
                              ("Últimos reportes · doble clic para abrir", self.reports)):
            tarjeta = Tarjeta(titulo)
            tarjeta.setMinimumHeight(220)
            tarjeta.cuerpo.addWidget(lista, 1)
            fila.addWidget(tarjeta, 1)
        root.addLayout(fila, 1)

        # alias de los nombres anteriores (otros módulos y pruebas leen estas listas)
        self.list_ops, self.list_favs, self.list_reports = self.ops.lista, self.favs.lista, self.reports.lista
        self.widget = pagina_desplazable(contenido)
        self.refresh()

    # ------------------------------------------------------------- refresh
    def refresh(self) -> None:
        self.list_ops.clear()
        for op in self.ctx.history.recent_operations(12):
            item = QListWidgetItem(f"{op['description']}\n{op['when']} · {op['module']}")
            self.list_ops.addItem(item)
        self.ops.actualizar()
        self.cifra_ops.poner(str(self.list_ops.count()))

        self.list_favs.clear()
        for path in self.ctx.settings.favorite_paths():
            item = QListWidgetItem(get_icon("folders"), path)
            item.setData(Qt.UserRole, path)
            self.list_favs.addItem(item)
        self.favs.actualizar()

        self.list_reports.clear()
        reportes = self.ctx.history.reports()
        for report in reportes[:12]:
            item = QListWidgetItem(get_icon("reports"), f"{report['path'].split('/')[-1]}\n{report['when']} · {report['module']}")
            item.setToolTip(report["path"])
            item.setData(Qt.UserRole, report["path"])
            self.list_reports.addItem(item)
        self.reports.actualizar()
        self.cifra_reportes.poner(str(len(reportes)))

        try:
            usage = shutil.disk_usage(
                self.ctx.settings.favorite_paths()[0]
                if self.ctx.settings.favorite_paths() else "/")
            percent = int(usage.used * 100 / usage.total)
            self.cifra_disco.poner(f"{percent} %", f"{format_size(usage.used)} de {format_size(usage.total)} · "
                                   f"{format_size(usage.free)} libres", percent)
        except OSError:
            self.cifra_disco.poner("—", "No disponible")

    # ------------------------------------------------------------- private
    def _open_favorite(self, item: QListWidgetItem) -> None:
        path = item.data(Qt.UserRole)
        if path:
            self.ctx.send_path("explorer", path)

    def _open_report(self, item: QListWidgetItem) -> None:
        path = item.data(Qt.UserRole)
        if path:
            subprocess.Popen(["xdg-open", path])
