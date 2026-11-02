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
| 2026-10-31 | **Interfaz renovada** con el diseño común de `gui_comun` (acento verde): barra lateral plegable con marca, paleta Ctrl+K, avisos, consola oculta que avisa al terminar, portada «Inicio» con cifras y mosaicos, gráfico de extensiones propio (sin QtCharts); las hojas `.qss`, retiradas | `studio/README.md` §Uso; `python3 -m pytest -q tests` |
| 2026-10-27 | nace el repo (sesión 9 de la cola de la auditoría posterior): la GUI de la carpeta filesystem/ de gui-suites y las cinco herramientas de `scripts-linux`, cada una con su historia; lo común, en `core/py-common/gui_comun`; `sync-theme-pubs.sh` del hub usa el creador de hardlinks desde aquí | `docs/decisiones.md` §4; `meta/programa/08-mantenimiento/studios-independientes-2026-10-27.md`; `tests/run.sh` (10 y 1 `xfail`) |

## En curso

- 2026-11-02 · director · **fase 5, migración a QML + Kirigami** sobre `gui-comun` 2.x (rama `wip/2026-11-02-qml`): auditoría y diseño en `docs/rediseno.md` (hecho); sigue el marco (2.1.0: `ArbolDatos`, `CampoRuta`, modelos), la reescritura de `studio/`, pruebas, capturas y documentos.

## Por hacer

- 2026-10-27 · dueño: el autor · elegir remoto (o dejarlo local) para este repo.
- 2026-10-04 · dueño: el autor · N-16: en la GUI el reporte de Hardlinks se genera en el hilo de la interfaz, y la preferencia «hilos» se guarda sin que nada la use.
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
