// VistaMapa — el instrumento principal (Baobab + WizTree): a la izquierda el árbol de carpetas con su tamaño y su
// porcentaje (ordenable por cabecera); en el centro el mapa del espacio de la carpeta actual en rectángulos (treemap) o
// en anillos (sunburst), con migas para subir, «Reanalizar esta carpeta» y la leyenda de categorías; a
// la derecha el inspector: la carpeta actual y lo que contiene de mayor a menor, con su barra. Elegir en el árbol, en el
// mapa o en el inspector entra en esa carpeta; los archivos se eligen y tienen su menú (abrir, Dolphin, copiar).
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
    property string forma: "rectangulos"            // rectangulos · anillos
    readonly property ColoresCategoria colores: ColoresCategoria {}
    Settings { category: "mapa"; property alias forma: raiz.forma }
    orientation: Qt.Horizontal

    function elegir(ruta, carpeta) { if (carpeta) laboratorio.irA(ruta); else raiz.elegido = ruta }

    ArbolDatos {
        id: arbol
        QQC2.SplitView.preferredWidth: Kirigami.Units.gridUnit * 20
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
                QQC2.ToolButton { icon.name: "go-up"; text: "Subir"; display: QQC2.AbstractButton.IconOnly; enabled: !raiz.laboratorio.nodoActual.esRaiz && raiz.laboratorio.hayAnalisis; onClicked: raiz.laboratorio.subir(); QQC2.ToolTip.text: "Subir (Alt+↑)"; QQC2.ToolTip.visible: hovered; Accessible.name: "Subir a la carpeta superior" }
                Repeater {
                    model: raiz.laboratorio.migas
                    delegate: RowLayout {
                        required property var modelData
                        required property int index
                        spacing: 0
                        QQC2.Label { visible: index > 0; text: "›"; color: Kirigami.Theme.disabledTextColor }
                        QQC2.ToolButton { text: modelData.nombre; font.bold: index === raiz.laboratorio.migas.length - 1; onClicked: raiz.laboratorio.irA(modelData.ruta) }
                    }
                }
                Item { Layout.fillWidth: true }
                QQC2.ToolButton {
                    icon.name: "view-refresh"; text: "Reanalizar esta carpeta"; display: QQC2.AbstractButton.IconOnly
                    enabled: raiz.laboratorio.hayAnalisis && !!raiz.laboratorio.nodoActual.ruta
                    onClicked: raiz.laboratorio.reanalizarCarpeta(raiz.laboratorio.nodoActual.ruta)
                    QQC2.ToolTip.text: "Reanalizar esta carpeta: lee de nuevo del disco toda esta rama (también lo editado en su sitio)"; QQC2.ToolTip.visible: hovered
                    Accessible.name: text
                }
                QQC2.ToolButton { icon.name: "view-grid"; text: "Rectángulos"; display: QQC2.AbstractButton.IconOnly; checkable: true; checked: raiz.forma === "rectangulos"; onClicked: raiz.forma = "rectangulos"; QQC2.ToolTip.text: "El espacio en rectángulos (treemap)"; QQC2.ToolTip.visible: hovered; Accessible.name: QQC2.ToolTip.text }
                QQC2.ToolButton { icon.name: "view-statistics"; text: "Anillos"; display: QQC2.AbstractButton.IconOnly; checkable: true; checked: raiz.forma === "anillos"; onClicked: raiz.forma = "anillos"; QQC2.ToolTip.text: "El espacio en anillos (sunburst)"; QQC2.ToolTip.visible: hovered; Accessible.name: QQC2.ToolTip.text }
                QQC2.Label { text: raiz.laboratorio.nodoActual.tamano ? raiz.laboratorio.nodoActual.tamano + " · " + raiz.laboratorio.nodoActual.porcentaje + " del total" : ""; color: Kirigami.Theme.disabledTextColor; Layout.rightMargin: Kirigami.Units.smallSpacing }
            }
        }
        MapaEspacio {
            id: mapa
            Layout.fillWidth: true
            Layout.fillHeight: true
            visible: raiz.forma !== "anillos"
            laboratorio: raiz.laboratorio
            elegido: raiz.elegido
            onElegir: (ruta, carpeta) => raiz.elegir(ruta, carpeta)
            onMenu: (ruta, carpeta) => menuRuta.abrirEn(ruta, carpeta)
        }
        AnillosEspacio {
            id: anillos
            Layout.fillWidth: true
            Layout.fillHeight: true
            visible: raiz.forma === "anillos"
            laboratorio: raiz.laboratorio
            elegido: raiz.elegido
            onElegir: (ruta, carpeta) => raiz.elegir(ruta, carpeta)
            onMenu: (ruta, carpeta) => menuRuta.abrirEn(ruta, carpeta)
        }
        Flow {
            Layout.fillWidth: true
            Layout.margins: Kirigami.Units.smallSpacing
            spacing: Kirigami.Units.largeSpacing
            visible: raiz.laboratorio.hayAnalisis
            Repeater {
                model: raiz.laboratorio.categorias
                delegate: RowLayout {
                    required property string categoria
                    required property string nombre
                    required property string texto
                    spacing: Kirigami.Units.smallSpacing
                    Rectangle { width: Kirigami.Units.gridUnit * 0.7; height: width; radius: 2; color: Qt.alpha(raiz.colores.color(categoria), 0.75) }
                    QQC2.Label { text: nombre + " · " + texto; font: Kirigami.Theme.smallFont }
                }
            }
        }
    }

    ColumnLayout {
        QQC2.SplitView.preferredWidth: Kirigami.Units.gridUnit * 18
        QQC2.SplitView.minimumWidth: Kirigami.Units.gridUnit * 12
        spacing: 0
        Kirigami.Heading { level: 3; text: raiz.laboratorio.nodoActual.nombre || ""; elide: Text.ElideMiddle; Layout.fillWidth: true; Layout.margins: Kirigami.Units.smallSpacing }
        QQC2.Label {
            visible: !!raiz.laboratorio.nodoActual.nombre
            text: (raiz.laboratorio.nodoActual.archivos || 0) + " archivos · " + (raiz.laboratorio.nodoActual.carpetas || 0) + " carpetas" + (raiz.laboratorio.nodoActual.error ? " · " + raiz.laboratorio.nodoActual.error : "")
            color: Kirigami.Theme.disabledTextColor; font: Kirigami.Theme.smallFont; Layout.leftMargin: Kirigami.Units.smallSpacing
        }
        RowLayout {
            Layout.margins: Kirigami.Units.smallSpacing
            visible: !!raiz.laboratorio.nodoActual.ruta
            QQC2.Button { text: "Mostrar en Dolphin"; icon.name: "system-file-manager"; onClicked: studio.espacio.abrirDolphin(raiz.elegido || raiz.laboratorio.nodoActual.ruta) }
            QQC2.ToolButton { icon.name: "overflow-menu"; text: "Más"; display: QQC2.AbstractButton.IconOnly; Accessible.name: "Más órdenes"; onClicked: menuRuta.abrirEn(raiz.elegido || raiz.laboratorio.nodoActual.ruta, !raiz.elegido) }
        }
        Kirigami.ListSectionHeader { Layout.fillWidth: true; text: "Contenido, de mayor a menor" }
        ListView {
            id: lista
            Layout.fillWidth: true
            Layout.fillHeight: true
            clip: true
            model: raiz.laboratorio.contenido
            QQC2.ScrollBar.vertical: QQC2.ScrollBar {}
            Accessible.name: "Contenido de la carpeta actual"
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
                width: ListView.view.width
                highlighted: ruta === raiz.elegido
                onClicked: raiz.elegir(ruta, carpeta)
                TapHandler { acceptedButtons: Qt.RightButton; onTapped: menuRuta.abrirEn(fila.ruta, fila.carpeta) }
                Accessible.name: nombre + ", " + texto + ", " + porcentaje
                contentItem: ColumnLayout {
                    spacing: 2
                    RowLayout {
                        Kirigami.Icon { source: fila.icono; implicitWidth: Kirigami.Units.iconSizes.small; implicitHeight: implicitWidth }
                        QQC2.Label { text: fila.nombre; elide: Text.ElideMiddle; Layout.fillWidth: true }
                        QQC2.Label { text: fila.texto; font.family: Kirigami.Theme.fixedWidthFont.family; color: Kirigami.Theme.disabledTextColor }
                    }
                    Rectangle {
                        Layout.preferredHeight: 3
                        Layout.preferredWidth: Math.max(2, (fila.width - fila.leftPadding - fila.rightPadding) * fila.fraccion)
                        radius: 1
                        color: fila.carpeta ? Kirigami.Theme.highlightColor : raiz.colores.color(fila.categoria)
                    }
                }
            }
        }
    }

    MenuRuta { id: menuRuta }
}
