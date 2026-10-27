---
tipo: readme
estado: activo
---
# filesystem-studio/ — Filesystem Studio y sus cinco herramientas de terminal: árboles, extensiones, carpetas en lote y hardlinks

<!-- suites:inicio -->
Suites de esta carpeta (6); índice global en `meta/INDICE_SCRIPTS.md`. Patrón: M main · C config · L lib.

| Suite | Carpeta | Objetivo | Escribe en | Simula | Timer | Estado | Patrón |
|---|---|---|---|---|---|---|---|
| `count_files_by_extension` | [filesystem-studio/script_count_files_by_extension](script_count_files_by_extension/) | sistema | ninguno | no |  | activo | `MCL` |
| `create_folders_batch` | [filesystem-studio/script_create_folders_batch](script_create_folders_batch/) | sistema | archivos | no |  | activo | `MCL` |
| `hardlinks_creator` | [filesystem-studio/script_hardlinks-creator](script_hardlinks-creator/) | sistema | archivos | no |  | activo | `MCL` |
| `hardlinks_detector` | [filesystem-studio/script_hardlinks-detector](script_hardlinks-detector/) | sistema | archivos | no |  | activo | `MCL` |
| `proyect_tree` | [filesystem-studio/script_proyect_tree](script_proyect_tree/) | sistema | archivos | no |  | activo | `MCL` |
| `filesystem_studio` | [filesystem-studio/studio](studio/) | sistema | archivos | no |  | activo | `M··` |

<sub>Bloque generado desde los `suite.yml` por `core/suites.py generar` (2026-10-27); no se edita a mano.</sub>
<!-- suites:fin -->

## Qué es

**Filesystem Studio** es una aplicación de escritorio (PySide6) que reúne en siete páginas las herramientas de
sistema de archivos del autor, más un explorador, un tablero y un historial de reportes. Su lógica vive aquí mismo,
en cinco herramientas de terminal que siguen funcionando por su cuenta:

| carpeta | qué es | simulación |
|---|---|---|
| `studio/` | la GUI (`main.py`, paquete `fs_app`); su manual es `studio/README.md` | «Simulación (dry-run)» en Carpetas |
| `script_proyect_tree/` | árbol de un proyecto en txt, md o json (`tree`); el modo «Proyectos» de la GUI lo ejecuta | `--dry-run` |
| `script_count_files_by_extension/` | recuento de archivos por extensión | solo lee |
| `script_create_folders_batch/` | carpetas en lote desde una lista | `-d` |
| `script_hardlinks-creator/` | enlaza por hardlink los archivos de contenido idéntico (SHA-256); la GUI importa su `lib/` | `--dry-run` |
| `script_hardlinks-detector/` | detecta y reporta hardlinks | solo lee sin `-o` ni `--report` |

**`script_hardlinks-creator` es crítico para el hub**: `web/scripts/sync-theme-pubs.sh --aplicar` lo usa (por
`FILESYSTEM_STUDIO_DIR` de `core/env.sh`) para compartir el tema de los 12 sitios por hardlinks (decisión del autor del
2026-10-08). Un cambio en su CLI se prueba allí antes de confirmarlo.

Lo común de los studios (workers, consola, tema, ajustes, cargador de `.ui`, rutas por `core/env.sh`) no se copia: es
el paquete `gui_comun` de `core/py-common/`, que el paquete `fs_app` encuentra subiendo carpetas hasta `core/`.

Nació el 2026-10-27 de la carpeta filesystem/ de gui-suites (la GUI) y de `scripts-linux` (las cinco herramientas), cada parte
con su historia (`docs/decisiones.md` §4). Es **privado y sin remoto** hasta que el autor decida publicarlo; su copia
es la del workspace (bundles de `meta/respaldos`).

## Uso

```bash
pip install -r requirements.txt
python3 studio/main.py                                        # la GUI; --smoke la abre y la cierra
script_proyect_tree/main.sh --dry-run -t <carpeta> -f md
script_count_files_by_extension/main.sh <carpeta>
script_create_folders_batch/main.sh -d -f lista.txt -p <base>
python3 script_hardlinks-creator/main.py _metadata.yml -d <árbol> --dry-run
script_hardlinks-detector/main.sh <árbol> -f tree
tests/run.sh                                                  # pruebas (GUI sin pantalla y simulación)
```

## Estructura

| carpeta / archivo | qué es | dueño / generador |
|---|---|---|
| `studio/` | Filesystem Studio: `main.py`, `fs_app/`, `resources/`, `studio/tools/build_resources.sh`, `suite.yml`, README | a mano; `reports/` ignorado |
| `script_*/` | las cinco suites de terminal (patrón `main` + `config` + `lib`, `suite.yml`, README) | a mano; `archivos.txt`, `reports/` y `estructura.txt` ignorados |
| `tests/` | pytest: la GUI sin pantalla, cada herramienta en simulación y las exclusiones del creador de hardlinks | a mano |
| `docs/decisiones.md` | por qué el repo es así | a mano |
| `requirements.txt` | PySide6 y openpyxl | a mano |

## Límite honesto

- **La GUI porta, no envuelve** (salvo la creación de hardlinks, que importa la `lib/` del creador, y el modo
  «Proyectos», que ejecuta `script_proyect_tree`): un cambio de comportamiento se hace en la herramienta y en el
  servicio de `studio/fs_app/services/` que la porta.
- Las demás limitaciones, en `studio/README.md`, en el README de cada herramienta y en `estado.md` §Por hacer.
