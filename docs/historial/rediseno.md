---
tipo: doc
estado: hecho
forma: explicacion
titulo: "Rediseño de Filesystem Studio como espacio de trabajo: auditoría de la GUI de Widgets, arquitectura de información, distribución de la ventana, componentes y decisiones"
creado: 2026-11-02
---
# Rediseño de Filesystem Studio: una carpeta de trabajo y sus herramientas

> **Sustituido el 2026-11-02 por `reingenieria.md`**: el autor pidió que cada studio deje de parecerse a Dolphin;
> Filesystem Studio es ahora un laboratorio de sistemas de archivos (mapa del espacio, duplicados, comparación,
> operaciones en seis pasos) sobre `VentanaBase` de `gui-comun` 3.0. Este documento queda como historia del diseño anterior.

Fase 5 de la modernización de la familia de studios (`gui-comun/docs/arquitectura-qml-kirigami.md` §8): Filesystem
Studio es el primero que sigue al piloto Git Studio, cuyo lenguaje visual y arquitectura de información
(`git-studio/docs/rediseno.md` §2, §4, §6, §8) el autor aprobó el 2026-11-01 «para todos los programas de la
familia». Este documento aplica ese diseño a este studio: primero la auditoría de lo que hay (§1), después las ocho
preguntas de producto (§2), la arquitectura de información (§3), la ventana (§4), lo construido (§5), los componentes
(§6), lo que el marco necesitó (§7) y las decisiones (§8). **Está construido y el autor lo dio por bueno** (P3, 2026-11-02; rama `wip/2026-11-02-qml` fusionada en `main`): las
capturas de §5 son reales.

![Filesystem Studio en Lliphi Oscuro: Detectar hardlinks sobre web](../figuras/filesystem-studio-oscuro.png)

## 1. Auditoría de la GUI actual (Widgets, `gui-comun` 1.x)

Siete páginas en una barra lateral con marca, cada una con su `.ui` o construida a mano, y lo común (consola,
paleta Ctrl+K, avisos, tarjetas) de `gui_comun.widgets`. Lo que hace cada una, qué entidades maneja y dónde vive su
lógica:

| página | qué hace hoy | entidades y operaciones | lógica separada (`services/`) | mezclado en el controlador o la vista |
|---|---|---|---|---|
| Inicio | cifras (espacio usado, operaciones, reportes), seis mosaicos que llevan a cada página, listas de actividad, favoritas y últimos reportes | historial (`HistoryService`), favoritas (`SettingsService`), `shutil.disk_usage` | historial y preferencias | el espacio en disco se consulta en la vista; es un panel de control, no un lugar de trabajo |
| Explorador | `QTreeView` sobre `QFileSystemModel` desde `~`; ruta editable, subir, abrir en el gestor, copiar ruta; menú contextual con abrir, propiedades, añadir a favoritas y «Usar en…» (envía la carpeta a otra página) | archivo o carpeta: nombre, tamaño, tipo, fecha; propiedades (`os.stat`: inodo, enlaces, permisos, propietario) | nada: `QFileSystemModel` es de Qt | todo en el controlador (`xdg-open`, portapapeles, `os.path`), el diálogo de propiedades consulta el disco en la vista |
| Árbol | opciones (carpeta, profundidad, formato txt·md·json, tamaños y fechas, exclusiones), vista previa, guardar `estructura.<fmt>` en la carpeta, exportar; «Proyectos»: ejecuta `script_proyect_tree/main.sh` con `--target` y simulación | un árbol de texto generado por el binario `tree`; el archivo de salida | `tree_service` (orden de `tree`, cabecera, formatos, `backend_argv`) | la validación de la carpeta y los diálogos de guardar en el controlador |
| Estadísticas | escaneo recursivo con exclusiones; tabla ordenable y filtrable; gráfico de barras de las diez extensiones más frecuentes; exportar CSV, Markdown, Excel | extensión: cantidad, bytes, porcentaje; totales (archivos, carpetas, tamaño) | `scanner_service` (port del `script_count_files_by_extension/lib/scanner.sh`), `export_service`, `models/extension_model` | el resumen y el gráfico se arman en el controlador |
| Carpetas | directorio base, lista de nombres (manual o importada de TXT, CSV, Markdown), vista previa del plan (se creará · ya existe · rechazada), simulación opcional, crear, deshacer la última creación (solo carpetas vacías) | nombre de carpeta: estado y nota; el diario de deshacer | `folder_service` (port fiel de `script_create_folders_batch`: saneo, rutas seguras, plan, creación, deshacer) | el árbol del plan se rellena a mano; **crea de verdad por defecto** (la casilla de simulación viene desmarcada) |
| Hardlinks | tres pestañas: **Detectar** (carpeta, mínimo de enlaces; árbol de conjuntos por inodo; exportar CSV, JSON; generar reporte Markdown), **Crear** (carpeta, nombre exacto; buscar duplicados por SHA-256 → plan por grupo; simulación; crear), **Reportes** (vista del reporte; exportar Markdown, HTML, PDF) | conjunto de hardlinks (inodo, enlaces, tamaño, ahorro, rutas, enlaces fuera del árbol); grupo del plan (hash, fuente, ya enlazados, candidatos válidos u omitidos) | `hardlink_service` (detección nativa; el plan y el enlace atómico importan `script_hardlinks-creator/lib/`), `export_service` | el reporte se genera y se guarda en el hilo de la interfaz (N-16); los árboles se rellenan a mano |
| Reportes | tabla de todo lo generado (fecha, módulo, ruta, descripción); abrir, abrir la carpeta, quitar de la lista | reporte: fecha, módulo, ruta, descripción, existe | `HistoryService` | `xdg-open` en el controlador |

