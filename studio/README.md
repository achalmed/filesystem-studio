---
tipo: readme
estado: activo
---
# studio/ — Filesystem Studio, la aplicación de escritorio (QML + Kirigami sobre `gui-comun` 3.x)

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

Un **laboratorio de sistemas de archivos** (reingeniería del 2026-11-02, `../docs/reingenieria.md`): una carpeta de
análisis y siete instrumentos para ver cómo se reparte su espacio, qué tipos la llenan, qué está duplicado, qué está
enlazado, en qué se diferencia de otra, y para escribir en ella con seis pasos visibles y verificados. No es un
explorador al estilo de Dolphin (para eso está Dolphin, a un clic desde cualquier archivo). Sin nombre ni logotipo
dentro de la ventana; sin colores propios: el esquema, las fuentes y los iconos son los del escritorio (los de las
categorías de archivo se derivan del acento del tema).

![El Mapa en Lliphi Oscuro](../docs/figuras/filesystem-studio-mapa-oscuro.png)

| región | qué hay |
|---|---|
| menú | Archivo · Laboratorio · Operación · Ver · Herramientas · Ajustes · Ayuda |
| cabecera | la carpeta de análisis (menú: elegir con el diálogo de KDE, superior, personal, favoritas, Dolphin) · Analizar (F5) · Actualizar lo que cambió (Mayús+F5) · los instrumentos (Ctrl+1…7) · la salida (F4); debajo, las cifras: ocupado, archivos, carpetas, compartido por hardlinks, en duplicados, enlaces rotos, sin permiso |
| **Mapa** (Ctrl+1) | el árbol de carpetas con tamaño y porcentaje (ordenable por cabecera) · el mapa del espacio en rectángulos (treemap de dos niveles) o en **anillos** (sunburst de cuatro niveles): carpetas y archivos con su parte, coloreados por categoría; clic entra, migas y Alt+↑ suben; «Reanalizar esta carpeta» · la leyenda · el inspector: la carpeta, lo que contiene de mayor a menor con su barra, Mostrar en Dolphin y el menú de cada elemento |
| Extensiones (Ctrl+2) | las doce que más ocupan en barras · las categorías con su parte · la tabla de todas (archivos y bytes) · Exportar (CSV, Markdown, Excel) |
| Duplicados (Ctrl+3) | por contenido (tamaño → primeros 64 KiB → SHA-256), desde N KiB; grupos con su desperdicio; los nombres de un mismo inodo cuentan como una copia; «Unir el grupo» o «Unir todos» con hardlinks, o **«Quitar las copias»** a la papelera (pasan a Operaciones) |
| Enlaces (Ctrl+4) | los conjuntos de hardlinks (inodo, nombres, tamaño, ahorro; reporte de auditoría; exportar CSV/JSON) y los enlaces simbólicos (destino, roto, fuera de la carpeta) |
| Comparar (Ctrl+5) | la carpeta de análisis (A) y otra (B) lado a lado: solo en A, solo en B, distinto, igual, mismo inodo; por tamaño y fecha o por contenido; filtros con recuento |
| Operaciones (Ctrl+6) | crear carpetas en lote (con importar una lista y deshacer), enlazar con hardlinks las copias de un nombre (la herramienta del tema de los sitios), unir duplicados o quitarlos a la papelera, **renombrar en lote** (expresión regular y numeración) y **mover en lote** (los dos se deshacen); en seis pasos: Plan · Afectados · Conflictos · Ejecutar (Ctrl+Intro, confirmado) · Verificar (en el disco, aparte del éxito) · Informe (Markdown en la carpeta de reportes) |
| Informes (Ctrl+7) | el informe de auditoría de la carpeta (tamaños, tipos, duplicados, enlaces) · el **árbol de la carpeta** (también Herramientas › Árbol de la carpeta): profundidad, formato (txt, md, json), tamaños y fechas, exclusiones; vista previa, guardar `estructura.<formato>` en la carpeta, exportar, y el modo Proyectos (`script_proyect_tree` por grupo, en simulación por omisión) · los reportes anteriores (abrir, Dolphin, quitar de la lista) |
| salida (F4) | Salida · Registro de cada operación |
| paleta (Ctrl+Alt+I · Ctrl+K) | cualquier orden o «Carpeta favorita: <nombre>» |

| Duplicados (Lliphi Claro) | Operación en seis pasos: los conflictos (Lliphi Oscuro) |
|---|---|
| ![Duplicados](../docs/figuras/filesystem-studio-duplicados-claro.png) | ![Operación](../docs/figuras/filesystem-studio-operacion-oscuro.png) |

Reglas: **F5 solo lee** (analiza); **nada se escribe antes del paso 4**, que se confirma con lo que se va a escribir y
lo que se omite; la verificación se hace en el disco, aparte de lo que dijo la ejecución; cada operación deja su
informe. El análisis cuenta cada inodo una vez (como `du`), no sigue enlaces simbólicos y no excluye nada. Los
hardlinks se crean con el enlace atómico de `../script_hardlinks-creator/lib/` (intacto: lo usa el hub para el tema de
los 12 sitios).

Qué escribe y dónde: carpetas y hardlinks, en la carpeta de análisis y solo en el paso 4; los informes y las
exportaciones, en la carpeta de reportes (por omisión `reports/`, ignorada por git); `estructura.txt`, en la carpeta;
las preferencias y el historial, en `~/.config/` (QSettings, las mismas claves que 1.x).

## Uso

