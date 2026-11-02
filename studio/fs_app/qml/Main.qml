// Main.qml — Filesystem Studio: una carpeta de trabajo y siete herramientas en un espacio de trabajo al estilo
// Dolphin/Kate sobre GuiComun.VentanaStudio. Navegación (herramientas y favoritas) · centro (el resultado de la
// herramienta: árbol, tabla o texto) · detalles (opciones y selección) · panel inferior (Salida, Registro, Actividad) ·
// barra de estado. Ninguna llamada al disco aquí: todo lo hacen los controladores de Python (studio.*).
import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as QQC2
import QtQuick.Dialogs
import org.kde.kirigami as Kirigami
import GuiComun
import "componentes"

VentanaStudio {
    id: ventana

    readonly property var espacio: studio.espacio
    readonly property var registro: studio.acciones
    readonly property string herramienta: espacio.herramienta
    readonly property int indice: espacio.indiceHerramienta

    title: espacio.nombreCarpeta + " — Filesystem Studio"
    acciones: registro
    tareas: studio.tareas
    consola: studio.consola
    descripcion: descripcionStudio
    autor: "Edison Achalma (@achalmed)"
    resumen: espacio.resumen
    contexto: espacio.contexto
    claveAjustes: "ventana"

    function accion(nombre) { return registro.accion(nombre) }
    function vistaActual() { return centro.children[ventana.indice] }
    function arbolActual() { const v = vistaActual(); return v && v.expandirTodo !== undefined ? v : null }
    function modeloActual() { const v = vistaActual(); return v ? v.modelo : null }
    function irAPestana(i) { ventana.mostrarDetalles = true; const d = detalles.children[ventana.indice]; if (d) d.pestanaActual = i }

    // ------------------------------------------------------------------ lo que Python pide a la interfaz
    Connections {
        target: studio.interfaz
        function onPedir(nombre, datos) {
            switch (nombre) {
            case "carpeta": selectorCarpeta.currentFolder = "file://" + espacio.carpeta; selectorCarpeta.open(); break
            case "filtrar": filtro.forceActiveFocus(); filtro.selectAll(); break
            case "seleccionar_todo": { const v = vistaActual(); if (v && v.seleccionarTodo) v.seleccionarTodo(); break }
            case "seleccionar_fila": { const v = vistaActual(); if (v && v.seleccionarFila) v.seleccionarFila(datos.fila, true); break }
            case "importar": selectorLista.currentFolder = "file://" + espacio.carpeta; selectorLista.open(); break
            case "exportar": ventana.exportar(); break
            case "aplicar": dialogoAplicar.abrir(); break
            case "proyectos": espacio.fijarHerramienta("arbol"); irAPestana(1); break
            case "propiedades": irAPestana(0); break
            case "expandir": { const a = arbolActual(); if (a) a.expandirTodo(-1); break }
            case "contraer": { const a = arbolActual(); if (a) a.contraerTodo(); break }
            case "reporte_abrir": studio.reportes.abrir(studio.reportes.filaActual); break
            case "reporte_carpeta": studio.reportes.abrirCarpeta(studio.reportes.filaActual); break
            case "reporte_quitar": studio.reportes.quitar(studio.reportes.filaActual); break
            case "paleta": ventana.paleta.abrir(datos.texto || ""); break
            }
        }
    }
    Connections { target: espacio; function onAviso(texto, tipo) { ventana.mensajes.mostrar(texto, tipo) } }
    Connections { target: studio.arbol; function onAviso(texto, tipo) { ventana.mensajes.mostrar(texto, tipo) } }
    Connections { target: studio.extensiones; function onAviso(texto, tipo) { ventana.mensajes.mostrar(texto, tipo) } }
    Connections { target: studio.carpetas; function onAviso(texto, tipo) { ventana.mensajes.mostrar(texto, tipo) } }
    Connections { target: studio.reportes; function onAviso(texto, tipo) { ventana.mensajes.mostrar(texto, tipo) } }
    Connections {
        target: studio.hardlinks
        function onAviso(texto, tipo) { ventana.mensajes.mostrar(texto, tipo) }
        function onReporteCambiado() { studio.reportes.recargar(); espacio.fijarHerramienta("reportes"); tablaReportes.seleccionarFila(0, true); ventana.mostrarDetalles = true }
    }
    Connections { target: espacio; function onHerramientaCambiada() { filtro.text = ""; navegacion.actual = Qt.binding(() => ventana.herramienta) } }

    // ------------------------------------------------------------------ barra: la carpeta de trabajo y el filtro
    herramientasExtra: [
        CampoRuta {
            id: campoCarpeta
            Layout.preferredWidth: Kirigami.Units.gridUnit * 22
            texto: espacio.carpeta
            titulo: "Carpeta de trabajo"
            nombreAccesible: "Carpeta de trabajo"
            onAceptada: t => { const e = espacio.fijarCarpeta(t); if (e) ventana.mensajes.mostrar(e, "error"); else campoTexto.text = espacio.carpeta }
            Connections { target: espacio; function onCarpetaCambiada() { campoCarpeta.texto = espacio.carpeta } }
        },
        BotonAccion { accion: ventana.accion("archivo.subir"); conTexto: false },
        Kirigami.SearchField {
            id: filtro
            Layout.preferredWidth: Kirigami.Units.gridUnit * 11
            placeholderText: "Filtrar (Ctrl+F)"
            enabled: { const m = modeloActual(); return m !== null && m !== undefined && m.filtrar !== undefined }
            onTextChanged: { const m = modeloActual(); if (m && m.filtrar) m.filtrar(text) }
            Keys.onEscapePressed: { text = ""; const v = vistaActual(); if (v) v.forceActiveFocus() }
            Accessible.name: "Filtrar"
        }
    ]

    // ------------------------------------------------------------------ navegación: herramientas y favoritas
    navegacion: PanelNavegacion {
        id: navegacion
        actual: ventana.herramienta
        secciones: [
            { titulo: "Herramientas", filas: espacio.herramientas },
            { titulo: "Favoritas", filas: espacio.favoritas }
        ]
        onElegida: nombre => {
            if (nombre.startsWith("fav:")) { const e = espacio.fijarCarpeta(nombre.substring(4)); if (e) ventana.mensajes.mostrar(e, "error") }
            else espacio.fijarHerramienta(nombre)
            actual = Qt.binding(() => ventana.herramienta)
        }
    }

    // ------------------------------------------------------------------ centro: el resultado de la herramienta
    centro: StackLayout {
        id: centro
        currentIndex: ventana.indice

        ArbolDatos {                                              // 0 · Explorar
            id: arbolExplorar
            modelo: studio.explorador.modelo
            umbralEstrecho: Kirigami.Units.gridUnit * 30
            mensajeVacio: "La carpeta está vacía" + (studio.explorador.ocultos ? "" : " (o solo tiene archivos ocultos: Alt+.)")
            iconoVacio: "folder"
            columnas: [
                { ancho: 0, minimo: 14, conIcono: true },
                { ancho: 6, alinear: "derecha", secundaria: true },
                { ancho: 11, secundaria: true, estrecho: true },
                { ancho: 9, secundaria: true, estrecho: true }
            ]
            onActivada: indice => studio.explorador.activar(indice)
            onFilaActualCambiada: fila => studio.explorador.seleccionar(fila >= 0 ? indiceDe(fila) : null)
            menuContextual: MenuAcciones {
                acciones: ventana.registro
                conAtajos: false
                elementos: [
                    { tipo: "accion", nombre: "explorar.abrir" }, { tipo: "accion", nombre: "explorar.usar" }, { tipo: "accion", nombre: "explorar.propiedades" },
                    { tipo: "separador" },
                    { tipo: "accion", nombre: "archivo.dolphin" }, { tipo: "accion", nombre: "archivo.terminal" }, { tipo: "accion", nombre: "archivo.copiar" },
                    { tipo: "separador" },
                    { tipo: "accion", nombre: "explorar.favorita" }
                ]
            }
        }
        VistaTexto {                                              // 1 · Árbol
            texto: studio.arbol.texto
            mensajeVacio: "Pulsa F5 para ver el árbol de " + espacio.nombreCarpeta + "; Ctrl+Intro lo guarda como " + (studio.arbol.formato === "txt" ? "estructura.txt" : "estructura." + studio.arbol.formato)
            iconoVacio: "view-list-tree"
        }
        TablaDatos {                                              // 2 · Extensiones
            id: tablaExtensiones
            modelo: studio.extensiones.modelo
            claveAjustes: "extensiones"
            mensajeVacio: "Pulsa F5 para contar los archivos de " + espacio.nombreCarpeta + " por extensión"
            iconoVacio: "office-chart-bar"
            columnas: [
                { ancho: 0, minimo: 8, conIcono: true },
                { ancho: 6, alinear: "derecha", mono: true },
                { ancho: 7, alinear: "derecha" },
                { ancho: 6, alinear: "derecha", secundaria: true }
            ]
            onOrdenar: (columna, descendente) => studio.extensiones.modelo.ordenar(columna, descendente)
            onFilaActualCambiada: fila => studio.extensiones.fijarFila(fila)
            onActivada: fila => ventana.irAPestana(2)
            menuContextual: MenuAcciones { acciones: ventana.registro; conAtajos: false; elementos: [{ tipo: "accion", nombre: "herr.exportar" }, { tipo: "accion", nombre: "editar.todo" }] }
        }
        TablaDatos {                                              // 3 · Carpetas en lote: el plan
            modelo: studio.carpetas.plan
            claveAjustes: "carpetas"
            umbralEstrecho: Kirigami.Units.gridUnit * 30
            mensajeVacio: "Escribe la lista de carpetas en Opciones (o impórtala con Ctrl+I): el plan aparece aquí sin tocar el disco"
            iconoVacio: "folder-new"
            columnas: [
                { ancho: 0, minimo: 10 },
                { ancho: 8, semantica: true, conIcono: true },
                { ancho: 12, secundaria: true, estrecho: true }
            ]
            menuContextual: MenuAcciones { acciones: ventana.registro; conAtajos: false; elementos: [{ tipo: "accion", nombre: "herr.ejecutar" }, { tipo: "accion", nombre: "herr.aplicar" }, { tipo: "accion", nombre: "herr.deshacer" }] }
        }
        ArbolDatos {                                              // 4 · Detectar hardlinks
            modelo: studio.hardlinks.deteccion
            expandirAlCargar: 1
            umbralEstrecho: Kirigami.Units.gridUnit * 30
            mensajeVacio: "Pulsa F5 para detectar los hardlinks de " + espacio.nombreCarpeta
            iconoVacio: "link"
            columnas: [
                { ancho: 0, minimo: 14, conIcono: true, semantica: true },
                { ancho: 6, alinear: "derecha", mono: true, secundaria: true },
                { ancho: 5, alinear: "derecha" },
                { ancho: 6, alinear: "derecha" },
                { ancho: 6, alinear: "derecha", estrecho: true }
            ]
            onFilaActualCambiada: fila => studio.hardlinks.seleccionarDeteccion(fila >= 0 ? indiceDe(fila) : null)
            onActivada: indice => ventana.irAPestana(1)
            menuContextual: menuHardlinks
        }
        ArbolDatos {                                              // 5 · Crear hardlinks: el plan
            modelo: studio.hardlinks.plan
            expandirAlCargar: -1
            mensajeVacio: "Indica el nombre exacto del archivo en Opciones y pulsa F5: el plan de enlaces aparece aquí sin tocar el disco"
            iconoVacio: "insert-link"
            columnas: [
                { ancho: 0, minimo: 14, conIcono: true },
                { ancho: 12, semantica: true }
            ]
            onFilaActualCambiada: fila => studio.hardlinks.seleccionarPlan(fila >= 0 ? indiceDe(fila) : null)
            onActivada: indice => ventana.irAPestana(1)
            menuContextual: menuHardlinks
        }
        TablaDatos {                                              // 6 · Reportes
            id: tablaReportes
            modelo: studio.reportes.modelo
            claveAjustes: "reportes"
            umbralEstrecho: Kirigami.Units.gridUnit * 30
            mensajeVacio: "Todavía no hay reportes: cada herramienta guarda aquí lo que exporta o genera"
            iconoVacio: "view-list-details"
            columnas: [
                { ancho: 10, secundaria: true },
                { ancho: 8 },
                { ancho: 0, minimo: 12, conIcono: true },
                { ancho: 14, secundaria: true, estrecho: true }
            ]
            onFilaActualCambiada: fila => studio.reportes.fijarFila(fila)
            onActivada: fila => studio.reportes.abrir(studio.reportes.modelo.filaOrigen(fila))
            onSuprimir: studio.reportes.quitar(studio.reportes.filaActual)
            menuContextual: MenuAcciones {
                acciones: ventana.registro
                conAtajos: false
                elementos: [{ tipo: "accion", nombre: "reporte.abrir" }, { tipo: "accion", nombre: "reporte.carpeta" }, { tipo: "separador" },
                            { tipo: "accion", nombre: "herr.exportar" }, { tipo: "separador" }, { tipo: "accion", nombre: "reporte.quitar" }]
            }
        }
    }
    MenuAcciones {
        id: menuHardlinks
        acciones: ventana.registro
        conAtajos: false
        elementos: [{ tipo: "accion", nombre: "archivo.dolphin" }, { tipo: "accion", nombre: "archivo.terminal" }, { tipo: "accion", nombre: "archivo.copiar" },
                    { tipo: "separador" }, { tipo: "accion", nombre: "ver.expandir" }, { tipo: "accion", nombre: "ver.contraer" }]
    }

    // ------------------------------------------------------------------ detalles: opciones y selección por herramienta
    detalles: StackLayout {
        id: detalles
        property int anchoPreferido: Kirigami.Units.gridUnit * 24
        property int anchoMinimo: Kirigami.Units.gridUnit * 18
        currentIndex: ventana.indice

        PanelDetalles {                                           // 0 · Explorar
            titulo: "Explorar"; subtitulo: espacio.carpeta; icono: "folder-open"
            accionesCabecera: [ventana.accion("archivo.dolphin"), ventana.accion("archivo.terminal")]
            pestanas: [{ titulo: "Selección" }]
            Propiedades {}
        }
        PanelDetalles {                                           // 1 · Árbol
            titulo: "Árbol"; subtitulo: espacio.carpeta; icono: "view-list-tree"
            pestanas: [{ titulo: "Opciones" }, { titulo: "Proyectos" }]
            OpcionesArbol {}
            OpcionesProyectos {}
        }
        PanelDetalles {                                           // 2 · Extensiones
            titulo: "Extensiones"; subtitulo: espacio.carpeta; icono: "office-chart-bar"
            pestanas: [{ titulo: "Opciones" }, { titulo: "Distribución", contador: studio.extensiones.distribucion.filas }, { titulo: "Selección" }]
            OpcionesExtensiones {}
            Distribucion {}
            SeleccionExtension {}
        }
        PanelDetalles {                                           // 3 · Carpetas en lote
            titulo: "Carpetas en lote"; subtitulo: espacio.carpeta; icono: "folder-new"
            pestanas: [{ titulo: "Opciones" }]
            OpcionesCarpetas {}
        }
        PanelDetalles {                                           // 4 · Detectar hardlinks
            titulo: "Detectar hardlinks"; subtitulo: espacio.carpeta; icono: "link"
            pestanas: [{ titulo: "Opciones" }, { titulo: "Selección" }]
            OpcionesDetectar {}
            SeleccionHardlink {}
        }
        PanelDetalles {                                           // 5 · Crear hardlinks
            titulo: "Crear hardlinks"; subtitulo: espacio.carpeta; icono: "insert-link"
            pestanas: [{ titulo: "Opciones" }, { titulo: "Selección" }]
            OpcionesCrear {}
            SeleccionHardlink {}
        }
        PanelDetalles {                                           // 6 · Reportes
            titulo: "Reportes"; subtitulo: studio.reportes.datos(studio.reportes.filaActual).ruta || ""; icono: "view-list-details"
            accionesCabecera: [ventana.accion("reporte.abrir"), ventana.accion("reporte.carpeta")]
            pestanas: [{ titulo: "Selección" }]
            SeleccionReporte {}
        }
    }

    // ------------------------------------------------------------------ panel inferior
    inferior: PanelInferior {
        consola: studio.consola
        extras: [{ titulo: "Actividad", componente: compActividad }]
    }
    Component { id: compActividad; ListaActividad {} }

    // ------------------------------------------------------------------ diálogos
    FolderDialog {
        id: selectorCarpeta
        title: "Carpeta de trabajo"
        onAccepted: { const e = espacio.fijarCarpeta(selectedFolder.toString().replace("file://", "")); if (e) ventana.mensajes.mostrar(e, "error") }
    }
    FileDialog {
        id: selectorLista
        title: "Importar lista de carpetas"
        nameFilters: ["Listas (*.txt *.csv *.md *.markdown)", "Todos (*)"]
        onAccepted: { const e = studio.carpetas.importar(selectedFile.toString().replace("file://", "")); if (e) ventana.mensajes.mostrar(e, "error") }
    }
    FileDialog {
        id: selectorExportar
        title: "Exportar"
        fileMode: FileDialog.SaveFile
        property var formatos: []                      // [{nombre, filtro}] en el orden de nameFilters
        property var alAceptar: null
        function formato() { const i = Math.max(0, selectedNameFilter.index); return formatos[i] ? formatos[i].nombre : "" }
        onAccepted: if (alAceptar) alAceptar(selectedFile.toString().replace("file://", ""), formato())
    }
    function exportar() {
        const s = selectorExportar
        switch (ventana.herramienta) {
        case "arbol":
            s.formatos = [{ nombre: studio.arbol.formato }]; s.nameFilters = studio.arbol.filtrosExportar
            s.currentFile = "file://" + studio.arbol.rutaSugerida()
            s.alAceptar = (ruta, fmt) => studio.arbol.exportar(ruta); break
        case "extensiones":
            if (!studio.extensiones.hayDatos) { ventana.mensajes.mostrar("No hay resultados que exportar: escanea primero (F5).", "informacion"); return }
            s.formatos = studio.extensiones.formatos; s.nameFilters = s.formatos.map(f => f.filtro)
            s.currentFile = "file://" + studio.extensiones.rutaSugerida(s.formatos[0].nombre)
            s.alAceptar = (ruta, fmt) => { const e = studio.extensiones.exportar(ruta, fmt); if (e) ventana.mensajes.mostrar(e, "error") }; break
        case "detectar":
            if (!studio.hardlinks.hayDeteccion) { ventana.mensajes.mostrar("No hay detección que exportar: detecta primero (F5).", "informacion"); return }
            s.formatos = [{ nombre: "csv" }, { nombre: "json" }]; s.nameFilters = ["CSV (*.csv)", "JSON (*.json)"]
            s.currentFile = "file://" + studio.hardlinks.rutaSugeridaDeteccion("csv")
            s.alAceptar = (ruta, fmt) => { const e = studio.hardlinks.exportarDeteccion(ruta, fmt); if (e) ventana.mensajes.mostrar(e, "error") }; break
        case "reportes": {
            const fila = studio.reportes.filaActual
            if (fila < 0 || !studio.reportes.esMarkdown(fila)) { ventana.mensajes.mostrar("Selecciona un reporte en Markdown para convertirlo a HTML o PDF.", "informacion"); return }
            s.formatos = [{ nombre: "html" }, { nombre: "pdf" }, { nombre: "md" }]; s.nameFilters = ["HTML (*.html)", "PDF (*.pdf)", "Markdown (*.md)"]
            s.currentFile = "file://" + studio.reportes.rutaSugerida(fila, "html")
            s.alAceptar = (ruta, fmt) => { const e = studio.reportes.exportar(fila, ruta, fmt); if (e) ventana.mensajes.mostrar(e, "error") }; break }
        default:
            ventana.mensajes.mostrar("Esta herramienta no exporta nada: el resultado está en la vista.", "informacion"); return
        }
        s.open()
    }
    Kirigami.PromptDialog {
        id: dialogoAplicar
        standardButtons: Kirigami.Dialog.Cancel
        property string verbo: "Aplicar"
        customFooterActions: [Kirigami.Action { text: dialogoAplicar.verbo; icon.name: ventana.accion("herr.aplicar").icono; onTriggered: { dialogoAplicar.aplicar(); dialogoAplicar.close() } }]
        function abrir() {
            switch (ventana.herramienta) {
            case "arbol":
                title = "Guardar la estructura"; verbo = "Guardar"
                subtitle = "Se escribirá " + (studio.arbol.formato === "txt" ? "estructura.txt" : "estructura." + studio.arbol.formato) + " dentro de\n" + espacio.carpeta + "\n(si existe, se reemplaza)."; break
            case "carpetas":
                if (!studio.carpetas.puedeAplicar) { ventana.mensajes.mostrar("Nada que crear: planifica primero (F5) una lista con carpetas nuevas.", "informacion"); return }
                title = studio.carpetas.simulacion ? "Simular la creación de carpetas" : "Crear las carpetas"; verbo = studio.carpetas.simulacion ? "Simular" : "Crear"
                subtitle = "Se crearán " + studio.carpetas.seCrearan + " carpeta(s) dentro de\n" + espacio.carpeta + (studio.carpetas.simulacion ? "\n\nSolo simulación: nada se escribe." : ""); break
            case "crear":
                if (!studio.hardlinks.puedeAplicar) { ventana.mensajes.mostrar("Nada que enlazar: busca duplicados primero (F5).", "informacion"); return }
                title = studio.hardlinks.simulacion ? "Simular la creación de hard links" : "Crear los hard links"; verbo = studio.hardlinks.simulacion ? "Simular" : "Enlazar"
                subtitle = "Se sustituirán " + studio.hardlinks.seEnlazaran + " copia(s) de «" + studio.hardlinks.nombre + "» por hard links (enlace atómico) dentro de\n" + espacio.carpeta + (studio.hardlinks.simulacion ? "\n\nSolo simulación: nada se escribe." : ""); break
            default: return
            }
            open()
        }
        function aplicar() {
            switch (ventana.herramienta) {
            case "arbol": studio.arbol.aplicar(); break
            case "carpetas": studio.carpetas.aplicar(); break
            case "crear": studio.hardlinks.aplicar(); break
            }
        }
    }
    dialogoAjustes: DialogoAjustesStudio {}
}