Preferencias (`.ui`): profundidad, formato de exportación, idioma, tema, tamaño de iconos, hilos, favoritas, carpeta
de reportes, carpeta temporal, exclusiones de carpetas y de archivos. **Idioma, tema, tamaño de iconos e hilos no
hacen nada** (las traducciones no existen; el tema y los iconos son del escritorio en 2.x; nada lee «hilos», N-16).

Lo que está bien y se conserva: los cinco servicios (sin Qt salvo `export_service`, que usa `QTextDocument` y
`QPdfWriter` de QtGui), los workers con progreso y cancelación, el historial y el diario de deshacer en QSettings,
la regla «la GUI porta, no envuelve» y las dos excepciones (el `lib/` del creador de hardlinks y el `main.sh` del
árbol de proyectos). Lo que no cumple el diseño aprobado: la marca dentro de la ventana, la portada con cifras y
mosaicos, siete páginas que son siete formularios con sus botones, la consola como cajón, el estado en avisos
flotantes y mensajes de la barra de estado que caducan, y los árboles y tablas rellenados a mano sin modelo.

## 2. Las ocho preguntas de producto

1. **Tarea principal**: tomar una carpeta y hacerle una de cinco cosas: ver qué contiene, dibujar su estructura,
   contar sus archivos por tipo, crear dentro muchas carpetas de una lista, y auditar o crear hardlinks. La carpeta es
   el sujeto; las herramientas, los verbos.
2. **Información constante**: la carpeta de trabajo, qué herramienta está activa, el resultado de la última
   ejecución (árbol, tabla, plan) y, mientras corre, el progreso. → la **carpeta en la barra de herramientas**, la
   **herramienta en la navegación**, el **resultado en el centro**, el **progreso en la barra de estado**.
3. **Acciones más frecuentes**: ejecutar la herramienta actual (vista previa, escanear, planificar, detectar, buscar
   duplicados), aplicar lo planificado (crear carpetas, crear hardlinks), exportar el resultado, cambiar de carpeta.
   → **la barra: Ejecutar (F5) · Aplicar (Ctrl+Intro) · Exportar… (Ctrl+E) · la carpeta**.
