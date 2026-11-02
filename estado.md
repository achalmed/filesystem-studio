---
tipo: estado
estado: activo
actualizado: 2026-11-02
---
# estado.md — filesystem-studio (privado y sin remoto)

Lo primero que se lee y lo último que se escribe en cada sesión (regla 10 de la guía raíz). Lo pendiente, aquí, en
§Por hacer, con fecha y dueño.

## Hecho

| fecha | qué | dónde se ve |
|---|---|---|
| 2026-11-02 | **Fase 5, Filesystem Studio en QML + Kirigami** sobre `gui-comun` 2.1 (rama `wip/2026-11-02-qml`, sin fusionar: la valida el autor): `docs/rediseno.md` (auditoría de la GUI de Widgets, las ocho preguntas, la arquitectura de información, decisiones F1–F8); `studio/` reescrito como un espacio de trabajo con una carpeta de trabajo y siete herramientas (Explorar con árbol perezoso, Árbol, Extensiones con distribución, Carpetas en lote con plan, confirmación y deshacer, Detectar y Crear hardlinks con plan y confirmación, Reportes con vista previa y conversión a HTML/PDF), `main.py` sin lógica, `aplicacion.py` con el registro de acciones (Ejecutar F5 simula o lee, Aplicar Ctrl+Intro escribe tras confirmar), ocho controladores, `services/` intactos más `info_service`; corre con `/usr/bin/python3`; 39 pruebas (`tests/run.sh`); capturas reales en Lliphi Oscuro, Claro y la paleta; `CLAUDE.md`, READMEs y `docs/decisiones.md` §5 al día; `gui-comun` ganó 2.1.0 (`ArbolDatos`, `CampoRuta`, `ModeloTabla`, `ModeloArbol`, anchos recordados, cuatro correcciones) | `docs/figuras/filesystem-studio-{oscuro,claro,paleta}.png`; `studio/README.md`; `/usr/bin/python3 studio/main.py` |
| 2026-10-31 | **Interfaz renovada** con el diseño común de `gui_comun` (acento verde): barra lateral plegable con marca, paleta Ctrl+K, avisos, consola oculta que avisa al terminar, portada «Inicio» con cifras y mosaicos, gráfico de extensiones propio (sin QtCharts); las hojas `.qss`, retiradas | `studio/README.md` §Uso; `python3 -m pytest -q tests` |
| 2026-10-27 | nace el repo (sesión 9 de la cola de la auditoría posterior): la GUI de la carpeta filesystem/ de gui-suites y las cinco herramientas de `scripts-linux`, cada una con su historia; lo común, en `core/py-common/gui_comun`; `sync-theme-pubs.sh` del hub usa el creador de hardlinks desde aquí | `docs/decisiones.md` §4; `meta/programa/08-mantenimiento/studios-independientes-2026-10-27.md`; `tests/run.sh` (10 y 1 `xfail`) |

## En curso

nada en curso

## Por hacer

- 2026-11-02 · dueño: **el autor** · **P3, validar el studio** en la sesión real (`/usr/bin/python3 ~/Documents/filesystem-studio/studio/main.py`,
  rama `wip/2026-11-02-qml`): rendimiento (medirlo sobre `web`: Extensiones y Detectar hardlinks con F5; el recuento lo da la barra de estado),
  teclado (Tab entre paneles, ↑ ↓ ← → en los árboles, Intro, F5, Ctrl+Intro, Ctrl+1 … Ctrl+7, Alt+↑), Wayland, la
  ventana estrecha (navegación plegada, detalles como hoja), el diálogo de confirmación de Aplicar y el deshacer de
  Carpetas. Si vale, el director fusiona `wip/2026-11-02-qml` en `main` aquí y empuja `gui-comun` 2.1.0 (rama y
  etiqueta `v2.1.0`, hoy solo locales) al remoto público. `docs/rediseno.md` pasa entonces a `hecho`.
