---
tipo: readme
estado: activo
---
# studio/ — Filesystem Studio, la aplicación de escritorio (QML + Kirigami sobre `gui-comun` 3.x)

<!-- suite:inicio -->
**Suite `filesystem_studio`** · objetivo *sistema* · estado *activo* · python · interfaz gui

Aplicación de escritorio (QML + Kirigami sobre gui-comun) un laboratorio de sistemas de archivos: mapa del espacio (treemap), extensiones, duplicados por contenido, hardlinks y enlaces simbólicos, comparación de carpetas, operaciones en seis pasos verificadas e informes de auditoría.

- Escribe en: archivos · simula por defecto: no
- Depende de: python3-pyside6 (sistema), qml6-module-org-kde-kirigami, tree

Comandos:

```bash
main.py
main.py --smoke
```

<sub>Bloque generado desde `suite.yml` por `core/suites.py generar` (2026-11-11); no se edita a mano.</sub>
<!-- suite:fin -->

## Qué es

Un **laboratorio de sistemas de archivos** (reingeniería del 2026-11-02, `../docs/reingenieria.md`): una carpeta de
análisis y ocho instrumentos para ver cómo se reparte su espacio, qué tipos la llenan, qué está duplicado, qué está
enlazado, en qué se diferencia de otra, y para escribir en ella con seis pasos visibles y verificados. No es un
explorador al estilo de Dolphin (para eso está Dolphin, a un clic desde cualquier archivo). Desde el 2026-11-18 tiene la
forma propia aprobada, como Filelight: mandan los **anillos del espacio** (tocar un anillo entra en esa carpeta), arriba
la ruta como migas, a la derecha lo más pesado con su barra y abajo, en todas las vistas, la operación en sus seis
pasos (`../docs/decisiones.md` §6). Sin nombre ni logotipo dentro de la ventana; sin colores propios: el esquema, las
fuentes y los iconos son los del escritorio, y los de los anillos y las categorías salen de la paleta categórica de
gui-comun (el acento del tema girado en séptimos); el cambio de claro a oscuro se ve sin reiniciar. Los avisos sin
decisión van a las notificaciones de KDE; también el fin de un análisis largo con la ventana sin foco.

![El Mapa en Lliphi Oscuro](../docs/figuras/filesystem-studio-mapa-oscuro.png)

| región | qué hay |
|---|---|
| menú | Archivo · Laboratorio · Operación · Ver · Herramientas · Ajustes · Ayuda |
| cabecera | la carpeta de análisis (menú: elegir con el diálogo de KDE, superior, personal, favoritas, Dolphin) · Analizar (F5) · Actualizar lo que cambió (Mayús+F5) · los instrumentos (Ctrl+1…8; solo iconos en ventana estrecha) · la salida (F4); debajo, **la ruta como migas** (tocar una entra en esa carpeta del mapa; Alt+↑ sube) y, a la derecha, las cifras: ocupado, archivos, carpetas, por hardlinks, en duplicados, enlaces rotos, sin permiso |
| **Mapa** (Ctrl+1) | mandan los **anillos** (sunburst de cuatro niveles, como Filelight): clic en un anillo entra en esa carpeta, en el centro sube; coloreados **por carpeta** (cada rama del primer anillo con su color, más tenue hacia fuera) o **por tipo** (con su leyenda) · a la derecha, **lo más pesado** de mayor a menor con su barra del color de su segmento, Mostrar en Dolphin y el menú de cada elemento · a mano: el espacio en rectángulos (treemap de dos niveles), el árbol de carpetas con tamaño y porcentaje (plegado por omisión; ordenable por cabecera) y «Reanalizar esta carpeta» |
| Extensiones (Ctrl+2) | las doce que más ocupan en barras · las categorías con su parte · la tabla de todas (archivos y bytes) · Exportar (CSV, Markdown, Excel) |
| Duplicados (Ctrl+3) | por contenido (tamaño → primeros 64 KiB → SHA-256), desde N KiB; grupos con su desperdicio; los nombres de un mismo inodo cuentan como una copia; «Unir el grupo» o «Unir todos» con hardlinks, o **«Quitar las copias»** a la papelera (pasan a Operaciones) |
| **Hardlinks** (Ctrl+4) | vista propia: lo que ya comparten, los conjuntos (inodo, nombres, tamaño, ahorro), el reporte de auditoría, exportar CSV/JSON y «Enlazar copias de un nombre…» (a la operación) |
| Simbólicos (Ctrl+5) | los enlaces simbólicos (destino, roto en negativo, fuera de la carpeta en neutro) |
| Comparar (Ctrl+6) | la carpeta de análisis (A) y otra (B) lado a lado: solo en A, solo en B, distinto, igual, mismo inodo; por tamaño y fecha o por contenido; filtros con recuento |
| Operaciones (Ctrl+7) | crear carpetas en lote (con importar una lista y deshacer), enlazar con hardlinks las copias de un nombre (la herramienta del tema de los sitios), unir duplicados o quitarlos a la papelera, **renombrar en lote** (expresión regular y numeración) y **mover en lote** (los dos se deshacen); el contenido de cada paso |
| **banda de la operación** (abajo, siempre) | los seis pasos con su cuenta: Planear · Simular (lo que se escribe y lo que se omite) · Respaldar (con qué se vuelve atrás: la papelera, el nombre de antes, las carpetas creadas; los hardlinks no la necesitan, el contenido es idéntico) · Aplicar (Ctrl+Intro, confirmado) · Verificar (en el disco, aparte del éxito, y el informe Markdown en la carpeta de reportes) · Deshacer; elegir un paso abre Operaciones en él |
| Informes (Ctrl+8) | el informe de auditoría de la carpeta (tamaños, tipos, duplicados, enlaces) · el **árbol de la carpeta** (también Herramientas › Árbol de la carpeta): profundidad, formato (txt, md, json), tamaños y fechas, exclusiones; vista previa, guardar `estructura.<formato>` en la carpeta, exportar, y el modo Proyectos (`script_proyect_tree` por grupo, en simulación por omisión) · los reportes anteriores (abrir, Dolphin, quitar de la lista) |
| salida (F4) | Salida · Registro de cada operación |
| paleta (Ctrl+Alt+I · Ctrl+K) | cualquier orden o «Carpeta favorita: <nombre>» |

