"""fs_app/controladores/arbol.py — la herramienta Árbol: las opciones (profundidad, formato, tamaños y fechas,
exclusiones), la vista previa (F5), guardar `estructura.<fmt>` en la carpeta (Ctrl+Intro), exportar a otro archivo y
el modo «Proyectos», que ejecuta `script_proyect_tree/main.sh` intacto con su salida en el panel inferior. Todo por
`tree_service` y `export_service`.
"""

from __future__ import annotations

import os

from gui_comun.qt import QObject, Property, Signal, Slot

from fs_app.services import export_service, tree_service


class Arbol(QObject):
    cambiado = Signal()
    textoCambiado = Signal()
    aviso = Signal(str, str)

    def __init__(self, espacio, settings, consola, tareas, parent=None):
        super().__init__(parent)
        self.espacio, self.settings, self.consola, self.tareas = espacio, settings, consola, tareas
        self._profundidad = settings.default_depth()
        self._formato = "txt"
        self._con_meta = True
        self._excluir_carpetas = ", ".join(settings.exclude_dirs())
        self._excluir_archivos = ", ".join(settings.exclude_files())
        self._texto = ""
        self._ultimo = ""
        self._target = "all"
        self._simular_backend = True

    def _get(nombre):
        return lambda self: getattr(self, nombre)

    def _set(nombre):
        def poner(self, v):
            if getattr(self, nombre) != v:
                setattr(self, nombre, v)
                self.cambiado.emit()
        return poner

    profundidad = Property(int, _get("_profundidad"), _set("_profundidad"), notify=cambiado)
    formato = Property(str, _get("_formato"), _set("_formato"), notify=cambiado)
    conMeta = Property(bool, _get("_con_meta"), _set("_con_meta"), notify=cambiado)
    excluirCarpetas = Property(str, _get("_excluir_carpetas"), _set("_excluir_carpetas"), notify=cambiado)
    excluirArchivos = Property(str, _get("_excluir_archivos"), _set("_excluir_archivos"), notify=cambiado)
    target = Property(str, _get("_target"), _set("_target"), notify=cambiado)
    simularBackend = Property(bool, _get("_simular_backend"), _set("_simular_backend"), notify=cambiado)
    del _get, _set

    @Property("QVariantList", constant=True)
    def formatos(self) -> list:
        return list(tree_service.FORMATS)

    @Property("QVariantList", constant=True)
    def targets(self) -> list:
        return list(tree_service.BACKEND_TARGETS)

    @Property(str, notify=textoCambiado)
    def texto(self) -> str:
        return self._texto

    @Property(str, notify=textoCambiado)
    def ultimoArchivo(self) -> str:
        return self._ultimo

    @Property(bool, notify=textoCambiado)
    def hayTexto(self) -> bool:
        return bool(self._texto)

    # ---------------------------------------------------------- generar
    @staticmethod
    def _lista(texto: str) -> list[str]:
        return [p.strip() for p in texto.split(",") if p.strip()]

    def _parametros(self) -> dict | None:
        carpeta = self.espacio.carpeta
        if not os.path.isdir(carpeta):
            self.aviso.emit("Selecciona una carpeta de trabajo válida.", "aviso")
            return None
        return dict(directory=carpeta, depth=self._profundidad, exclude_dirs=self._lista(self._excluir_carpetas),
                    exclude_files=self._lista(self._excluir_archivos), fmt=self._formato, with_meta=self._con_meta)

    def _generar(self, nombre: str, al_terminar) -> None:
        p = self._parametros()
        if p is None:
            return

        def listo(texto: str):
            self._texto = texto
            self.textoCambiado.emit()
            al_terminar(texto, p)

        self.tareas.funcion(nombre, tree_service.generate_tree, al_terminar=listo,
                            al_fallar=lambda e: self.aviso.emit(f"tree falló: {e}", "error"), **p)

    @Slot()
    def ejecutar(self) -> None:
        self._generar(f"Árbol de {self.espacio.nombreCarpeta}", lambda t, p: self.espacio.fijarContexto(f"{len(t.splitlines())} líneas · {p['fmt']}"))

    @Slot()
    def aplicar(self) -> None:
        """Genera y guarda `estructura.<fmt>` dentro de la carpeta de trabajo."""
        def listo(texto: str, p: dict):
            ruta = os.path.join(p["directory"], tree_service.output_filename(p["fmt"]))
            export_service.save_text(texto, ruta)
            self._guardado(ruta, p["fmt"], "Estructura generada")

        self._generar(f"Guardando el árbol de {self.espacio.nombreCarpeta}", listo)

    @Slot(str)
    def exportar(self, ruta: str) -> None:
        if not ruta:
            return

        def listo(texto: str, p: dict):
            export_service.save_text(texto, ruta)
            self._guardado(ruta, p["fmt"], "Exportado")

        self._generar(f"Exportando el árbol de {self.espacio.nombreCarpeta}", listo)

    def _guardado(self, ruta: str, fmt: str, que: str) -> None:
        self._ultimo = ruta
        self.textoCambiado.emit()
        self.espacio.registrar("Árbol", f"{que} ({fmt})", ruta)
        self.espacio.history.add_report("Árbol", ruta)
        self.aviso.emit(f"Guardado: {ruta}", "positivo")

    @Slot(result=str)
    def rutaSugerida(self) -> str:
        return os.path.join(self.settings.reports_dir(), tree_service.output_filename(self._formato))

    @Property("QVariantList", notify=cambiado)
    def filtrosExportar(self) -> list:
        return {"txt": ["Texto (*.txt)"], "md": ["Markdown (*.md)"], "json": ["JSON (*.json)"]}[self._formato]

    # ---------------------------------------------------------- backend
    @Slot()
    def actualizarProyectos(self) -> None:
        """El `main.sh` de script_proyect_tree con --target, --format, --depth y, si se pide, --dry-run."""
        argv, cwd = tree_service.backend_argv(target=self._target, fmt=self._formato, depth=self._profundidad,
                                              dry_run=self._simular_backend)

        def listo(codigo: int):
            if codigo == 0 and not self._simular_backend:
                self.espacio.registrar("Árbol", f"Estructuras de proyectos actualizadas (target {self._target})")
            self.espacio.fijarContexto(f"script_proyect_tree terminó con código {codigo}")

        self.tareas.proceso(f"script_proyect_tree --target {self._target}" + (" (simulación)" if self._simular_backend else ""),
                            argv, cwd=cwd, al_terminar=listo)