```bash
/usr/bin/python3 studio/main.py            # desde ~/Documents/filesystem-studio; --smoke la abre y la cierra
./install.sh                               # el acceso directo en el menú de aplicaciones (-n simula; --quitar)
tests/run.sh                               # pruebas (sin pantalla, carpetas temporales)
/usr/bin/python3 studio/capturar.py salida.png --muestra --instrumento mapa   # una captura con la carpeta de muestra (HOME temporal)
```

Requisitos: el Python y el Qt del sistema (Kubuntu 26.04): `python3-pyside6.qtquick`, `python3-pyside6.qtquickcontrols2`,
`qml6-module-org-kde-kirigami`, `qml6-module-org-kde-kirigamiaddons-formcard`, `qml6-module-org-kde-desktop`,
`qml6-module-org-kde-syntaxhighlighting`, `qml6-module-org-kde-quickcharts`, `qml6-module-qtquick-dialogs`,
`python3-pyside6.qtwidgets` (la `QApplication` del diálogo de archivos de KDE); `gui-comun` 3.x (en `~/Documents/gui-comun`
o por pip); el binario `tree` para la estructura; `dolphin` o `xdg-open`; `python3-openpyxl` solo para exportar a Excel.
El PySide6 de pip no carga Kirigami.

## Estructura

| carpeta / archivo | qué es |
|---|---|
| `main.py` | entrada, sin lógica; `/usr/bin/python3` |
| `capturar.py` · `muestra.py` | una captura para la documentación (esquema con su Kvantum, instrumento, operación y paso, paleta) sin tocar las preferencias · la carpeta de muestra inventada (`--muestra`) |
| `fs_app/aplicacion.py` | arma la aplicación: servicios, controladores, el registro de acciones (menú, atajos, paleta; cada una con su estado: lectura, escritura, eliminación) y carga `fs_app/qml/Main.qml` |
| `fs_app/controladores/` | `espacio` (carpeta de análisis, favoritas, actividad; abrir y Dolphin con el `Escritorio` de gui-comun), `laboratorio` (análisis, mapa, extensiones, duplicados, enlaces simbólicos, comparación, informe de auditoría), `operacion` (las escrituras en seis pasos), `hardlinks` (detección y su reporte), `arbol` (estructura), `reportes`, `ajustes`: los QObject que QML ve como `studio.<nombre>` |
| `fs_app/services/` | la lógica, sin Qt salvo `export_service` (QtGui): `analisis` (recorrido, cada inodo una vez, treemap squarified), `duplicados` (por contenido; enlaces simbólicos), `comparar`, `pasos` (plan, ejecutar, verificar, informe), hardlinks (importa `../script_hardlinks-creator/lib/`), carpetas, árbol (`tree`), exportación, preferencias, `info_service` (propiedades, espacio) |
| `fs_app/qml/Main.qml` · `componentes/` | la ventana (`GuiComun.VentanaBase`): cabecera con la carpeta, los instrumentos y las cifras; `VistaMapa` (con `MapaEspacio`), `VistaExtensiones`, `VistaDuplicados`, `VistaEnlaces`, `VistaComparar`, `VistaOperaciones` (con `PasosEscritura` de gui-comun), `AnillosEspacio`, `VistaInformes`; `MenuRuta`, `ColoresCategoria`, el diálogo de ajustes |
| `fs_app/recursos/marca.svg` | el icono del lanzador (lo único con el acento del studio) |
| `fs_app/utils/paths.py` | rutas canónicas: los backends por la raíz del repo, `DOCS_ROOT` por `gui_comun.rutas` |
| `reports/` | reportes y exportaciones por omisión (ignorado por git) |

Backends (suites de primer nivel de este repo, cada una con su README): `../script_proyect_tree` ·
`../script_count_files_by_extension` · `../script_create_folders_batch` · `../script_hardlinks-creator` ·
`../script_hardlinks-detector`.

## Límite honesto

- **La GUI porta, no envuelve** (`../docs/decisiones.md` §1), salvo la creación de hardlinks (importa el `lib/` del
  creador) y el modo Proyectos de Árbol (ejecuta `../script_proyect_tree/main.sh`). Desde la reingeniería, el análisis
  de extensiones de la ventana es el del laboratorio (`studio/fs_app/services/analisis.py`, que también pesa en bytes); la herramienta
  de terminal `script_count_files_by_extension` sigue por su cuenta.
- **El análisis se rehace entero** (F5): no vigila la carpeta ni es incremental; una carpeta como `web/` tarda menos de un
  segundo con la caché del sistema de archivos caliente (medido el 2026-11-02 sobre `web/`).
- **Exportar a Excel** necesita `openpyxl` en el Python del sistema (`apt install python3-openpyxl`); sin él, el
  mensaje lo dice y CSV y Markdown siguen disponibles.
- **El modo Proyectos** ofrece los grupos del backend (`all`, `pub`, `scripts`, `campustex`, `website`, `extra`);
  `pub` y `campustex` hoy no encuentran nada (`../script_proyect_tree/README.md`).
- **El árbol no se ordena por cabecera** (ya viene de mayor a menor); el mapa no tiene vista de anillos (*sunburst*).
- **Unir duplicados** solo enlaza copias en el mismo sistema de archivos y con permiso de escritura (los demás van a
  Conflictos); no borra duplicados.
- **Las traducciones no existen**: la interfaz es en español; las de Qt y Kirigami se cargan del sistema.
- Solo probado en Linux (Kubuntu 26.04, Plasma 6.6, Wayland; depende de `dolphin`, `xdg-open` y `konsole`).
