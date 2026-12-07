---
tipo: estado
estado: activo
actualizado: 2026-11-22
---
# estado.md — filesystem-studio (público desde el 2026-12-06)

Lo primero que se lee y lo último que se escribe en cada sesión (regla 10 de la guía raíz). Lo pendiente, aquí, en
§Por hacer, con fecha y dueño.

## Hecho

| fecha | qué | dónde se ve |
|---|---|---|
| 2026-11-22 | **Lo elegido sigue al esquema de color de la ventana (gui-comun 4.4)**: se retira la copia `FondoFila` y las filas del mapa, Comparar, Informes, Simbólicos y Operaciones usan `FondoSeleccion` de la base; con «Ajustes ▸ Esquema de color de la ventana ▸ Lliphi Dark» lo elegido es un bloque lleno como en Dolphin, sin marca; con «Predeterminado», el tinte con su marca de siempre; 55 pruebas | `studio/fs_app/qml/componentes/` |
| 2026-11-19 | **El acabado de la familia (gui-comun 4.2), a nivel de detalle**: los ocho instrumentos, la forma y el color del mapa, los tipos de operación y los filtros de Comparar son pozos con opciones teñidas (`SelectorSegmentado`), no botones sueltos ni bloques llenos; las cifras de la cabecera en cifras tabulares separadas por rayas; lo más pesado, los reportes, las rutas de una operación y la comparación con la fila elegida teñida y su marca (`FondoFila`, hasta que la base la ofrezca); el informe de auditoría y el de cada operación se leen como documento con los colores del tema (`VistaInforme` y `services/informe_html.py`, en vez del HTML por omisión de Qt); los estados de Comparar y Simbólicos como `EtiquetaNivel` («igual» casi no se ve); buscar, detectar, comparar, planear y aplicar como `BotonPrincipal`; Duplicados y Hardlinks abren sus grupos; Simular deja los omitidos justo debajo de los escritos; la barra de estado dice la carpeta del mapa, no las cifras de arriba; iconos de acción monocromos; 55 pruebas (más 1 que ya fallaba por el entorno) | `docs/figuras/filesystem-studio-acabado.png`; `studio/fs_app/qml/`; `tests/test_informe_html.py` |
| 2026-11-18 | **Rediseño visual aprobado: la forma propia, como Filelight**: los anillos del espacio mandan (por omisión, coloreados por carpeta con la paleta categórica del tema; tocar un anillo entra), la ruta como migas arriba con las cifras, lo más pesado a la derecha con su barra del color de su segmento, abajo en todas las vistas la operación en sus seis pasos (Planear · Simular · Respaldar · Aplicar · Verificar · Deshacer, `BandaOperacion`), Duplicados y Hardlinks como vistas propias (Enlaces se parte en Hardlinks y Simbólicos: ocho instrumentos); cero colores, radios y medidas propios; una lectura larga que termina sin foco notifica; 51 pruebas; capturas sobre la muestra en claro y oscuro y el cambio en vivo aislado | `docs/decisiones.md` §6; `studio/README.md`; `studio/fs_app/qml/componentes/BandaOperacion.qml` |
| 2026-11-10 | **Detectar hardlinks ya no cuelga la ventana**: sobre `~/Documents` hay 12 413 conjuntos (casi todos de los `node_modules` de pnpm en `job-hunter-pro`) y se escribía una línea de consola por conjunto, cada una rehaciendo el texto entero del panel inferior (bloqueo de más de 5 min); ahora el árbol de conjuntos se arma en el hilo de la tarea y la consola recibe el resumen y los 50 primeros en una sola escritura (pausa máxima 0,09 s). **El árbol recupera sus opciones**, perdidas en la reingeniería: en Informes › Árbol de la carpeta, profundidad, formato, metadatos, exclusiones, exportar y el modo Proyectos de `script_proyect_tree`; Herramientas › Árbol de la carpeta abre esa vista; `capturar.py --ver estructura` | `studio/fs_app/controladores/hardlinks.py`; `studio/fs_app/qml/componentes/VistaInformes.qml`; el fondo, la consola que avisaba en cada línea, corregido en `gui-comun` el 2026-11-11 (`[Unreleased]`) |
| 2026-11-03 | **Pendientes de la reingeniería** (carril A): el mapa en **anillos** (sunburst) junto al de rectángulos; **análisis incremental** (Mayús+F5: solo las carpetas con cambios) y **Reanalizar esta carpeta**; **quitar duplicados a la papelera** (`gio trash`, seis pasos, confirmado como eliminación, se conserva la de ruta más corta); **renombrar en lote** (regex y `{n}`) y **mover en lote** con plan, conflictos, verificación y deshacer; el árbol del Mapa ordenable por cabecera; los seis pasos y la paleta de categorías son los de `gui-comun` (retirado `PasosOperacion` propio); `script_create_folders_batch` ya no crea la base al simular (el `xfail` es prueba); `docs/rediseno.md` a `docs/historial/`; 49 pruebas | `docs/reingenieria.md` §6; `tests/test_laboratorio.py` |
| 2026-11-02 | **Reingeniería (carril A)**: Filesystem Studio pasa de variación de Dolphin a laboratorio de sistemas de archivos sobre `gui-comun` 3.0 (`VentanaBase`): carpeta de análisis y siete instrumentos — Mapa (árbol con tamaños + treemap de dos niveles + inspector), Extensiones (bytes, barras, categorías, exportar), Duplicados por contenido, Enlaces (hardlinks y simbólicos), Comparar A/B, Operaciones en seis pasos verificadas (carpetas en lote con deshacer, enlazar copias de un nombre, unir duplicados), Informes (auditoría, estructura, reportes) —; Dolphin por `escritorio`, diálogos de KDE; retirados Explorador, Carpetas, Extensiones y su QML; el creador de hardlinks intacto (`web/scripts/sync-theme-pubs.sh --verificar`: sin diferencias, antes y después); 40 pruebas; capturas con la carpeta de muestra. Rama `wip/2026-11-02-reingenieria` (worktree `~/.cache/reingenieria/filesystem-studio`), sin fusionar ni empujar | `docs/reingenieria.md`; `docs/figuras/filesystem-studio-*.png` (antes en `docs/figuras/antes/`); `studio/README.md` |
| 2026-11-02 | El autor dio por buena la fase 5 (P3): `wip/2026-11-02-qml` fusionada en `main` y retirada; `gui-comun` 2.1.0 en su remoto; `docs/rediseno.md` a `hecho` | `git log` |
| 2026-11-02 | **Fase 5, Filesystem Studio en QML + Kirigami** sobre `gui-comun` 2.1: `docs/rediseno.md` (auditoría de la GUI de Widgets, las ocho preguntas, la arquitectura de información, decisiones F1–F8); `studio/` reescrito como un espacio de trabajo con una carpeta de trabajo y siete herramientas (Explorar con árbol perezoso, Árbol, Extensiones con distribución, Carpetas en lote con plan, confirmación y deshacer, Detectar y Crear hardlinks con plan y confirmación, Reportes con vista previa y conversión a HTML/PDF), `main.py` sin lógica, `aplicacion.py` con el registro de acciones (Ejecutar F5 simula o lee, Aplicar Ctrl+Intro escribe tras confirmar), ocho controladores, `services/` intactos más `info_service`; corre con `/usr/bin/python3`; 39 pruebas (`tests/run.sh`); capturas reales en Lliphi Oscuro, Claro y la paleta; `CLAUDE.md`, READMEs y `docs/decisiones.md` §5 al día; `gui-comun` ganó 2.1.0 (`ArbolDatos`, `CampoRuta`, `ModeloTabla`, `ModeloArbol`, anchos recordados, cuatro correcciones) | `docs/figuras/filesystem-studio-{oscuro,claro,paleta}.png`; `studio/README.md`; `/usr/bin/python3 studio/main.py` |
| 2026-10-31 | **Interfaz renovada** con el diseño común de `gui_comun` (acento verde): barra lateral plegable con marca, paleta Ctrl+K, avisos, consola oculta que avisa al terminar, portada «Inicio» con cifras y mosaicos, gráfico de extensiones propio (sin QtCharts); las hojas `.qss`, retiradas | `studio/README.md` §Uso; `python3 -m pytest -q tests` |
| 2026-10-27 | nace el repo (sesión 9 de la cola de la auditoría posterior): la GUI de la carpeta filesystem/ de gui-suites y las cinco herramientas de `scripts-linux`, cada una con su historia; lo común, en `core/py-common/gui_comun`; `sync-theme-pubs.sh` del hub usa el creador de hardlinks desde aquí | `docs/decisiones.md` §4; `meta/programa/08-mantenimiento/studios-independientes-2026-10-27.md`; `tests/run.sh` (10 y 1 `xfail`) |

