// VistaInforme — un informe Markdown del laboratorio (la auditoría, el de una operación, un reporte anterior) leído
// como documento (2026-11-19): `studio.reportes.html` lo convierte con los colores del tema (títulos con aire, tablas de
// filas tenues con la cabecera en un fondo suave y las cifras a la derecha, código sobre fondo alterno) y aquí se pinta
// en una columna de lectura centrada. Los enlaces abren fuera. Sin texto, su PlaceholderMessage.
import QtQuick
import QtQuick.Controls as QQC2
import org.kde.kirigami as Kirigami

QQC2.Control {
    id: raiz
    property string texto: ""
    property string mensajeVacio: ""
    property string iconoVacio: "text-x-generic-symbolic"
    property string nombreAccesible: "Informe"
    readonly property bool oscuro: Kirigami.ColorUtils.brightnessForColor(Kirigami.Theme.backgroundColor) === Kirigami.ColorUtils.Dark
    // los colores del documento: del tema, mezclados (nada propio)
    readonly property var tema: ({
        texto: Kirigami.Theme.textColor,
        tenue: Kirigami.Theme.disabledTextColor,
        borde: Kirigami.ColorUtils.linearInterpolation(Kirigami.Theme.backgroundColor, Kirigami.Theme.textColor, oscuro ? 0.18 : 0.14),
        fondoCabecera: Kirigami.ColorUtils.linearInterpolation(Kirigami.Theme.backgroundColor, Kirigami.Theme.textColor, oscuro ? 0.07 : 0.05),
        fondoCodigo: Kirigami.ColorUtils.linearInterpolation(Kirigami.Theme.backgroundColor, Kirigami.Theme.textColor, oscuro ? 0.09 : 0.06),
        enlace: Kirigami.Theme.linkColor
    })
    readonly property real anchoLectura: Kirigami.Units.gridUnit * 46

    padding: 0
    Kirigami.Theme.colorSet: Kirigami.Theme.View
    Kirigami.Theme.inherit: false
    Accessible.name: nombreAccesible
    background: Rectangle { color: Kirigami.Theme.backgroundColor }

    contentItem: QQC2.ScrollView {
        id: desplazable
        QQC2.ScrollBar.horizontal.policy: QQC2.ScrollBar.AlwaysOff
        QQC2.TextArea {
            id: area
            readOnly: true
            selectByMouse: true
            textFormat: TextEdit.RichText
            wrapMode: TextEdit.Wrap
            text: raiz.texto !== "" ? studio.reportes.html(raiz.texto, raiz.tema) : ""
            background: null
            // una columna de lectura centrada: en una ventana ancha, la prosa no va de borde a borde
            readonly property real lado: Math.max(Kirigami.Units.largeSpacing * 3, (desplazable.availableWidth - raiz.anchoLectura) / 2)
            leftPadding: lado
            rightPadding: lado
            topPadding: Kirigami.Units.largeSpacing * 2
            bottomPadding: Kirigami.Units.largeSpacing * 3
            onLinkActivated: enlace => Qt.openUrlExternally(enlace)
            Accessible.name: raiz.nombreAccesible
        }
    }

    Kirigami.PlaceholderMessage {
        anchors.centerIn: parent
        width: parent.width - Kirigami.Units.gridUnit * 4
        visible: raiz.texto === "" && raiz.mensajeVacio !== ""
        text: raiz.mensajeVacio
        icon.name: raiz.iconoVacio
    }
}
