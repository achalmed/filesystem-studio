---
tipo: guia_ia
estado: activo
---
# CLAUDE.md — filesystem-studio

Guía para el asistente. Rige la del raíz (`~/Documents/CLAUDE.md`); aquí solo lo propio. `AGENTS.md` es un enlace
a este archivo. Léase antes: `estado.md`, `README.md`, `docs/reingenieria.md` (la arquitectura del studio desde el
2026-11-02; `docs/historial/rediseno.md` es la anterior) y el README de lo que se toque (`studio/README.md` o el de la herramienta).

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
- **Lo común de los studios es de `gui-comun`** (repo `~/Documents/gui-comun`, paquete `gui_comun` 3.x): la ventana
  base (`VentanaBase`), `ArbolDatos`, `TablaDatos`, `Grafico`, `CampoRuta`, los diálogos de KDE, `escritorio`
  (Dolphin), los errores presentables, las acciones con su estado, las tareas, la consola, los modelos. Un arreglo ahí
  se hace en `gui-comun` y lo prueban los studios; aquí solo queda lo propio del laboratorio.
- **La frontera con `pichay`** (decisión del autor, 2026-12-07): **el espacio en disco es de Pichay**, que lo
  retira por timer (cachés, paquetes por versión, runtimes de flatpak, papelera y revisiones de snaps). Este repo
  se queda como laboratorio de **archivos y enlaces**. En consecuencia: **aquí no entra ningún limpiador ni ningún
  timer**, y los instrumentos de espacio que hoy están aquí —el mapa de anillos, las extensiones y
  `studio/fs_app/services/analisis.py`— se van a Pichay cuando tenga ventana. **`duplicados` NO se va**: existe para alimentar a
  `hardlinks` (`studio/fs_app/controladores/hardlinks.py` busca duplicados por SHA-256 para enlazarlos), que es el oficio de
  este repo y del que depende el hub.
- **Es un laboratorio, no un explorador** (`docs/reingenieria.md`): una carpeta de análisis y ocho instrumentos. **La
  forma propia (la que aprobó el autor, `docs/decisiones.md` §6), como Filelight**: mandan los anillos del espacio
  (tocar uno entra en esa carpeta), arriba la ruta como migas, a la derecha lo más pesado con su barra del color de su
  segmento, abajo la operación en sus seis pasos (`BandaOperacion`), duplicados y hardlinks como vistas propias; no se
  homogeneiza con los demás studios. **Toda escritura va en seis pasos** (`studio/fs_app/services/pasos.py`,
  `studio/fs_app/controladores/operacion.py`): planear, simular (afectados y conflictos), respaldar (con qué se vuelve
  atrás), aplicar (confirmado, `operacion="escritura"`), verificar (en el disco, aparte del éxito, con su informe),
  deshacer. F5 solo lee. El análisis cuenta cada inodo una vez y no excluye nada.
- **Python no construye interfaz y QML no ejecuta procesos** (`gui-comun/docs/arquitectura-qml-kirigami.md` §4.2):
  los controladores (`studio/fs_app/controladores/`) exponen modelos, propiedades y `@Slot`; el QML
  (`studio/fs_app/qml/`) pinta y pide. Toda escritura pasa por `services/`; lo largo corre en `gui_comun.tareas` con
  progreso y cancelación. Cada operación existe una sola vez, en `studio/fs_app/aplicacion.py` (`Acciones`), con su
  estado, y aparece en menú y paleta desde ahí; F5 analiza y Ctrl+Intro aplica (el paso 4) tras confirmar (regla 3 del
  workspace). Cero colores propios en QML: los anillos y las categorías, de `PaletaCategorica`
  de gui-comun (`ColoresCategoria.qml`); el verde del studio solo en el icono del lanzador y «Acerca de»; ningún nombre
  ni logotipo dentro. Los avisos sin decisión, a las notificaciones de KDE (`ventana.notificar`).
- **Corre con el Python del sistema** (`/usr/bin/python3`: `main.py`, `install.sh`, el `.desktop`, `suite.yml`):
  su Qt es el que trae Kirigami. El PySide6 de Anaconda no sirve; nada de QtWidgets en el studio.
- **Nombres que despistan**: el árbol es `script_proyect_tree` (con esa grafía) y escribe `estructura.txt`, un
  derivado que no se versiona (D07).
- Repo **público** (`achalmed/filesystem-studio`) desde el 2026-12-06, por decisión del autor; antes privado y sin
  remoto. Licencia **MIT** (`LICENSE`, 2026-12-07), la misma de `gui-comun` y de la familia de los
  studios. Nada del despacho ni de un cliente entra aquí (regla 7 del `CLAUDE.md` raíz). Pendiente del
  autor: la guarda que usa `muyu` (`scripts/escanear.py`).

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

Con RAM limitada, la GUI se abre solo con `QT_QPA_PLATFORM=offscreen`; pytest nunca en `/tmp`. Capturas, con la
carpeta de muestra y `HOME` temporal: `/usr/bin/python3 studio/capturar.py docs/figuras/x.png --muestra --instrumento mapa`
(`--esquema <.colors>` elige también el tema de Kvantum a juego). El creador de hardlinks importa `core/py-common`
subiendo carpetas: en un worktree fuera de `~/Documents`, las pruebas necesitan un `core` alcanzable desde arriba.
