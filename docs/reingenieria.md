---
tipo: doc
estado: activo
forma: explicacion
titulo: "Reingeniería de Filesystem Studio (2026-11-02): diagnóstico del studio de la fase 5, referencias y la arquitectura de un laboratorio de sistemas de archivos"
creado: 2026-11-02
---
# Reingeniería de Filesystem Studio

Encargo del autor del 2026-11-02 (instrucción §3.2): una herramienta técnica de administración y análisis de archivos,
**no un clon de Git Studio ni de Dolphin**, que priorice la exploración jerárquica, los tamaños y extensiones, la
distribución del espacio, los duplicados, los hardlinks y enlaces simbólicos, la comparación de estructuras, las
operaciones masivas y los reportes de auditoría; toda escritura en seis pasos visibles (plan, afectados, conflictos,
ejecutar, verificar, informe), y la lógica de hardlinks del tema de los doce sitios intacta. Base común: `gui-comun` 3.0.
El diseño anterior (fase 5) está en `historial/rediseno.md`.

## 1. Diagnóstico (leído en `respaldo/antes-reingenieria-2026-11-02`)

![Antes: Filesystem Studio en la fase 5](figuras/antes/filesystem-studio-oscuro.png)

### 1.1 Visual y de interacción

- **Es Dolphin.** `studio/fs_app/qml/Main.qml` es una `VentanaStudio`: siete «herramientas» como filas de navegación a
  la izquierda, el resultado (árbol, tabla o texto) en el centro, un panel de detalles con opciones a la derecha y la
  consola abajo. Una carpeta de trabajo y siete listas; nada se ve: los tamaños son una columna de texto.
- **No hay visualización del espacio**: el componente `Distribucion` (retirado) eran barras de una lista; ni mapa de directorios
  (treemap/sunburst como Filelight, Baobab o WizTree) ni el tamaño acumulado de cada carpeta.

### 1.2 Funcional

- **Duplicados solo por nombre exacto**: «Crear hardlinks» busca copias de *un nombre* (`plan_links(…, filename)`), que
  es lo que necesita el tema de los sitios, pero no hay detección general de archivos duplicados por contenido.
- **Enlaces simbólicos, ignorados**: ninguna herramienta los lista ni detecta los rotos.
- **Sin comparación de estructuras** (carpeta A frente a B).
- **Las escrituras no muestran sus pasos**: Carpetas en lote y Crear hardlinks planifican (F5) y aplican (Ctrl+Intro)
  tras un diálogo con el recuento; no hay lista separada de conflictos, ni verificación posterior del resultado, ni
  informe de la operación (solo una línea en «Actividad»).
- **El análisis de extensiones cuenta pero no pesa**: `scanner_service` da archivos por extensión, no bytes.
- Lo que funciona y se conserva: explorar con propiedades y favoritas; el árbol de estructura (`script_proyect_tree`,
  `estructura.txt`); extensiones con exportación; carpetas en lote con importación y deshacer; detectar hardlinks con su
  reporte de auditoría y exportación CSV/JSON; crear hardlinks por nombre con el `_atomic_link` del creador; reportes.

### 1.3 Usabilidad y KDE

- F5 = «Ejecutar» la herramienta activa (simular o leer) y Ctrl+Intro = «Aplicar»: el mismo atajo cambia de sentido
  según la fila elegida a la izquierda.
- «Abrir en Dolphin» y «Abrir» son `subprocess.Popen(["xdg-open", …])` (`controladores/espacio.py:187,195`): no señalan
  el archivo; el manual igual (`aplicacion.py:139`).
- El selector de carpeta y el de importar (`Main.qml:297,302`) son `FolderDialog`/`FileDialog` con
  `replace("file://", "")`: con la `QGuiApplication` de 2.x, el diálogo de QML, y las rutas con espacio se rompían.
- Errores como texto en un `InlineMessage` («La detección falló: …»).

### 1.4 Riesgos

- **Los hardlinks del tema de los doce sitios** (`web/scripts/sync-theme-pubs.sh` llama a `script_hardlinks-creator`):
  el creador y su CLI no se tocan; se verifica con `sync-theme-pubs.sh --verificar` antes y después.
- **Recorrer carpetas grandes**: el análisis corre en una tarea cancelable, cuenta una sola vez cada inodo (como `du`)
  y no sigue enlaces simbólicos.