4. **Lo que permanece visible**: el resultado y la carpeta. Opciones, navegación y salida se pliegan.
5. **Operaciones contextuales**: sobre un archivo o carpeta del explorador (abrir, abrir en Dolphin, copiar ruta,
   propiedades, añadir a favoritas, usar como carpeta de trabajo); sobre un conjunto de hardlinks (copiar rutas,
   abrir la carpeta); sobre un reporte (abrir, abrir carpeta, quitar). → **menú contextual y pestaña Selección**.
6. **Solo cuando se pide**: las opciones de cada herramienta (profundidad, formato, exclusiones, mínimo de enlaces,
   nombre de archivo, simulación), las propiedades de un archivo, la distribución gráfica de extensiones, el reporte
   de auditoría. → **panel de detalles (Opciones · Selección · Distribución) y vista de Reportes**.
7. **Una sesión completa**: abrir → la última carpeta de trabajo ya está → elegir «Extensiones» en la navegación →
   F5 → la tabla se llena mientras la barra de estado cuenta archivos → Ctrl+E exporta a CSV en la carpeta de
   reportes → elegir «Carpetas en lote» → pegar la lista en Opciones → el plan aparece en el centro → Ctrl+Intro
   pide confirmación con el recuento → crea → Deshacer si hizo falta → F4 cierra la salida.
8. **Tamaños**: como el piloto (§4.2 de su rediseño): la navegación se pliega a iconos bajo 900 px, los detalles se
   abren como hoja; las columnas secundarias se ocultan al estrecharse.

## 3. Arquitectura de información

### 3.1 Una carpeta de trabajo, siete herramientas, una ventana

Las siete páginas desaparecen como páginas. Hay **una carpeta de trabajo** (`Espacio.carpeta`, la que antes era «último
directorio» y cada página repetía en su campo) y **siete herramientas** que operan sobre ella y se eligen en el panel
de navegación (Ctrl+1 … Ctrl+7):

| herramienta | centro | detalles (pestañas) | panel inferior | qué ejecuta F5 · qué aplica Ctrl+Intro |
|---|---|---|---|---|
| Explorar | `ArbolDatos` sobre un modelo perezoso de la carpeta (Nombre, Tamaño, Tipo, Modificado; ocultos opcional) | Selección: propiedades del elemento (ruta, tipo, tamaño, inodo, enlaces, permisos, propietario, fechas) | — | F5 relee la carpeta · doble clic entra o abre |
| Árbol | vista previa del árbol (texto monoespaciado) | Opciones: profundidad, formato, tamaños y fechas, exclusiones · Proyectos: target y simulación del backend | la orden de `tree` y la salida del `main.sh` | F5 vista previa · Ctrl+Intro guarda `estructura.<fmt>` en la carpeta · Exportar… elige destino · «Actualizar estructuras de proyectos» corre el backend |
| Extensiones | `TablaDatos` (Extensión, Cantidad, Tamaño, % archivos) ordenable y filtrable | Opciones: exclusiones · Distribución: las diez más frecuentes como barras proporcionales · Selección: la extensión y sus cifras | progreso y recuento | F5 escanea · Exportar… CSV, Markdown o Excel |
| Carpetas en lote | `TablaDatos` del plan (Carpeta, Estado, Nota) con color semántico | Opciones: la lista (una por línea, `#` comenta), Importar…, simulación · Resultado: contadores de la última creación | cada carpeta creada, rechazada o fallida | F5 planifica (no toca el disco) · Ctrl+Intro crea tras confirmar con el recuento · Deshacer última creación |
| Hardlinks › Detectar | `ArbolDatos` (Conjunto / ruta, Inodo, Enlaces, Tamaño, Ahorro) | Opciones: mínimo de enlaces · Selección: el conjunto y sus rutas | recuento y conjuntos | F5 detecta · Exportar… CSV o JSON · Generar reporte → Reportes |
| Hardlinks › Crear | `ArbolDatos` (Grupo / ruta, Estado: fuente, ya enlazado, se enlazará, omitido) | Opciones: nombre exacto, Elegir archivo…, exclusiones, simulación · Selección: el grupo | cada enlace creado o fallido | F5 busca duplicados y arma el plan (solo lee) · Ctrl+Intro enlaza tras confirmar con el recuento |
| Reportes | `TablaDatos` (Fecha, Herramienta, Archivo, Descripción; atenuado si no existe) | Selección: el reporte y, si es Markdown o texto, su contenido | — | F5 relee · Intro abre · Exportar… convierte el reporte seleccionado a HTML o PDF |