- 2026-11-02 · dueño: director · lo que quedó fuera: el árbol de Explorar, Detectar y Crear no se ordena por cabecera
  (`ArbolDatos` lo tendrá con `KSortFilterProxyModel` cuando un studio lo pida); «Configurar atajos de teclado…» y
  «Configurar barras de herramientas…» no existen (como en el piloto); el modo Proyectos de Árbol no tiene diálogo
  propio (vive en Árbol › Proyectos del panel de detalles); el filtro (Ctrl+F) actúa sobre las tablas (Extensiones,
  Reportes) y no sobre los árboles; exportar Extensiones a Excel exige `python3-openpyxl` en el Python del sistema
  (hoy no está instalado: el mensaje lo dice).
- 2026-11-02 · dueño: director · `python3 core/archivos.py validar filesystem-studio` pasa de 18 fallos a 0; quedan
  5 avisos RQ-IDN-03 por los nombres `script_*` de las cinco suites (anteriores a esta fase; el creador de hardlinks
  no se renombra por el hub) que la línea base del piloto no contaba. `meta/workspace.yml` describe aún el studio
  como «GUI PySide6»: se actualiza con el `CLAUDE.md` raíz en la fase 6.
- 2026-11-02 · dueño: director · el sondeo `tests/test_simulacion.py` sigue marcando `xfail` estricto el caso de
  `script_create_folders_batch` con base inexistente (pendiente del autor de abajo).
- 2026-10-27 · dueño: el autor · elegir remoto (o dejarlo local) para este repo.
- 2026-10-04 · dueño: el autor · N-16, resuelta el 2026-11-02 en la GUI: el reporte de Hardlinks se genera en una tarea (`controladores/hardlinks.py`) y la preferencia «hilos» ya no se ofrece (la clave queda en QSettings sin uso; se retira cuando el autor lo apruebe).
- 2026-10-04 · dueño: el autor · N-15: correo del autor como constante en `script_hardlinks-creator/config.py` y `script_hardlinks-detector/config.sh`; no es secreto, pero no hace falta en el código.
- 2026-10-04 · dueño: el autor · N-09: rutas que no pasan por `core/env.sh` / `core/env.py`: `script_count_files_by_extension/config.sh`, `script_proyect_tree/config.sh` y `script_hardlinks-creator/config.py`.
- 2026-10-04 · dueño: el autor · N-10: listas con nombres de carpeta que ya no existen: los grupos `pub_*` y `CampusTeX-*` de `script_proyect_tree/config.sh` (los pubs viven en `web/_pubs`), las exclusiones `website-achalma` de `script_hardlinks-creator/config.py` y la lista por defecto de `script_create_folders_batch/config.sh`.
- 2026-10-04 · dueño: el autor · `script_hardlinks-creator`: su confirmación por lote acepta por defecto y sin preguntar si la entrada se cierra (las exclusiones ya valen a cualquier profundidad desde el 2026-10-08, `tests/test_hardlinks_creator.py`).
- 2026-10-04 · dueño: el autor · `script_hardlinks-detector`: `DEFAULT_FORMAT` de `config.sh` no tiene efecto (la CLI fija `tree`), CSV y JSON no escapan las rutas, los mensajes salen por la salida estándar y el conteo de enlaces lo da `stat` para todo el disco, no solo para el árbol.
- 2026-10-04 · dueño: el autor · `script_create_folders_batch` crea la carpeta base al simular: con `-d` y un `-p` inexistente, `mkdir -p` la crea (`tests/test_simulacion.py` lo fija como `xfail` estricto: al corregirlo, quitar la marca).
- 2026-10-04 · dueño: el autor · `script_proyect_tree` escribe `estructura.md`/`.json` sin que nada los ignore (solo `estructura.txt`); sin `--target` escribe en la carpeta actual.
- 2026-10-06 · dueño: el autor · las preferencias guardadas de antes de la ola 4 pueden apuntar a la carpeta de reportes vieja (`scripts-linux/scripts_filesystem_studio/reports`): se cambia en Preferencias; la nueva por defecto es `studio/reports/` (ignorada).

## Futuro

nada por ahora
