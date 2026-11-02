---
tipo: readme
estado: activo
---
# studio/ — Filesystem Studio, la aplicación de escritorio (QML + Kirigami sobre `gui-comun` 2.x)

<!-- suite:inicio -->
**Suite `filesystem_studio`** · objetivo *sistema* · estado *activo* · python · interfaz gui

Aplicación de escritorio (QML + Kirigami sobre gui-comun) con una carpeta de trabajo y siete herramientas: explorar, árbol, extensiones, carpetas en lote, detectar y crear hardlinks, reportes.

- Escribe en: archivos · simula por defecto: no
- Depende de: python3-pyside6 (sistema), qml6-module-org-kde-kirigami, tree

Comandos:

```bash
main.py
main.py --smoke
```

<sub>Bloque generado desde `suite.yml` por `core/suites.py generar` (2026-11-01); no se edita a mano.</sub>
<!-- suite:fin -->

## Qué es

Un espacio de trabajo al estilo de Dolphin o Kate: **una carpeta de trabajo** (la de la barra de herramientas) y
**siete herramientas** sobre ella, que se eligen en el panel de navegación (Ctrl+1 … Ctrl+7): Explorar, Árbol,
Extensiones, Carpetas en lote, Detectar hardlinks, Crear hardlinks y Reportes. Cada una muestra su resultado en el
centro (un árbol, una tabla o el texto generado), sus opciones y lo seleccionado en el panel de detalles, y su salida
en el panel inferior. Diseño en `../docs/rediseno.md` (2026-11-02), el aprobado para la familia con el piloto Git
Studio (`~/Documents/gui-comun/docs/arquitectura-qml-kirigami.md`). Sin nombre ni logotipo dentro de la ventana; sin
colores propios: el esquema, las fuentes y los iconos son los del escritorio.

![Filesystem Studio en Lliphi Oscuro](../docs/figuras/filesystem-studio-oscuro.png)

| región | qué hay |
|---|---|
| menú | Archivo · Editar · Ver · Herramienta · Ajustes · Ayuda: todas las órdenes con sus atajos |
| barra | Ejecutar (F5: lo que la herramienta activa lee o planifica) · Aplicar (Ctrl+Intro: lo que escribe, tras confirmar con el recuento) · Exportar… (Ctrl+E) · la carpeta de trabajo (Intro, Elegir…, Subir) · filtro (Ctrl+F) · paneles (F9 · F11 · F4) |
| navegación (F9) | las siete herramientas y las carpetas favoritas (un clic cambia la carpeta de trabajo; Ctrl+D añade o quita la actual) |
| centro | Explorar: árbol perezoso de la carpeta (Nombre, Tamaño, Tipo, Modificado; Alt+. muestra ocultos) · Árbol: el documento de `tree` · Extensiones: tabla ordenable y filtrable · Carpetas: el plan (se creará · ya existe · rechazada) · Detectar: conjuntos por inodo · Crear: grupos por SHA-256 con fuente, ya enlazados y candidatos · Reportes: todo lo generado |
| detalles (F11) | Opciones de la herramienta (profundidad, formato, exclusiones, mínimo de enlaces, nombre exacto, simulación…) · Selección (propiedades del archivo, la extensión, el conjunto, el reporte y su contenido) · Distribución (las diez extensiones más frecuentes) · Proyectos (el backend `script_proyect_tree`) |
| panel inferior (F4) | Salida (las órdenes y lo que escribe cada herramienta, íntegro) · Registro · Actividad (el historial persistente de operaciones) |
| barra de estado | carpeta · elementos · espacio libre de la partición · tarea en curso con progreso y cancelar · el resumen de la herramienta |
| paleta (Ctrl+Alt+I · Ctrl+K) | cualquier orden, «Ir a <herramienta>» o «Carpeta favorita: <nombre>» |

Regla de todo lo que escribe: **F5 simula y muestra el plan; Ctrl+Intro aplica tras un diálogo con el recuento**;
las casillas «Simulación» de Carpetas y de Crear hardlinks hacen que Aplicar también solo simule. Carpetas conserva
«Deshacer la última creación» (Ctrl+Z; solo las carpetas que siguen vacías). La creación de hardlinks usa el enlace
atómico de `../script_hardlinks-creator/lib/` (intacto: lo usa el hub para el tema de los 12 sitios).

Qué escribe y dónde: los árboles (`estructura.<fmt>`) en la carpeta de trabajo (Aplicar) o donde se elija
(Exportar…); las exportaciones y los reportes en la carpeta de reportes (por omisión `reports/`, ignorada por git);
las preferencias, el historial y el diario de deshacer en `~/.config/` (QSettings, las mismas claves que 1.x);
carpetas y hardlinks, en la carpeta de trabajo y solo al aplicar.