**Inicio** se reparte: las cifras van a la **barra de estado** (carpeta · elementos · espacio libre de la partición),
la actividad reciente a la pestaña **Actividad** del panel inferior (el historial persistente, que no es el registro
de la sesión), las favoritas a la sección **Favoritas** de la navegación (un clic cambia la carpeta de trabajo) y
los últimos reportes a la herramienta **Reportes**. «Usar en…» deja de existir: todas las herramientas comparten la
carpeta de trabajo, y el explorador ofrece «Usar como carpeta de trabajo» sobre cualquier carpeta. Las pestañas
Detectar · Crear · Reportes de Hardlinks son dos herramientas y la vista común de Reportes.

### 3.2 Entidades y dónde vive cada dato

| entidad | datos | dónde |
|---|---|---|
| Carpeta de trabajo | ruta, elementos de primer nivel, partición (`shutil.disk_usage`) | barra de herramientas (campo editable con Intro, «Elegir…», «Subir»), barra de estado, título de la ventana (`carpeta — Filesystem Studio`, como Dolphin) |
| Elemento del explorador | nombre, tamaño, tipo (mime), modificado; propiedades (`os.stat`) | `ArbolDatos` de Explorar; pestaña Selección |
| Árbol de texto | el documento (cabecera, cuerpo), formato, archivo de salida | centro de Árbol; `estructura.<fmt>`; historial y Reportes al guardar |
| Extensión | nombre, cantidad, bytes, porcentaje; totales | tabla; Distribución; resumen en la barra de estado tras escanear |
| Carpeta del plan | nombre, estado (se creará · ya existe · rechazada · creada · error), nota; diario de deshacer | tabla del plan (color semántico solo en Estado); Deshacer en el menú y la barra cuando hay diario |
| Conjunto de hardlinks | inodo, enlaces, tamaño, ahorro, rutas, enlaces fuera del árbol | árbol de Detectar; Selección; reporte Markdown |
| Grupo del plan de enlaces | hash, fuente, tamaño, ya enlazados, candidatos (válido o motivo) | árbol de Crear; Selección |
| Operación | nombre, progreso, elemento, salida, resultado | barra de estado (progreso), panel inferior (Salida, Registro), historial (Actividad) |
| Reporte | fecha, herramienta, ruta, descripción, existe | tabla de Reportes; Selección con vista previa |
| Preferencias | profundidad, formato de exportación, carpeta de reportes, carpeta temporal, favoritas, exclusiones de carpetas y archivos | «Configurar Filesystem Studio…» (General · Carpetas favoritas · Exclusiones); las mismas claves de QSettings que 1.x |

### 3.3 Dónde vive cada operación

Toda operación existe una sola vez, en `Acciones` (`studio/fs_app/aplicacion.py`), y aparece en los lugares de la tabla.

