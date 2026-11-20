// VistaDuplicados — archivos de contenido idéntico (Czkawka, dupeGuru): por tamaño, luego por los primeros 64 KiB y por
// SHA-256 completo; los nombres de un mismo inodo cuentan como una sola copia. Cada grupo con su tamaño, sus copias y el
// espacio desperdiciado; cada copia con su menú (abrir, mostrar en Dolphin). «Unir con hardlinks» y «Quitar las copias»
// (a la papelera) llevan el grupo elegido (o todos) a la operación, en seis pasos; aquí no se escribe nada.
import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as QQC2
import org.kde.kirigami as Kirigami
import GuiComun

ColumnLayout {
    id: raiz
    property var laboratorio
    property int grupo: -1
    property string rutaElegida: ""
    signal unir(var indices)
    signal quitar(var indices)
    spacing: 0

    QQC2.ToolBar {
        Layout.fillWidth: true
        RowLayout {
            anchors.fill: parent
            // buscar, a la izquierda; lo que se hace con lo hallado, a la derecha, todo del mismo tipo de botón
            QQC2.Label { text: "Desde"; color: Kirigami.Theme.disabledTextColor; Layout.leftMargin: Kirigami.Units.largeSpacing }
            QQC2.SpinBox { id: minimo; from: 0; to: 1048576; value: 4; editable: true; Accessible.name: "Tamaño mínimo en KiB" }
            QQC2.Label { text: "KiB"; color: Kirigami.Theme.disabledTextColor }
            BotonPrincipal { text: "Buscar duplicados"; icon.name: "edit-find"; Layout.leftMargin: Kirigami.Units.smallSpacing; onClicked: raiz.laboratorio.buscarDuplicados(minimo.value) }
            Item { Layout.fillWidth: true }
            QQC2.ToolButton { text: "Mostrar en Dolphin"; icon.name: "folder-open-symbolic"; display: QQC2.AbstractButton.TextBesideIcon; enabled: raiz.rutaElegida !== ""; onClicked: studio.espacio.abrirDolphin(raiz.rutaElegida) }
            QQC2.ToolSeparator {}
            QQC2.ToolButton { text: "Unir el grupo…"; icon.name: "insert-link"; display: QQC2.AbstractButton.TextBesideIcon; enabled: raiz.grupo >= 0; onClicked: raiz.unir([raiz.grupo]); QQC2.ToolTip.text: "Une las copias del grupo elegido con hardlinks, en seis pasos con su plan"; QQC2.ToolTip.visible: hovered }
            QQC2.ToolButton { text: "Unir todos…"; icon.name: "insert-link"; display: QQC2.AbstractButton.TextBesideIcon; enabled: raiz.laboratorio.hayDuplicados; onClicked: raiz.unir([]); QQC2.ToolTip.text: "Une con hardlinks las copias de todos los grupos, en seis pasos con su plan"; QQC2.ToolTip.visible: hovered }
            QQC2.ToolButton {
                display: QQC2.AbstractButton.TextBesideIcon
                text: raiz.grupo >= 0 ? "Quitar las copias del grupo…" : "Quitar las copias de todos…"; icon.name: "user-trash"
                enabled: raiz.laboratorio.hayDuplicados
                onClicked: raiz.quitar(raiz.grupo >= 0 ? [raiz.grupo] : [])
                QQC2.ToolTip.text: "Manda a la papelera las copias sobrantes (se conserva la primera de cada grupo), en seis pasos con su plan"; QQC2.ToolTip.visible: hovered
            }
        }
    }
    // el resumen de la búsqueda, en una línea (2026-11-18: no es un aviso, es el resultado): lo desperdiciado, en neutro
    RowLayout {
        Layout.fillWidth: true
        Layout.leftMargin: Kirigami.Units.largeSpacing
        Layout.rightMargin: Kirigami.Units.largeSpacing
        Layout.topMargin: Kirigami.Units.largeSpacing
        Layout.bottomMargin: Kirigami.Units.smallSpacing
        spacing: Kirigami.Units.smallSpacing
        visible: raiz.laboratorio.resumenDuplicados !== ""
        Kirigami.Icon {
            source: raiz.laboratorio.hayDuplicados ? "edit-copy" : "checkmark"
            color: raiz.laboratorio.hayDuplicados ? Kirigami.Theme.neutralTextColor : Kirigami.Theme.positiveTextColor
            implicitWidth: Kirigami.Units.iconSizes.small
            implicitHeight: implicitWidth
        }
        QQC2.Label {
            Layout.fillWidth: true
            wrapMode: Text.WordWrap
            text: raiz.laboratorio.resumenDuplicados
            color: raiz.laboratorio.hayDuplicados ? Kirigami.Theme.textColor : Kirigami.Theme.positiveTextColor
            font.weight: Font.DemiBold
        }
    }
    ArbolDatos {
        id: arbol
        Layout.fillWidth: true
        Layout.fillHeight: true
        modelo: raiz.laboratorio.duplicados
        expandirAlCargar: 1                       // 2026-11-19: los grupos abiertos, con sus copias a la vista
        mensajeVacio: "Busque duplicados por contenido en la carpeta"
        iconoVacio: "edit-copy"
        columnas: [{ ancho: 0, minimo: 12, conIcono: true }, { ancho: 5, alinear: "derecha", mono: true }, { ancho: 3.5, alinear: "derecha" }, { ancho: 5.5, alinear: "derecha", mono: true, semantica: true }]
        onFilaActualCambiada: fila => { const i = arbol.indiceDe(fila); raiz.grupo = raiz.laboratorio.grupoDe(i); raiz.rutaElegida = raiz.laboratorio.rutaDe(i) }
        onActivada: indice => { const r = raiz.laboratorio.rutaDe(indice); if (r) studio.espacio.abrirDolphin(r) }
    }
}
