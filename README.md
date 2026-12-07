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

**Filesystem Studio** es una aplicación de escritorio (QML + Kirigami sobre `gui-comun` 3.x, con el Python y el Qt
del sistema): un laboratorio de sistemas de archivos —mapa del espacio, extensiones, duplicados, hardlinks y enlaces,
comparación de carpetas, operaciones en seis pasos verificadas, informes de auditoría— (`docs/reingenieria.md`, 2026-11-02; antes `docs/historial/rediseno.md`, fase 5 de la
modernización de la familia). Su lógica vive aquí mismo, en cinco herramientas de terminal que siguen funcionando por
su cuenta:

| carpeta | qué es | simulación |
|---|---|---|
| `studio/` | la GUI (`main.py`, paquete `fs_app`); su manual es `studio/README.md` | F5 planifica; Aplicar confirma con el recuento; casillas «Simulación» en Carpetas y Crear hardlinks |
| `script_proyect_tree/` | árbol de un proyecto en txt, md o json (`tree`); el modo «Proyectos» de la GUI lo ejecuta | `--dry-run` |
| `script_count_files_by_extension/` | recuento de archivos por extensión | solo lee |
| `script_create_folders_batch/` | carpetas en lote desde una lista | `-d` |
| `script_hardlinks-creator/` | enlaza por hardlink los archivos de contenido idéntico (SHA-256); la GUI importa su `lib/` | `--dry-run` |
| `script_hardlinks-detector/` | detecta y reporta hardlinks | solo lee sin `-o` ni `--report` |

**`script_hardlinks-creator` es crítico para el hub**: `web/scripts/sync-theme-pubs.sh --aplicar` lo usa (por
`FILESYSTEM_STUDIO_DIR` de `core/env.sh`) para compartir el tema de los 12 sitios por hardlinks (decisión del autor del
2026-10-08). Un cambio en su CLI se prueba allí antes de confirmarlo.

Lo común de los studios (la ventana de trabajo y sus paneles, las acciones, las tareas, la consola, los modelos, las
rutas por `core/env.py`) no se copia: es el paquete `gui_comun` del repo `gui-comun` (instalado o encontrado subiendo
carpetas), que aquí aportó en 2.1.0 el árbol `ArbolDatos` y el campo `CampoRuta`.

Nació el 2026-10-27 de la carpeta filesystem/ de gui-suites (la GUI) y de `scripts-linux` (las cinco herramientas), cada parte
con su historia (`docs/decisiones.md` §4). Es **público** desde el 06/12/2026 en
`github.com/achalmed/filesystem-studio`; el workspace conserva además su copia en bundles (`meta/respaldos`).

![El mapa del espacio ocupado, carpeta por carpeta](docs/figuras/filesystem-studio-mapa-oscuro.png)

![Duplicados: qué se repite y cuánto se recupera](docs/figuras/filesystem-studio-duplicados-claro.png)

![Enlaces duros: lo que comparte contenido en el disco](docs/figuras/filesystem-studio-enlaces-claro.png)

![Comparar dos carpetas](docs/figuras/filesystem-studio-comparar-oscuro.png)

Todas las capturas del proyecto, en [docs/capturas.md](docs/capturas.md).

## Uso

```bash
/usr/bin/python3 studio/main.py                               # la GUI (el Python del sistema, con Kirigami); --smoke la abre y la cierra
./install.sh                                                  # el acceso directo del menú de aplicaciones (-n simula)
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
| `studio/` | Filesystem Studio: `main.py`, `capturar.py`, `fs_app/` (aplicación, controladores, modelos, servicios, QML, recursos), `suite.yml`, README | a mano; `reports/` ignorado |
| `script_*/` | las cinco suites de terminal (patrón `main` + `config` + `lib`, `suite.yml`, README) | a mano; `archivos.txt`, `reports/` y `estructura.txt` ignorados |
| `tests/` | pytest: modelos y controladores sobre carpetas temporales, cada QML y `--smoke` con `/usr/bin/python3`, cada herramienta en simulación y las exclusiones del creador de hardlinks | a mano |
| `docs/decisiones.md` · `docs/reingenieria.md` · `docs/historial/` · `docs/figuras/` | por qué el repo es así; la arquitectura del laboratorio desde el 2026-11-02 y el diseño anterior; sus capturas (las de antes en `docs/figuras/antes/`) | a mano; `docs/README.md` por `core/docs.py indice` |
| `requirements.txt` | solo dice que el studio corre con los paquetes de apt del sistema (nada de pip) | a mano |

## Límite honesto

- **La GUI porta, no envuelve** (salvo la creación de hardlinks, que importa la `lib/` del creador, y el modo
  «Proyectos», que ejecuta `script_proyect_tree`): un cambio de comportamiento se hace en la herramienta y en el
  servicio de `studio/fs_app/services/` que la porta.
- Las demás limitaciones, en `studio/README.md`, en el README de cada herramienta y en `estado.md` §Por hacer.

## Licencia

[MIT](LICENSE).