| operación | menú | barra | contextual | detalles | paleta | atajo |
|---|---|---|---|---|---|---|
| Abrir carpeta de trabajo… · Carpeta superior · Carpeta de inicio | Archivo | ● (campo, Elegir…, Subir) | | | ● | Ctrl+O · Alt+↑ · Alt+Inicio |
| Añadir a favoritas · Quitar de favoritas | Archivo | | ● (Explorar) | | ● | Ctrl+D |
| Abrir en Dolphin · Abrir terminal aquí · Copiar ruta | Archivo | | ● | ● (Selección) | ● | Mayús+F4 · Ctrl+Mayús+C |
| Abrir · Usar como carpeta de trabajo · Propiedades | | | ● (Explorar) | ● | ● | Intro · Alt+Intro |
| Filtrar · Mostrar ocultos · Seleccionar todo | Editar · Ver | ● (filtro) | | | ● | Ctrl+F · Alt+. · Ctrl+A |
| Ir a cada herramienta | Ver › Herramienta | | | | ● | Ctrl+1 … Ctrl+7 |
| Paneles · pantalla completa | Ver | ● | | | ● | F9 · F11 · F4 |
| Ejecutar (vista previa, escanear, planificar, detectar, buscar duplicados) | Herramienta | ● | | ● (botón) | ● | F5 |
| Aplicar (guardar árbol, crear carpetas, crear hardlinks) | Herramienta | ● (habilitada cuando hay plan) | | ● (botón) | ● | Ctrl+Intro |
| Cancelar la operación | Herramienta | (barra de estado) | | | ● | Esc |
| Deshacer última creación | Herramienta | | | ● (Carpetas) | ● | Ctrl+Z |
| Importar lista… | Herramienta | | | ● (Carpetas) | ● | Ctrl+I |
| Exportar… (formatos según la herramienta) · Generar reporte | Herramienta | ● | ● (Reportes) | | ● | Ctrl+E |
| Actualizar estructuras de proyectos… (backend `script_proyect_tree`) | Herramientas | | | ● (Árbol › Proyectos) | ● | |
| Abrir reporte · Abrir su carpeta · Quitar de la lista | | | ● (Reportes) | ● | ● | Intro · Supr |
| Paleta de órdenes | Herramientas | | | | — | Ctrl+Alt+I · Ctrl+K |
| Configurar Filesystem Studio… | Ajustes | | | | ● | Ctrl+Mayús+, |
| Manual · Acerca de | Ayuda | | | | ● | F1 |

Regla del workspace (R3): **toda herramienta que escribe simula primero y muestra el plan antes de aplicar**. Aquí F5
es siempre la simulación (planifica, no escribe) y Ctrl+Intro aplica lo planificado tras un diálogo que dice cuántas
carpetas o enlaces se crearán y dónde; la casilla «Simulación» de Carpetas y de Crear hardlinks se conserva y, marcada,
hace que Aplicar también solo simule (con su salida en el panel inferior). El creador de hardlinks **no cambia**: la
GUI sigue importando su `lib/` y `web/scripts/sync-theme-pubs.sh` sigue usando su CLI (decisión del autor del
2026-10-08).

## 4. Distribución de la ventana (1280 × 800)

```text
┌ filesystem-studio — Filesystem Studio ──────────────────────────────────────────────────── (KWin) ┐
│ Archivo  Editar  Ver  Herramienta  Herramientas  Ajustes  Ayuda                                     │ menú
│ ▶ Ejecutar  ✓ Aplicar │ ⤓ Exportar…   [🗀 ~/Documents/filesystem-studio        ] 📁 ↑  [🔍 Filtrar] ▯▯▯ ⋯ │ barra
├──────────────┬────────────────────────────────────────────────────────┬─────────────────────────────┤
│ HERRAMIENTAS │ Conjunto / ruta              Inodo   Enlaces Tamaño Ahorro│ 🔗 Hardlinks › Detectar     │
│   Explorar   │ ▾ Conjunto 1 — _partials/… 1203 3       1,2 KB 2,4 KB │ ~/Documents/web             │
│   Árbol      │     web/_partials/pie.qmd                               │ Opciones  Selección         │
│   Extensiones│     web/_pubs/axiomata/_partials/pie.qmd                │ Mínimo de enlaces:  [2]     │
│   Carpetas…  │     web/_pubs/chaska/_partials/pie.qmd                  │                             │
│ ▸ Detectar hl│ ▸ Conjunto 2 — _metadata.yml 1310 12      640 B  6,9 KB │ [▶ Detectar]                │
│   Crear hl   │ ▸ Conjunto 3 — theme.scss    1377 13      28 KB  336 KB │                             │
│   Reportes   │                                                         │                             │
│ FAVORITAS    │                                                         │                             │
│   Documents  │                                                         │                             │
├──────────────┴────────────────────────────────────────────────────────┴─────────────────────────────┤
│ Salida │ Registro │ Actividad                                                              ⌫  ✕       │ F4
│ • Inicia: Detectando hardlinks en ~/Documents/web                                                    │
│ ✓ Termina: Detectando hardlinks (0,8 s) · 14 conjuntos                                                │
├──────────────────────────────────────────────────────────────────────────────────────────────────────┤
│ ~/Documents/web · 38 elementos · 12 GB libres de 234 GB      Detectando… 2 400 archivos ▰▰▰▱  14 conjuntos · 1,1 MB ahorrados │
└──────────────────────────────────────────────────────────────────────────────────────────────────────┘
```