## En curso

nada en curso

## Por hacer

- 2026-11-18 · dueño: **el autor** · ver el rediseño en la sesión real (`/usr/bin/python3 studio/main.py`): los anillos sobre una
  carpeta grande, la banda de los seis pasos y el cambio de claro a oscuro con `plasma-apply-colorscheme` (probado aislado,
  sin tocar su escritorio). Las figuras de `docs/figuras/` siguen siendo las de antes del rediseño: se regeneran con
  `capturar.py --muestra` cuando lo dé por bueno.
- 2026-11-02 · dueño: **el autor** · probar el laboratorio en la sesión real sobre sus carpetas (el mapa y los anillos de una
  carpeta grande, duplicados y su unión con hardlinks o su paso a la papelera en una carpeta de prueba antes que en una
  real, renombrar y mover en lote con su deshacer).
- 2026-11-02 · dueño: director · regenerar el bloque `suite:` de `studio/README.md` (`core/suites.py generar --aplicar`:
  `studio/suite.yml` ya tiene el resumen nuevo); corre sobre todos los repos, por eso no lo hace una rama.

- 2026-11-02 · dueño: director · lo que quedó fuera: el árbol de Detectar y Crear no se ordena por cabecera (el del
  Mapa sí desde el 2026-11-03, con `ArbolDatos.ordenable`); «Configurar atajos de teclado…» y
  «Configurar barras de herramientas…» no existen (como en el piloto); el modo Proyectos de Árbol no tiene diálogo
  propio (vive en Árbol › Proyectos del panel de detalles); el filtro (Ctrl+F) actúa sobre las tablas (Extensiones,
  Reportes) y no sobre los árboles; exportar Extensiones a Excel exige `python3-openpyxl` en el Python del sistema
  (hoy no está instalado: el mensaje lo dice).