## Uso

```bash
/usr/bin/python3 studio/main.py            # desde ~/Documents/filesystem-studio; --smoke la abre y la cierra
./install.sh                               # el acceso directo en el menú de aplicaciones (-n simula; --quitar)
tests/run.sh                               # pruebas (sin pantalla, carpetas temporales)
/usr/bin/python3 studio/capturar.py salida.png --herramienta detectar --carpeta ~/Documents/web   # una captura con datos reales
```

Requisitos: el Python y el Qt del sistema (Kubuntu 26.04): `python3-pyside6.qtquick`, `python3-pyside6.qtquickcontrols2`,
`qml6-module-org-kde-kirigami`, `qml6-module-org-kde-kirigamiaddons-formcard`, `qml6-module-org-kde-desktop`,
`qml6-module-org-kde-syntaxhighlighting`, `qml6-module-qtquick-dialogs`; `gui-comun` 2.1 (en `~/Documents/gui-comun` o
por pip); el binario `tree` para Árbol; `xdg-open`; `python3-openpyxl` solo para exportar Extensiones a Excel. El
PySide6 de pip no carga Kirigami.

## Estructura

| carpeta / archivo | qué es |
|---|---|
| `main.py` | entrada, sin lógica; `/usr/bin/python3` |
| `capturar.py` | una captura real para la documentación (esquema, carpeta, herramienta, paleta) sin tocar las preferencias |
| `fs_app/aplicacion.py` | arma la aplicación: servicios, controladores, el registro de acciones (menú, barra, atajos, paleta; Ejecutar y Aplicar cambian con la herramienta) y carga `fs_app/qml/Main.qml` |
| `fs_app/controladores/` | `espacio` (carpeta de trabajo, herramienta activa, favoritas, actividad, resumen), `explorador`, `arbol`, `extensiones`, `carpetas`, `hardlinks` (detectar y crear), `reportes`, `ajustes`: los QObject que QML ve como `studio.<nombre>` |
| `fs_app/modelos/carpeta.py` | el explorador: un `ModeloArbol` perezoso (`os.scandir`, tipo e icono por `QMimeDatabase`), sin QtWidgets |
| `fs_app/services/` | la lógica, sin Qt salvo `export_service` (QtGui): árbol (`tree`), escaneo de extensiones, carpetas, hardlinks (importa `../script_hardlinks-creator/lib/`), exportación, preferencias, y `info_service` (listar, propiedades, espacio) |
| `fs_app/qml/Main.qml` · `componentes/` | la ventana (`GuiComun.VentanaStudio`) y sus ranuras; las opciones y la selección de cada herramienta, la vista de texto, la actividad, el diálogo de ajustes |
| `fs_app/recursos/marca.svg` | el icono del lanzador (lo único con el acento del studio) |
| `fs_app/utils/paths.py` | rutas canónicas: los backends por la raíz del repo, `DOCS_ROOT` por `gui_comun.rutas` |
| `reports/` | reportes y exportaciones por omisión (ignorado por git) |

Backends (suites de primer nivel de este repo, cada una con su README): `../script_proyect_tree` ·
`../script_count_files_by_extension` · `../script_create_folders_batch` · `../script_hardlinks-creator` ·
`../script_hardlinks-detector`.

## Límite honesto

- **La GUI porta, no envuelve** (`../docs/decisiones.md` §1), salvo la creación de hardlinks (importa el `lib/` del
  creador) y el modo Proyectos de Árbol (ejecuta `../script_proyect_tree/main.sh`): un cambio de comportamiento se
  hace en la herramienta y en el servicio que la porta.
- **Exportar a Excel** necesita `openpyxl` en el Python del sistema (`apt install python3-openpyxl`); sin él, el
  mensaje lo dice y CSV y Markdown siguen disponibles.
- **El modo Proyectos** ofrece los grupos del backend (`all`, `pub`, `scripts`, `campustex`, `website`, `extra`);
  `pub` y `campustex` hoy no encuentran nada (`../script_proyect_tree/README.md`).
- **El árbol no se ordena por cabecera** (la tabla sí): `ArbolDatos` lo hará cuando un studio lo pida.
- **Las traducciones no existen**: la interfaz es en español; las de Qt y Kirigami se cargan del sistema.
- Solo probado en Linux (Kubuntu 26.04, Plasma 6.6, Wayland; depende de `xdg-open` y `konsole`).