Proporciones y comportamiento según el ancho: los del piloto (`git-studio/docs/rediseno.md` §4.1–4.2); los paneles,
divisores, geometría y **anchos de columna** (2.1) se recuerdan en QSettings.

## 5. Lo construido

Tres capturas reales (`studio/capturar.py`, 1280 × 800, el Qt del sistema con Kirigami 6.24, datos reales de
`~/Documents/web`, sin tocar el escritorio): la detección de hardlinks en Lliphi Oscuro y Lliphi Claro, y la paleta de
órdenes filtrando «carp» sobre la tabla de extensiones.

| | |
|---|---|
| ![Lliphi Oscuro](../figuras/filesystem-studio-oscuro.png) | ![Lliphi Claro](../figuras/filesystem-studio-claro.png) |

![Paleta de órdenes (Ctrl+Alt+I) filtrando «carp»](../figuras/filesystem-studio-paleta.png)

Qué hay detrás: `studio/fs_app/aplicacion.py` (el registro de acciones: §3.3 íntegro; Ejecutar y Aplicar cambian de
texto, icono y disponibilidad con la herramienta), ocho controladores (`espacio`, `explorador`, `arbol`, `extensiones`,
`carpetas`, `hardlinks`, `reportes`, `ajustes`), el modelo perezoso del explorador, los servicios de 1.x intactos más
`info_service` (listar, propiedades, espacio), `studio/fs_app/qml/Main.qml` sobre `VentanaStudio` y quince componentes propios
(opciones y selección por herramienta, la vista de texto, la actividad, el diálogo de ajustes); 39 pruebas
(`tests/run.sh`: modelos y controladores sobre carpetas temporales con creación real de carpetas y de hardlinks, cada
QML y `--smoke` con `/usr/bin/python3`, la simulación de las cinco herramientas). Lo que quedó fuera está en
`../estado.md` §Por hacer.

## 6. Componentes

| región | componente | función |
|---|---|---|
| Barra de menú · barra de herramientas · barra de estado · paleta · «Acerca de» | `GuiComun.VentanaStudio` | las de la familia; en `herramientasExtra`, el campo de la carpeta de trabajo (`GuiComun.CampoRuta`), «Subir» y el filtro |
| Navegación | `GuiComun.PanelNavegacion` | sección Herramientas (siete filas con icono; la activa resaltada) y sección Favoritas (contador: elementos) |
| Centro | `GuiComun.ArbolDatos` (Explorar, Detectar, Crear), `GuiComun.TablaDatos` (Extensiones, Carpetas, Reportes), `TextArea` monoespaciada (Árbol) | el resultado de la herramienta; color semántico solo en las columnas de estado; menú contextual con las mismas acciones |
| Detalles | `GuiComun.PanelDetalles` con pestañas por herramienta; formularios en `Kirigami.FormLayout`; Distribución como filas con barra proporcional (`Kirigami.Theme.highlightColor`) | opciones de la herramienta y lo del elemento seleccionado; los botones Ejecutar y Aplicar repetidos al pie para quien trabaja con el ratón |
| Panel inferior | `GuiComun.PanelInferior` con la pestaña extra Actividad (historial de `HistoryService`) | la salida íntegra (órdenes de `tree`, el `main.sh` del backend, cada carpeta y cada enlace) |
| Diálogos | `Kirigami.PromptDialog` (confirmar Aplicar con el recuento), `QtQuick.Dialogs` (`FolderDialog`, `FileDialog` para elegir carpeta, archivo de referencia, lista a importar, destino de exportación), `GuiComun.DialogoAjustes` (General · Carpetas favoritas · Exclusiones) | lo que se pide y se cierra |