| Duplicados (Lliphi Claro) | Operación en seis pasos (Lliphi Oscuro) |
|---|---|
| ![Duplicados](../docs/figuras/filesystem-studio-duplicados-claro.png) | ![Operación](../docs/figuras/filesystem-studio-operacion-oscuro.png) |

Reglas: **F5 solo lee** (analiza); **nada se escribe antes del paso 4 (Aplicar)**, que se confirma con lo que se va a escribir y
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
| `fs_app/controladores/` | `espacio` (carpeta de análisis, favoritas, actividad; abrir y Dolphin con el `Escritorio` de gui-comun), `laboratorio` (análisis, mapa, extensiones, duplicados, enlaces simbólicos, comparación, informe de auditoría), `operacion` (las escrituras en seis pasos: planear, simular, respaldar, aplicar, verificar, deshacer), `hardlinks` (detección y su reporte), `arbol` (estructura), `reportes`, `ajustes`: los QObject que QML ve como `studio.<nombre>` |
| `fs_app/services/` | la lógica, sin Qt salvo `export_service` (QtGui): `analisis` (recorrido, cada inodo una vez, treemap squarified), `duplicados` (por contenido; enlaces simbólicos), `comparar`, `pasos` (plan, ejecutar, verificar, informe), hardlinks (importa `../script_hardlinks-creator/lib/`), carpetas, árbol (`tree`), exportación, preferencias, `info_service` (propiedades, espacio) |
| `fs_app/qml/Main.qml` · `componentes/` | la ventana (`GuiComun.VentanaBase`): cabecera con la carpeta y los instrumentos, las migas y las cifras; `VistaMapa` (con `AnillosEspacio` y `MapaEspacio`), `VistaExtensiones`, `VistaDuplicados`, `VistaHardlinks`, `VistaSimbolicos`, `VistaComparar`, `VistaOperaciones`, `VistaInformes`; `BandaOperacion` (los seis pasos abajo, con `PasosEscritura` de gui-comun); `MenuRuta`, `ColoresCategoria` (con `PaletaCategorica`), el diálogo de ajustes |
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
- **Unir duplicados** solo enlaza copias en el mismo sistema de archivos y con permiso de escritura (los demás van a
  Conflictos); no borra duplicados.
- **Las traducciones no existen**: la interfaz es en español; las de Qt y Kirigami se cargan del sistema.
- Solo probado en Linux (Kubuntu 26.04, Plasma 6.6, Wayland; depende de `dolphin`, `xdg-open` y `konsole`).
