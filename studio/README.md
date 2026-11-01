---
tipo: readme
estado: activo
---
# studio/ — Filesystem Studio, GUI PySide6 de las cinco herramientas de sistema de archivos de este repo
<!-- suite:inicio -->
**Suite `filesystem_studio`** · objetivo *sistema* · estado *activo* · python · interfaz gui

Aplicación de escritorio (PySide6) que reúne las herramientas de sistema de archivos: explorador, árbol de proyectos, estadísticas, creación de carpetas, hard links y reportes.

- Escribe en: archivos · simula por defecto: no
- Depende de: PySide6

Comandos:

```bash
main.py
main.py --smoke
```

<sub>Bloque generado desde `suite.yml` por `core/suites.py generar` (2026-10-04); no se edita a mano.</sub>
<!-- suite:fin -->

## Qué es

Aplicación de escritorio (PySide6 / Qt6) que reúne en siete páginas las cinco herramientas de sistema de archivos
de este repo (suites de primer nivel, junto a `studio/`, que encuentra por la raíz del repo), más un explorador, un tablero y un historial de reportes. No renombra ni limpia archivos: explora,
cuenta extensiones, genera árboles, crea carpetas en lote y detecta o crea hardlinks.

Qué escribe y dónde:

- **Reportes y exportaciones** (árboles, estadísticas, hardlinks): por defecto en `reports/` dentro de esta carpeta
  (preferencia «carpeta de reportes»); `reports/` no se versiona. Si la preferencia guardada apunta todavía a la
  carpeta de antes de la ola 4 (`scripts-linux/scripts_filesystem_studio/reports`), cámbiela en Preferencias.
- **Preferencias, historial de operaciones y reportes, y el diario de deshacer de Carpetas**: en `~/.config/`
  (QSettings), no en el repositorio.
- **Carpetas** y **hardlinks** en el directorio que se elija, solo al pulsar la acción correspondiente.

Simulación: la página **Carpetas** **no** simula por defecto (la casilla «Simulación (dry-run)» viene desmarcada);
«Vista previa» solo planifica. El modo «Proyectos» de **Árbol** sí trae marcada la simulación. **Hardlinks → Crear**
trabaja en dos fases: planificar (no toca nada) y aplicar.

## Uso

```bash
python3 studio/main.py               # desde filesystem-studio/: abre la aplicación
python3 studio/main.py --smoke        # construye la interfaz y sale (prueba de humo)
filesystem/tools/build_resources.sh   # opcional: compila resources/resources.qrc a resources_rc.py
```

La ventana sigue el diseño común de los studios (`core/py-common/gui_comun`, decisiones §2.11 de `core`): barra lateral
con la marca, plegable a solo iconos; tema claro, oscuro o el del sistema; la consola, oculta hasta que se pide, y un
aviso en la esquina cuando una tarea termina o falla.

| atajo | qué hace |
|---|---|
| Ctrl+K | paleta de comandos: escribir el nombre de una página o una acción y pulsar Intro |
| Ctrl+1 … Ctrl+9 | ir a la página de ese número de la barra lateral |
| Ctrl+J | mostrar u ocultar la consola (también el botón «Consola» de la barra de estado) |
| Ctrl+B | plegar o desplegar la barra lateral |
| Ctrl+Mayús+L | pasar de tema claro a oscuro y al revés |
| Ctrl+, | preferencias |

No hay más opciones de línea de órdenes; todo se configura en Archivo → Preferencias.

| página | backend que lanza o porta | qué hace |
|---|---|---|
| Dashboard | — | operaciones recientes, favoritas, últimos reportes, espacio en disco, accesos directos |
| Explorador | — | navegación, propiedades, copiar rutas, abrir con el gestor de archivos, «Usar en…» (envía la carpeta a otra página) |
| Árbol | `../script_proyect_tree` | vista previa y exportación txt, md o json con `tree`; el modo «Proyectos» ejecuta su `../script_proyect_tree/main.sh` |
| Estadísticas | `../script_count_files_by_extension` | escaneo recursivo, tabla ordenable y filtrable, gráfico de pastel (QtCharts), exportación CSV, Markdown o Excel |
| Carpetas | `../script_create_folders_batch` | lista manual o importada (TXT, CSV, Markdown), vista previa, simulación, deshacer |
| Hardlinks | `../script_hardlinks-detector` y `../script_hardlinks-creator` | pestañas Detectar, Crear y Reportes; la creación usa el enlace atómico del creador |
| Reportes | — | historial de todo lo generado; abre el archivo o su carpeta |

La **Consola** es un panel inferior acoplable (Ver → Consola): muestra el comando, la salida de los procesos,
el progreso y un botón Cancelar.

Preferencias (Archivo → Preferencias): rutas favoritas (por defecto, la raíz del espacio de trabajo), exclusiones
comunes a todas las páginas, profundidad (6), formato de exportación (csv), idioma, tema (oscuro, claro o sistema),
tamaño de iconos, hilos, carpeta de reportes y carpeta temporal.

Requisitos: Python 3.10 o superior, `PySide6>=6.5` (QtCharts viene en PySide6-Addons), `openpyxl` solo para exportar a
Excel (`../requirements.txt`), el binario `tree` para la página Árbol, `xdg-open` para abrir archivos y carpetas, y
`pyside6-rcc` solo si se compilan los recursos.

## Estructura