## 7. Lo que el marco necesitó (`gui-comun` 2.1.0)

- **`ArbolDatos`**: `TreeView` de Qt Quick con `HorizontalHeaderView`, la misma anatomía y roles que `TablaDatos`
  (`display`, `nivel`, `icono`, `habilitado`; `columnas` con `ancho`, `alinear`, `mono`, `semantica`, `conIcono`,
  `secundaria`), expandir y contraer, selección, menú contextual, `activada(indice)`, `indiceActual`; probado en la
  galería con un modelo de muestra. Lo usan Explorar, Detectar y Crear aquí y lo usarán Dotfiles (paquetes), LaTeX
  (errores por archivo) y Biblioteca (series).
- **`modelos.ModeloArbol`** y **`modelos.ModeloTabla`**: un árbol y una tabla genéricos desde listas de diccionarios
  (valores por columna, `nivel`, `icono`, `habilitado`, `hijos`), con `EditRole` crudo para ordenar por valor: lo que
  cada studio repetía a mano.
- **`CampoRuta`**: campo de ruta con botón que abre `FolderDialog` o `FileDialog` (la barra de este studio, el diálogo
  del directorio base de Git Studio, las preferencias de todos).
- **`TablaDatos.claveAjustes`**: anchos de columna recordados entre sesiones (el pendiente §3 de la referencia de componentes de gui-comun).

Nada de `widgets/` se toca. La versión subió a 2.1.0 con su CHANGELOG, la referencia de componentes, galería y pruebas, más
lo que la reescritura sacó a la luz (el mensaje de vacío fuera del Flickable, la expansión al reponer el modelo, el
margen de la última columna, `Accion.textoPlano` con aviso); la etiqueta `v2.1.0` queda local hasta el visto bueno
del autor.

## 8. Decisiones

| id | decisión | por qué |
|---|---|---|
| F1 | Una carpeta de trabajo compartida en lugar de un campo de carpeta por página; «Usar en…» desaparece y Explorar ofrece «Usar como carpeta de trabajo» | el sujeto de todas las herramientas es la misma carpeta; repetirla en siete campos era copiar y pegar |
| F2 | Inicio desaparece: cifras en la barra de estado, actividad en el panel inferior, favoritas en la navegación, reportes como herramienta | el diseño aprobado de la familia: ningún panel de control |
| F3 | F5 simula y Ctrl+Intro aplica tras confirmar con el recuento; la casilla «Simulación» se conserva | regla 3 del workspace; Carpetas creaba de verdad por defecto |
| F4 | El explorador usa un modelo perezoso propio (`os.scandir`, `QMimeDatabase`) y no `QFileSystemModel` | en PySide6 `QFileSystemModel` vive en QtWidgets; el studio es `QGuiApplication` y no importa QtWidgets |
| F5 | Las preferencias idioma, tema, tamaño de iconos e hilos salen del diálogo; sus claves no se tocan | no hacían nada (el tema y los iconos son del escritorio; las traducciones no existen; nada leía «hilos», N-16) |
| F6 | Exportar a Excel sigue existiendo y avisa con claridad si falta `openpyxl` en el Python del sistema | el Python del sistema no lo trae; `apt install python3-openpyxl` lo resuelve sin tocar el código |
| F7 | El reporte de auditoría de hardlinks se genera en una tarea (no en el hilo de la interfaz) y se guarda en la carpeta de reportes | cierra la mitad de N-16 |
| F8 | `script_hardlinks-creator` no cambia ni de CLI ni de comportamiento; la GUI importa su `lib/` como hasta hoy | el hub enlaza con él el tema de los 12 sitios (decisión del autor del 2026-10-08) |