- **Escrituras sobre archivos reales**: unir duplicados con hardlinks reemplaza archivos por enlaces (si luego se edita
  uno, cambian todos): se explica en el plan, se confirma como escritura y se verifica por inodo.
- **Pruebas**: carpetas temporales; nunca `~/Documents` real.

## 2. Referencias

| aplicación | lo que resuelve | qué se toma |
|---|---|---|
| **Filelight** (KDE) | el espacio como anillos concéntricos; clic para entrar en una carpeta | ver el espacio de un vistazo y bajar de nivel con un clic |
| **Baobab** (Analizador de uso del disco) | a la izquierda el árbol con tamaño y porcentaje; a la derecha el gráfico; los dos sincronizados | el **árbol con tamaños** junto al **mapa**, elegir en uno elige en el otro |
| **WizTree / SpaceSniffer** | el *treemap*: cada archivo es un rectángulo de área proporcional, coloreado por tipo | el mapa de directorios cuadrado (*squarified*), coloreado por categoría de archivo |
| **Czkawka / dupeGuru** | duplicados por tamaño → hash parcial → hash completo; grupos con el espacio desperdiciado; acciones por grupo | la detección por contenido en tres fases, los grupos ordenados por desperdicio, «unir con hardlinks» |
| **FreeFileSync / Meld (carpetas)** | dos árboles lado a lado: solo a la izquierda, solo a la derecha, distintos, iguales | la comparación de estructuras con filtros por estado |

## 3. Arquitectura nueva

Sobre `VentanaBase`: una **carpeta de análisis** y **instrumentos** en la barra superior (no una navegación lateral):

```text
┌ menú ─────────────────────────────────────────────────────────────────────────────────────────────────────────┐
├ [carpeta ▾  ~/proyecto]  [Analizar F5]  │ Mapa · Extensiones · Duplicados · Enlaces · Comparar · Operaciones · Informes │
├ 12,4 GB · 48 210 archivos · 3 180 carpetas · 1,1 GB duplicados · 140 MB ahorrados por hardlinks · 3 enlaces rotos ┤
├ árbol con tamaño y % ──────┬ mapa del espacio (treemap de dos niveles; clic entra, migas para subir) ┬ inspector ┤
│ ▾ proyecto      12,4 GB    │ ┌───────────────┬──────────┬──────┐                                   │ datos     │
│   ▸ datos   8,1 GB  65 %   │ │ datos         │ videos   │ …    │                                   │ 8,1 GB    │
│   ▸ videos  2,0 GB  16 %   │ └───────────────┴──────────┴──────┘                                   │ mayores   │
└────────────────────────────┴────────────────────────────────────────────────────────────────────────┴───────────┘
```

- **Mapa**: el árbol de carpetas con tamaño, porcentaje y barra (Baobab) junto al *treemap* (WizTree) de la carpeta
  actual con dos niveles, coloreado por categoría (documentos, imágenes, código, datos, audio y vídeo, comprimidos,
  otros) con colores del tema; migas para subir; un inspector con lo mayor y la mezcla de tipos. Cada archivo y
  carpeta: abrir con su aplicación, **mostrar en Dolphin**, usar como carpeta de análisis.
- **Extensiones**: archivos **y bytes** por extensión y por categoría, con gráfico de barras (`Grafico` de la base).
- **Duplicados**: por contenido (tamaño → primeros 64 KiB → SHA-256), agrupados, con el espacio desperdiciado; los
  hardlinks ya existentes cuentan como una sola copia; «unir con hardlinks» (una operación de seis pasos).
- **Enlaces**: los conjuntos de hardlinks (la detección de antes, con su reporte de auditoría) y los enlaces
  simbólicos (destino, roto o no, si salen de la carpeta).
- **Comparar**: dos carpetas lado a lado (solo en A, solo en B, distinto, igual, mismo inodo), por tamaño y fecha o
  por contenido.
- **Operaciones**: carpetas en lote, crear hardlinks por nombre (la herramienta del tema) y unir duplicados, cada una en
  **seis pasos visibles**: 1 Plan · 2 Afectados · 3 Conflictos · 4 Ejecutar (con confirmación y su estado,
  `operacion="escritura"`) · 5 Verificar (aparte del éxito: cada carpeta existe, cada par comparte inodo) · 6 Informe
  (Markdown en la carpeta de reportes).
- **Informes**: el informe de auditoría de la carpeta (tamaños, tipos, duplicados, enlaces) en Markdown, la estructura
  (`script_proyect_tree`) y los reportes anteriores.
