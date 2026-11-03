---
tipo: decision
titulo: "Decisiones de filesystem-studio"
estado: activo
genero: explicacion
---
# Decisiones de filesystem-studio

Por qué el repo es como es. Una entrada por decisión, con su fecha; lo pendiente está en `../estado.md` §Por hacer.
Las entradas anteriores al 2026-10-27 vienen de `scripts-linux/docs/decisiones.md` (§1.3, §2.1–§2.5) y de
`gui-suites`, y se resumen aquí con su fecha de origen.

**1. La GUI porta, no envuelve** (2026-07-13, en `scripts-linux` §2.2). Para tener progreso, cancelación y datos
estructurados, los servicios de `studio/fs_app/services/` reescriben en Python la lógica de las herramientas, con dos
excepciones: la creación de hardlinks importa la `lib/` de `script_hardlinks-creator` y el árbol en modo «Proyectos»
ejecuta el `main.sh` de `script_proyect_tree`. Consecuencia: un cambio de comportamiento se hace en la herramienta y
en el servicio que la porta.

**2. Sin derivados de árbol en git** (2026-09-20, en `scripts-linux` §1.3). `estructura.txt`, que escribe
`script_proyect_tree`, es un derivado que la normativa no admite dentro de un repo (D07): queda ignorado.

**3. Lo común de los studios, una sola vez** (2026-10-06, ola 4; en `core` desde el 2026-10-27). Filesystem Studio
y Git Studio llevaban copias idénticas del cargador de `.ui`, los temas, el formato, los workers y la consola
integrada; en la ola 4 pasaron a la carpeta comun/ de gui-suites y el 2026-10-27 al paquete gui_comun de core (py-common), que importan los
tres studios; desde el 2026-10-31 es el repo propio `../gui-comun`.

**4. Cada studio, un proyecto con su GUI y su lógica** (2026-10-27, pedido del autor del 2026-10-25). Filesystem
Studio deja `gui-suites` y sus cinco herramientas dejan `scripts-linux`: el repo nuevo une un clon filtrado de cada
uno (`git filter-repo`: la GUI desde `filesystem/`, renombrada a `studio/`; las herramientas con sus rutas viejas
`scripts_filesystem_studio/`, `filesystem-studio/`, `script_gestor_hardlinks/` y los dos `.sh` de la raíz) por un
merge sin historia común, así que `git log` muestra la historia de cada parte. La GUI encuentra las herramientas por
la raíz del repo y no por `SCRIPTS_LINUX`, que sale de `core/env.sh` sin lector (N 5.19); el hub encuentra el creador de
hardlinks por `FILESYSTEM_STUDIO_DIR`, que entra con ese consumidor. Etiqueta previa en los repos de origen:
`antes-studios-independientes-2026-10-27`; propuesta en
`meta/programa/08-mantenimiento/studios-independientes-2026-10-27.md`.

**5. Un espacio de trabajo QML + Kirigami con una carpeta de trabajo y siete herramientas** (2026-11-02;
`docs/historial/rediseno.md`, fase 5 de la modernización de la familia sobre el diseño que el autor aprobó con el piloto Git
Studio). La GUI de Widgets (siete páginas con barra lateral y marca, tablero «Inicio» con cifras y mosaicos) se
reescribe como una sola ventana sobre `GuiComun.VentanaStudio` (`gui-comun` 2.1): la carpeta de trabajo en la barra,
las herramientas y las favoritas en la navegación, el resultado en el centro (`ArbolDatos`, `TablaDatos` o texto),
opciones y selección en los detalles, la salida y la actividad abajo. «Usar en…» desaparece porque todas las
herramientas comparten la carpeta; «Inicio» se reparte entre la barra de estado, la navegación, el panel inferior y
Reportes. **F5 simula y muestra el plan; Ctrl+Intro aplica tras confirmar con el recuento** (regla 3 del workspace;
Carpetas creaba de verdad por defecto). El explorador usa un modelo perezoso propio (`os.scandir`): en PySide6
`QFileSystemModel` vive en QtWidgets y el studio ya no lo importa. Idioma, tema, tamaño de iconos e hilos salen del
diálogo de preferencias (no hacían nada; las claves quedan en el archivo). El reporte de auditoría de hardlinks se
genera en una tarea y se guarda en la carpeta de reportes (N-16). Nada cambia en `script_hardlinks-creator` ni en su
CLI (decisión 2026-10-08: el tema de los 12 sitios). Lo que el marco necesitó (`ArbolDatos`, `CampoRuta`,
`ModeloTabla`, `ModeloArbol`, anchos de columna recordados) es de `gui-comun` 2.1.0. El studio corre con
`/usr/bin/python3`: el Qt del sistema es el que trae Kirigami.
