// VistaMapa — el instrumento principal, con la forma aprobada el 2026-11-18 (como Filelight): mandan los **anillos del
// espacio** de la carpeta actual (sunburst; tocar un anillo entra en esa carpeta, el centro sube) y, a la derecha, **lo
// más pesado** de mayor a menor con su barra, del mismo color que su segmento del primer anillo. La ruta, como migas,
// está arriba en la ventana (Main.qml). Lo de antes sigue a mano: el espacio en rectángulos (treemap, como WizTree),
// colorear por tipo de archivo con su leyenda y el árbol de carpetas con tamaño y porcentaje (plegado por omisión;
// ordenable por cabecera). Los archivos se eligen y tienen su menú (abrir, Dolphin, copiar).
import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as QQC2
import QtCore
import org.kde.kirigami as Kirigami
import GuiComun

QQC2.SplitView {
    id: raiz

    property var laboratorio
    property string elegido: ""
    property string forma: "anillos"                // anillos · rectangulos
    property string modo: "carpeta"                 // el color de los anillos: carpeta (como Filelight) · tipo
    property bool conArbol: false                   // el árbol de carpetas a la izquierda
    readonly property ColoresCategoria colores: ColoresCategoria {}
    readonly property bool porCarpeta: forma === "anillos" && modo === "carpeta"
    Settings { category: "mapa"; property alias vista: raiz.forma; property alias modo: raiz.modo; property alias arbol: raiz.conArbol }
    orientation: Qt.Horizontal

    function elegir(ruta, carpeta) { if (carpeta) laboratorio.irA(ruta); else raiz.elegido = ruta }
    // el color de la barra de una fila de lo más pesado: el de su segmento (por carpeta) o el de su tipo
    function colorFila(rama, carpeta, categoria) {
        if (porCarpeta) return anillos.colorRama(rama)
        return carpeta ? Kirigami.Theme.highlightColor : colores.color(categoria)
    }

    ArbolDatos {
        id: arbol
        visible: raiz.conArbol
        QQC2.SplitView.preferredWidth: Kirigami.Units.gridUnit * 18
        QQC2.SplitView.minimumWidth: Kirigami.Units.gridUnit * 12
        modelo: raiz.laboratorio.arbol
        expandirAlCargar: 1
        ordenable: true
        mensajeVacio: "Sin analizar: F5"
        iconoVacio: "folder"
        columnas: [{ ancho: 0, minimo: 8, conIcono: true }, { ancho: 4.5, alinear: "derecha", mono: true }, { ancho: 3.5, alinear: "derecha", secundaria: true }, { ancho: 3.5, alinear: "derecha", secundaria: true, estrecho: true }]
        onFilaActualCambiada: fila => { const r = raiz.laboratorio.rutaArbol(arbol.indiceDe(fila)); if (r) raiz.laboratorio.irA(r) }
    }

    ColumnLayout {
        QQC2.SplitView.fillWidth: true
        spacing: 0
        QQC2.ToolBar {
            Layout.fillWidth: true
            RowLayout {
                anchors.fill: parent
                spacing: 0
                // 2026-11-19: tres pozos (gui-comun 4.2) en vez de botones sueltos: el árbol a un lado; la forma del espacio; y,
                // en anillos, de qué es el color. Lo elegido va teñido y con borde; nada se confunde con lo de al lado
                RowLayout {
                    spacing: Kirigami.Units.largeSpacing
                    Layout.leftMargin: Kirigami.Units.smallSpacing
                    GrupoOpciones {
                        titulo: "Árbol"
                        OpcionColor {
                            icon.name: "view-list-tree"
                            descripcion: raiz.conArbol ? "Ocultar el árbol de carpetas" : "Mostrar el árbol de carpetas a la izquierda"
                            Accessible.name: "Árbol de carpetas" + (raiz.conArbol ? ", visible" : "")
                            elegida: raiz.conArbol
                            compacta: true
                            onClicked: raiz.conArbol = !raiz.conArbol
                        }
                    }
                    SelectorSegmentado {
                        titulo: "Forma del espacio"
                        compacto: true
                        opciones: [{ clave: "anillos", texto: "", icono: "view-statistics", descripcion: "El espacio en anillos (como Filelight)" },
                                   { clave: "rectangulos", texto: "", icono: "view-grid", descripcion: "El espacio en rectángulos (treemap)" }]
                        onElegida: clave => raiz.forma = clave
                        Binding on actual { value: raiz.forma }
                    }
                    SelectorSegmentado {
                        visible: raiz.forma === "anillos"
                        titulo: "Color de los anillos"
                        opciones: [{ clave: "carpeta", texto: "Por carpeta", descripcion: "Cada carpeta del primer anillo con su color, y lo que hay dentro, del mismo" },
                                   { clave: "tipo", texto: "Por tipo", descripcion: "Cada archivo con el color de su tipo (documentos, imágenes, código…)" }]
                        onElegida: clave => raiz.modo = clave
                        Binding on actual { value: raiz.modo }
                    }
                }
                Item { Layout.fillWidth: true }
                QQC2.Label {
                    text: raiz.laboratorio.nodoActual.tamano ? raiz.laboratorio.nodoActual.tamano + " · " + raiz.laboratorio.nodoActual.porcentaje + " del total" : ""
                    color: Kirigami.Theme.disabledTextColor
                    Layout.rightMargin: Kirigami.Units.smallSpacing
                }
                Boton {
                    icono: "view-refresh"; texto: "Reanalizar esta carpeta: lee de nuevo del disco toda esta rama (también lo editado en su sitio)"
                    enabled: raiz.laboratorio.hayAnalisis && !!raiz.laboratorio.nodoActual.ruta
                    onClicked: raiz.laboratorio.reanalizarCarpeta(raiz.laboratorio.nodoActual.ruta)
                }
            }
        }
        AnillosEspacio {
            id: anillos
            Layout.fillWidth: true
            Layout.fillHeight: true
            visible: raiz.forma === "anillos"
            modo: raiz.modo
            laboratorio: raiz.laboratorio
            elegido: raiz.elegido
            onElegir: (ruta, carpeta) => raiz.elegir(ruta, carpeta)
            onMenu: (ruta, carpeta) => menuRuta.abrirEn(ruta, carpeta)
        }
        MapaEspacio {
            id: mapa
            Layout.fillWidth: true
            Layout.fillHeight: true
            visible: raiz.forma === "rectangulos"
            laboratorio: raiz.laboratorio
            elegido: raiz.elegido
            onElegir: (ruta, carpeta) => raiz.elegir(ruta, carpeta)
            onMenu: (ruta, carpeta) => menuRuta.abrirEn(ruta, carpeta)
        }
        // la leyenda de los tipos: solo cuando el color es el del tipo (por carpeta, la leyenda es la lista de la derecha)
        Flow {
            Layout.fillWidth: true
            Layout.margins: Kirigami.Units.smallSpacing
            spacing: Kirigami.Units.largeSpacing
            visible: raiz.laboratorio.hayAnalisis && !raiz.porCarpeta
            Repeater {
                model: raiz.laboratorio.categorias
                delegate: RowLayout {
                    required property string categoria
                    required property string nombre
                    required property string texto
                    spacing: Kirigami.Units.smallSpacing
                    Rectangle { width: Kirigami.Units.gridUnit * 0.7; height: width; color: Qt.alpha(raiz.colores.color(categoria), 0.75) }
                    QQC2.Label { text: nombre + " · " + texto; font: Kirigami.Theme.smallFont }
                }
            }
        }
    }

    // a la derecha: lo más pesado de la carpeta actual, de mayor a menor, con su barra
    ColumnLayout {
        QQC2.SplitView.preferredWidth: Kirigami.Units.gridUnit * 20
        QQC2.SplitView.minimumWidth: Kirigami.Units.gridUnit * 13
        spacing: 0
        Kirigami.Heading { level: 3; text: raiz.laboratorio.nodoActual.nombre || "Lo más pesado"; elide: Text.ElideMiddle; Layout.fillWidth: true; Layout.margins: Kirigami.Units.smallSpacing }
        QQC2.Label {
            visible: !!raiz.laboratorio.nodoActual.nombre
            text: (raiz.laboratorio.nodoActual.archivos || 0) + " archivos · " + (raiz.laboratorio.nodoActual.carpetas || 0) + " carpetas" + (raiz.laboratorio.nodoActual.error ? " · " + raiz.laboratorio.nodoActual.error : "")
            color: raiz.laboratorio.nodoActual.error ? Kirigami.Theme.negativeTextColor : Kirigami.Theme.disabledTextColor
            font: Kirigami.Theme.smallFont
            Layout.leftMargin: Kirigami.Units.smallSpacing
        }
        RowLayout {
            Layout.margins: Kirigami.Units.smallSpacing
            visible: !!raiz.laboratorio.nodoActual.ruta
            QQC2.Button { text: "Mostrar en Dolphin"; icon.name: "folder-open-symbolic"; onClicked: studio.espacio.abrirDolphin(raiz.elegido || raiz.laboratorio.nodoActual.ruta) }
            QQC2.ToolButton { icon.name: "overflow-menu"; text: "Más"; display: QQC2.AbstractButton.IconOnly; Accessible.name: "Más órdenes"; onClicked: menuRuta.abrirEn(raiz.elegido || raiz.laboratorio.nodoActual.ruta, !raiz.elegido) }
        }
        Kirigami.ListSectionHeader { Layout.fillWidth: true; text: "Lo más pesado" }
        ListView {
            id: lista
            Layout.fillWidth: true
            Layout.fillHeight: true
            clip: true
            model: raiz.laboratorio.contenido
            QQC2.ScrollBar.vertical: QQC2.ScrollBar {}
            Accessible.name: "Lo más pesado de la carpeta actual"
            delegate: QQC2.ItemDelegate {
                id: fila
                required property string nombre
                required property string ruta
                required property string texto
                required property string porcentaje
                required property real fraccion
                required property bool carpeta
                required property string categoria
                required property string icono
                required property int rama
                width: ListView.view.width
                highlighted: ruta === raiz.elegido
                hoverEnabled: true
                leftInset: Kirigami.Units.smallSpacing / 2
                rightInset: Kirigami.Units.smallSpacing / 2
                topInset: 1
                bottomInset: 1
                leftPadding: Kirigami.Units.largeSpacing
                background: FondoSeleccion { elegida: fila.highlighted; sobre: fila.hovered; pulsada: fila.pressed; foco: fila.visualFocus }
                onClicked: raiz.elegir(ruta, carpeta)
                TapHandler { acceptedButtons: Qt.RightButton; onTapped: menuRuta.abrirEn(fila.ruta, fila.carpeta) }
                Accessible.name: nombre + ", " + texto + ", " + porcentaje + (carpeta ? ", carpeta: entrar" : "")
                QQC2.ToolTip.text: fila.carpeta ? "Entrar en " + fila.nombre : fila.nombre
                QQC2.ToolTip.visible: hovered
                QQC2.ToolTip.delay: Kirigami.Units.toolTipDelay
                contentItem: ColumnLayout {
                    spacing: Kirigami.Units.smallSpacing
                    RowLayout {
                        Kirigami.Icon { source: fila.icono; implicitWidth: Kirigami.Units.iconSizes.small; implicitHeight: implicitWidth }
                        QQC2.Label { text: fila.nombre; elide: Text.ElideMiddle; Layout.fillWidth: true; color: Kirigami.Theme.textColor; font.weight: fila.highlighted ? Font.DemiBold : Font.Normal }
                        // las cifras en la letra del texto, tabulares (antes en monoespaciada, que mezclaba dos letras)
                        QQC2.Label { text: fila.texto; font.features: { "tnum": 1 }; color: Kirigami.Theme.disabledTextColor }
                    }
                    // la barra: el carril tenue y lo que ocupa, con el color de su segmento
                    RowLayout {
                        spacing: Kirigami.Units.smallSpacing
                        Item {
                            Layout.fillWidth: true
                            implicitHeight: Kirigami.Units.smallSpacing
                            Rectangle { anchors.fill: parent; radius: height / 2; color: Qt.alpha(Kirigami.Theme.textColor, 0.08) }
                            Rectangle {
                                width: Math.max(height, parent.width * fila.fraccion)
                                height: parent.height
                                radius: height / 2
                                color: raiz.colorFila(fila.rama, fila.carpeta, fila.categoria)
                            }
                        }
                        QQC2.Label {
                            text: fila.porcentaje
                            font.pointSize: Kirigami.Theme.smallFont.pointSize
                            font.features: { "tnum": 1 }
                            color: Kirigami.Theme.disabledTextColor
                            horizontalAlignment: Text.AlignRight
                            Layout.preferredWidth: Kirigami.Units.gridUnit * 3
                        }
                    }
                }
            }
            Kirigami.PlaceholderMessage { anchors.centerIn: parent; width: parent.width - Kirigami.Units.gridUnit * 2; visible: lista.count === 0; text: raiz.laboratorio.hayAnalisis ? "Carpeta vacía" : "Sin analizar: F5"; icon.name: "office-chart-pie" }
        }
    }

    MenuRuta { id: menuRuta }

    // un botón de la barra solo con icono: su texto va en la ayuda y en el nombre accesible
    component Boton: QQC2.ToolButton {
        property string icono: ""
        property string texto: ""
        icon.name: icono
        text: texto
        display: QQC2.AbstractButton.IconOnly
        QQC2.ToolTip.text: texto
        QQC2.ToolTip.visible: hovered
        QQC2.ToolTip.delay: Kirigami.Units.toolTipDelay
        Accessible.name: texto
    }
}