| archivo | qué hace |
|---|---|
| `main.py` | crea la QApplication, aplica el tema guardado y abre la ventana; `--smoke` |
| `fs_app/main_window.py` | carga `fs_app/ui/mainwindow.ui`, arma la barra lateral con las siete páginas, acopla la Consola y guarda los workers vivos |
| `fs_app/context.py` | contexto que reciben los controllers: preferencias, historial, consola, workers, navegación |
| `fs_app/ui/*.ui` | vistas de Qt Designer, cargadas en tiempo de ejecución con QUiLoader |
| `fs_app/controllers/dashboard_controller.py` | página Dashboard → `history_service`, `settings_service` |
| `fs_app/controllers/explorer_controller.py` | página Explorador (propiedades en `fs_app/dialogs/properties_dialog.py`) |
| `fs_app/controllers/tree_controller.py` | página Árbol → `tree_service` |
| `fs_app/controllers/stats_controller.py` | página Estadísticas → `scanner_service`, `export_service` |
| `fs_app/controllers/folders_controller.py` | página Carpetas → `folder_service`, diario de deshacer en `history_service` |
| `fs_app/controllers/hardlinks_controller.py` | página Hardlinks → `hardlink_service`, `export_service` |
| `fs_app/controllers/reports_controller.py` | página Reportes → `history_service` |
| `fs_app/controllers/base.py` | base común de los controllers (diálogos de archivo, listas separadas por comas) |
| `fs_app/services/tree_service.py` | construye la orden de `tree` y la del `main.sh` de `script_proyect_tree` |
| `fs_app/services/scanner_service.py` | conteo de extensiones (port de `script_count_files_by_extension`) |
| `fs_app/services/folder_service.py` | creación de carpetas (port de `script_create_folders_batch`) e importación TXT/CSV/Markdown; deshacer con `rmdir` solo de carpetas vacías |
| `fs_app/services/hardlink_service.py` | detección nativa, plan y aplicación; importa `../script_hardlinks-creator/lib/`; reporte Markdown |
| `fs_app/services/export_service.py` | guardado en texto, JSON, CSV, Markdown, HTML, PDF y Excel |
| `fs_app/services/settings_service.py` | QSettings tipado y exclusiones por defecto, sobre `core/py-common/gui_comun/ajustes.py` |
| `core/py-common/gui_comun/history_service.py` | historial de operaciones y reportes, diario de deshacer |
| `fs_app/models/extension_model.py` | modelo de tabla de extensiones |
| `core/py-common/gui_comun/workers/function_worker.py`, `core/py-common/gui_comun/workers/process_worker.py` | QThread para funciones y procesos, con progreso y cancelación |
| `core/py-common/gui_comun/widgets/console_dock.py` | la Consola |
| `fs_app/dialogs/preferences_dialog.py` | Preferencias |
| `studio/fs_app/utils/` | rutas (`fs_app/utils/paths.py`: los backends por la raíz del repo, `DOCS_ROOT` por `gui_comun.rutas`), iconos, tema (acento verde) y cargador de `.ui` (fachadas de `gui_comun`) |
| `core/py-common/gui_comun/format.py` | formato de fechas, tamaños y duraciones |
| `resources/` | iconos SVG (se repintan con el tema) y `resources/resources.qrc`; el tema lo genera `gui_comun.diseno` |
| `tools/build_resources.sh` | compila el `.qrc` (opcional: sin él los SVG se leen del disco) |
| backends | las cinco herramientas de terminal son suites de primer nivel de este repo (`../script_*`), cada una con su README; las localiza `fs_app/utils/paths.py` |

Backends: `script_count_files_by_extension` ·
`script_create_folders_batch` ·
`script_hardlinks-creator` ·
`script_hardlinks-detector` ·
`script_proyect_tree`.

## Límite honesto

- **La regla de la UI se cumple a medias.** Las escrituras pasan por `studio/fs_app/services/` y las operaciones largas por
  workers con progreso y cancelación, pero varios controllers abren archivos y carpetas con `xdg-open`, consultan el
  disco (existencia de rutas, espacio libre con `shutil.disk_usage`) y el reporte de auditoría de la página Hardlinks se
  genera y se guarda en el hilo de la interfaz (ver `../estado.md` §Por hacer).
- **La preferencia «hilos» se guarda y nada la usa** (ver `../estado.md` §Por hacer).
- **Carpetas crea de verdad por defecto**: marque «Simulación (dry-run)» antes de «Crear carpetas» si solo quiere ver el
  resultado. Deshacer borra solo las carpetas vacías de la última creación.
- **El modo «Proyectos» de Árbol** ofrece los grupos del backend (`all`, `pub`, `scripts`, `campustex`, `website`,
  `extra`); `pub` y `campustex` hoy no encuentran nada (ver `../script_proyect_tree/README.md`).
- **No es la fuente de verdad de sus backends**: importa `../script_hardlinks-creator/lib/`, ejecuta
  `../script_proyect_tree/main.sh` y porta el resto a `studio/fs_app/services/`; un cambio de comportamiento se hace en los dos sitios
  (`../docs/decisiones.md` §1).
- **Las traducciones no existen**: el selector de idioma guarda la preferencia y la interfaz es en español.
- **La prueba automática solo abre la ventana** (`tests/run.sh -k studio`, sin pantalla) y comprueba que los
  backends existen; el resto es usar la aplicación. Solo probada en
  Linux (depende de `xdg-open`).
