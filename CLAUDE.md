---
tipo: guia_ia
estado: activo
---
# CLAUDE.md — filesystem-studio

Guía para el asistente. Rige la del raíz (`~/Documents/CLAUDE.md`); aquí solo lo propio. `AGENTS.md` es un enlace
a este archivo. Léase antes: `estado.md`, `README.md`, `docs/rediseno.md` (el diseño del studio) y el README de lo que
se toque (`studio/README.md` o el de la herramienta).

## Reglas que no se negocian

- **`script_hardlinks-creator` lo usa el hub**: `web/scripts/sync-theme-pubs.sh` (línea `CREADOR=`, por
  `FILESYSTEM_STUDIO_DIR` de `core/env.sh`) enlaza con él el tema de los 12 sitios. No se renombra, no se mueve y no
  cambia su CLI (`--batch`, `--auto`, `--dry-run`, `-d`, `--no-color`) sin correr antes
  `web/scripts/sync-theme-pubs.sh` (simula) y `--verificar`; romper los hardlinks del tema es la regresión más cara
  de este repo. Compara por SHA-256 y solo enlaza contenido idéntico; `_extensions/` se excluye a propósito.
- **La GUI y su lógica viven juntas.** `studio/` es la GUI; las cinco `script_*/` son suites de terminal autónomas
  (patrón `main` + `config` + `lib`, `suite.yml`, README). La GUI las encuentra por la raíz de este repo
  (`studio/fs_app/utils/paths.py`, `BACKENDS`): si una se mueve, se toca ahí y nada más.
- **Los servicios portan, no envuelven** (`docs/decisiones.md` §1): un cambio de comportamiento se hace en la
  herramienta y en su servicio de `studio/fs_app/services/`, en el mismo commit. Excepciones: la creación de
  hardlinks importa `script_hardlinks-creator/lib/` y el árbol en modo «Proyectos» ejecuta `script_proyect_tree/main.sh`.
- **Lo común de los studios es de `gui-comun`** (repo `~/Documents/gui-comun`, paquete `gui_comun` 2.x): la ventana
  de trabajo y sus paneles (módulo QML `GuiComun`: `VentanaStudio`, `ArbolDatos`, `TablaDatos`, `PanelDetalles`,
  `CampoRuta`…), las acciones, las tareas, la consola, los modelos. Un arreglo ahí se hace en `gui-comun` y lo prueban
  los studios; aquí solo quedan `studio/fs_app/utils/paths.py` y lo propio.
- **Python no construye interfaz y QML no ejecuta procesos** (`gui-comun/docs/arquitectura-qml-kirigami.md` §4.2):
  los controladores (`studio/fs_app/controladores/`) exponen modelos, propiedades y `@Slot`; el QML
  (`studio/fs_app/qml/`) pinta y pide. Toda escritura pasa por `services/`; lo largo corre en `gui_comun.tareas` con
  progreso y cancelación. Cada operación existe una sola vez, en `studio/fs_app/aplicacion.py` (`Acciones`), y
  aparece en menú, barra, menú contextual y paleta desde ahí; «Ejecutar» (F5) simula o lee y «Aplicar» (Ctrl+Intro)
  escribe tras confirmar (regla 3 del workspace). Cero colores propios en QML; ningún nombre ni logotipo dentro.
- **Corre con el Python del sistema** (`/usr/bin/python3`: `main.py`, `install.sh`, el `.desktop`, `suite.yml`):
  su Qt es el que trae Kirigami. El PySide6 de Anaconda no sirve; nada de QtWidgets en el studio.
- **Nombres que despistan**: el árbol es `script_proyect_tree` (con esa grafía) y escribe `estructura.txt`, un
  derivado que no se versiona (D07).
- Repo **privado y sin remoto**: el autor decide si se publica; nunca se añade un remoto ni se empuja sin él.

## Cómo se verifica un cambio

```bash
# desde ~/Documents/filesystem-studio
tests/run.sh                                   # modelos y controladores sobre carpetas temporales; cada QML y --smoke con /usr/bin/python3; simulación de las herramientas
QT_QPA_PLATFORM=offscreen /usr/bin/python3 studio/main.py --smoke
/usr/bin/python3 studio/main.py                # en la sesión real (Wayland)
# desde ~/Documents
web/scripts/sync-theme-pubs.sh                 # si se tocó script_hardlinks-creator: simula y no escribe
web/scripts/sync-theme-pubs.sh --verificar     # 0 = sin deriva ni enlaces rotos
python3 core/archivos.py validar filesystem-studio
python3 core/suites.py validar
```

Con RAM limitada, la GUI se abre solo con `QT_QPA_PLATFORM=offscreen`; pytest nunca en `/tmp`.