- **Atajos**: F5 analizar, Ctrl+O carpeta, Alt+↑ subir en el mapa, Ctrl+1…7 instrumentos, Ctrl+Mayús+C copiar ruta.

## 4. El resultado (capturas con la carpeta de muestra, `HOME` temporal)

| Mapa (Lliphi Oscuro) | Mapa (Lliphi Claro) |
|---|---|
| ![Mapa oscuro](figuras/filesystem-studio-mapa-oscuro.png) | ![Mapa claro](figuras/filesystem-studio-mapa-claro.png) |

| Extensiones | Duplicados | Enlaces |
|---|---|---|
| ![Extensiones](figuras/filesystem-studio-extensiones-claro.png) | ![Duplicados](figuras/filesystem-studio-duplicados-claro.png) | ![Enlaces](figuras/filesystem-studio-enlaces-claro.png) |

| Comparar | Operación: los conflictos (paso 3) | Informes |
|---|---|---|
| ![Comparar](figuras/filesystem-studio-comparar-oscuro.png) | ![Operación](figuras/filesystem-studio-operacion-oscuro.png) | ![Informes](figuras/filesystem-studio-informes-oscuro.png) |

Antes y después: la de antes (§1) era la tabla de Dolphin con siete herramientas en la navegación; la de ahora se
reconoce como un analizador de disco y de estructuras aunque se le quite el nombre. Las capturas se regeneran con
`studio/capturar.py --muestra` (`studio/muestra.py` crea la carpeta inventada).

**Los colores de las categorías** se derivan del acento del tema (su tono girado en séptimos): el esquema oscuro de
Lliphi solo trae rojo, naranja y verde entre sus colores semánticos, y con ellos documentos, datos y comprimidos salían
del mismo rojo.

## 5. Lo que queda fuera

- (Hecho el 2026-11-03, §6: quitar duplicados a la papelera, mover y renombrar en lote, los anillos y el análisis
  incremental.)
- Vigilar la carpeta en vivo (inotify) para actualizar sola: el incremental se pide (Mayús+F5); vigilar decenas de miles
  de carpetas cuesta descriptores y memoria, y el autor no lo pidió.

## 6. Lo que se añadió el 2026-11-03 (pendientes de la reingeniería)

Sobre `gui-comun` 3.1–4.0, que subió a la base los seis pasos (`PasosEscritura` + `gui_comun.pasos`, de este studio y
de Lliphi) y la paleta de categorías (`PaletaCategorica`, de `ColoresCategoria`): el `PasosOperacion` propio se
retiró, `ColoresCategoria` usa la de la base y `services/pasos.py` arma sus planes con el `Plan`, la verificación y el
informe comunes.

- **Anillos** (*sunburst*, como Filelight o Baobab) junto al mapa de rectángulos: cuatro niveles, cada segmento con la
  fracción de su padre, lo más pequeño junto y gris; clic entra, el centro sube. Lo calcula `analisis.anillos`.
- **Análisis incremental** (Mayús+F5): el análisis separa lo leído del disco (por carpeta, con su fecha) de las cuentas,
  que se rehacen en memoria (`totalizar`, cada inodo una vez); con un análisis anterior, una carpeta con la misma fecha
  conserva lo leído y solo se baja a sus subcarpetas. Límite honesto: un archivo editado en su sitio no cambia la
  fecha de su carpeta; para eso, **Reanalizar esta carpeta** (la rama entera) o el análisis completo (F5).
- **Quitar duplicados** a la papelera (`gio trash`), en seis pasos, confirmado como eliminación: se conserva la copia de
  ruta más corta; de las demás, todos los nombres de su inodo; un hardlink de la que se conserva se omite (no libera
  nada); sin `gio`, el plan queda bloqueado. Se verifica que cada una dejó su sitio y la conservada sigue.
- **Renombrar en lote** (expresión regular, `\1` y `{n}` con ceros) y **mover en lote** (a otra carpeta del mismo
  disco), con plan, conflictos (nombre no válido, destino ocupado, dos al mismo nombre, otro disco), verificación y
  **deshacer** (cada archivo vuelve si su nombre de antes sigue libre).
- El árbol del Mapa se **ordena por cabecera** (`ArbolDatos.ordenable`, con los tamaños crudos).
- `script_create_folders_batch` ya no crea la carpeta base al simular (era el `xfail` estricto de `tests/test_simulacion.py`).