- 2026-11-02 · dueño: director · `python3 core/archivos.py validar filesystem-studio` pasa de 18 fallos a 0; quedan
  5 avisos RQ-IDN-03 por los nombres `script_*` de las cinco suites (anteriores a esta fase; el creador de hardlinks
  no se renombra por el hub) que la línea base del piloto no contaba. (`meta/workspace.yml` ya lo describe en QML +
  Kirigami: `meta` `ee7d366`, 2026-11-03.)
- 2026-10-27 · dueño: el autor · elegir remoto (o dejarlo local) para este repo.
- 2026-10-04 · dueño: el autor · N-16, resuelta el 2026-11-02 en la GUI: el reporte de Hardlinks se genera en una tarea (`controladores/hardlinks.py`) y la preferencia «hilos» ya no se ofrece (la clave queda en QSettings sin uso; se retira cuando el autor lo apruebe).
- 2026-10-04 · dueño: el autor · N-15: correo del autor como constante en `script_hardlinks-creator/config.py` y `script_hardlinks-detector/config.sh`; no es secreto, pero no hace falta en el código.
- 2026-10-04 · dueño: el autor · N-09: rutas que no pasan por `core/env.sh` / `core/env.py`: `script_count_files_by_extension/config.sh`, `script_proyect_tree/config.sh` y `script_hardlinks-creator/config.py`.
- 2026-10-04 · dueño: el autor · N-10: listas con nombres de carpeta que ya no existen: los grupos `pub_*` y `CampusTeX-*` de `script_proyect_tree/config.sh` (los pubs viven en `web/_pubs`), las exclusiones `website-achalma` de `script_hardlinks-creator/config.py` y la lista por defecto de `script_create_folders_batch/config.sh`.
- 2026-10-04 · dueño: el autor · `script_hardlinks-creator`: su confirmación por lote acepta por defecto y sin preguntar si la entrada se cierra (las exclusiones ya valen a cualquier profundidad desde el 2026-10-08, `tests/test_hardlinks_creator.py`).
- 2026-10-04 · dueño: el autor · `script_hardlinks-detector`: `DEFAULT_FORMAT` de `config.sh` no tiene efecto (la CLI fija `tree`), CSV y JSON no escapan las rutas, los mensajes salen por la salida estándar y el conteo de enlaces lo da `stat` para todo el disco, no solo para el árbol.
- 2026-10-04 · dueño: el autor · `script_proyect_tree` escribe `estructura.md`/`.json` sin que nada los ignore (solo `estructura.txt`); sin `--target` escribe en la carpeta actual.
- 2026-10-06 · dueño: el autor · las preferencias guardadas de antes de la ola 4 pueden apuntar a la carpeta de reportes vieja (`scripts-linux/scripts_filesystem_studio/reports`): se cambia en Preferencias; la nueva por defecto es `studio/reports/` (ignorada).

## Futuro

nada por ahora
