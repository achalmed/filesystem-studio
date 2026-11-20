// AnillosEspacio — el espacio de una carpeta en anillos (sunburst, como Filelight o Baobab), la vista que manda desde el
// rediseño del 2026-11-18: la carpeta en el centro y, hacia fuera, un anillo por nivel (cuatro); cada segmento ocupa de
// la vuelta lo que ocupa del total de su padre. Por omisión se colorea **por carpeta**, como Filelight: cada elemento
// del primer anillo toma un color de la paleta categórica del tema (el acento girado en séptimos) y lo que cuelga de él
// lo hereda, más tenue hacia fuera; la lista de lo más pesado lleva los mismos colores en sus barras. **Por tipo**, los
// archivos llevan el color de su categoría y las carpetas el de lo que más pesa dentro. Lo más pequeño de cada anillo,
// junto y gris. Clic en una carpeta entra en ella; en el centro, sube; clic en un archivo lo elige; menú contextual como
// el mapa. Los segmentos los calcula Python (`laboratorio.anillos()`); aquí solo se dibujan.
import QtQuick
import QtQuick.Controls as QQC2
import org.kde.kirigami as Kirigami
import GuiComun

Item {
    id: raiz

    property var laboratorio
    property string elegido: ""
    property string modo: "carpeta"                 // carpeta (como Filelight) · tipo (la categoría del archivo)
    signal elegir(string ruta, bool carpeta)
    signal menu(string ruta, bool carpeta)
    property var segmentos: []
    property var encima: null
    readonly property ColoresCategoria colores: ColoresCategoria {}
    readonly property PaletaCategorica paleta: PaletaCategorica {}
    readonly property var opacidad: [0.9, 0.72, 0.56, 0.42]        // del primer anillo hacia fuera
    readonly property int niveles: 4
    readonly property real radio: Math.max(10, Math.min(width, height) / 2 - Kirigami.Units.smallSpacing)
    readonly property real centro: radio / (niveles + 1)          // el círculo del centro: la carpeta actual
    readonly property real grosor: (radio - centro) / niveles

    clip: true
    Accessible.role: Accessible.Graphic
    Accessible.name: "Anillos del espacio de " + (laboratorio && laboratorio.nodoActual.nombre ? laboratorio.nodoActual.nombre : "la carpeta")

    function recalcular() { segmentos = laboratorio ? laboratorio.anillos() : []; lienzo.requestPaint() }
    Connections { target: raiz.laboratorio; function onActualCambiado() { raiz.recalcular() } }
    // el cambio de claro a oscuro (o de acento) con la ventana abierta: se vuelve a pintar con los colores nuevos
    Connections { target: Kirigami.Theme; function onTextColorChanged() { lienzo.requestPaint() } function onHighlightColorChanged() { lienzo.requestPaint() } function onBackgroundColorChanged() { lienzo.requestPaint() } }
    Component.onCompleted: recalcular()
    onElegidoChanged: lienzo.requestPaint()
    onEncimaChanged: lienzo.requestPaint()
    onModoChanged: lienzo.requestPaint()

    // el color de una rama del primer anillo (el mismo que la barra de su fila en la lista de lo más pesado)
    function colorRama(rama) { return rama < 0 ? Kirigami.Theme.disabledTextColor : paleta.indice(rama) }
    function colorDe(s) {
        if (s.resto) return Qt.alpha(Kirigami.Theme.disabledTextColor, 0.35)
        if (modo === "carpeta") return Qt.alpha(colorRama(s.rama === undefined ? -1 : s.rama), opacidad[Math.min(s.nivel, 4) - 1] * (s.carpeta ? 1 : 0.85))
        if (s.carpeta) return Qt.alpha(colores.color(s.dominante || "otros"), 0.45)
        return Qt.alpha(colores.color(s.categoria), 0.8)
    }
    // el segmento bajo un punto del lienzo (o null; el centro devuelve {centro: true})
    function segmentoEn(px, py) {
        const dx = px - lienzo.width / 2, dy = py - lienzo.height / 2
        const r = Math.sqrt(dx * dx + dy * dy)
        if (r <= centro) return { centro: true }
        const nivel = Math.floor((r - centro) / grosor) + 1
        if (nivel > niveles) return null
        let angulo = Math.atan2(dy, dx) / (2 * Math.PI) + 0.25          // 0 arriba, sentido horario
        if (angulo < 0) angulo += 1
        for (const s of segmentos) if (s.nivel === nivel && angulo >= s.inicio && angulo < s.fin) return s
        return null
    }

    Canvas {
        id: lienzo
        anchors.fill: parent
        renderStrategy: Canvas.Cooperative
        onWidthChanged: requestPaint()
        onHeightChanged: requestPaint()
        onPaint: {
            const ctx = getContext("2d")
            ctx.reset()
            const cx = width / 2, cy = height / 2
            const vuelta = a => (a - 0.25) * 2 * Math.PI
            for (const s of raiz.segmentos) {
                const r0 = raiz.centro + (s.nivel - 1) * raiz.grosor, r1 = r0 + raiz.grosor
                ctx.beginPath()
                ctx.arc(cx, cy, r1, vuelta(s.inicio), vuelta(s.fin), false)
                ctx.arc(cx, cy, r0, vuelta(s.fin), vuelta(s.inicio), true)
                ctx.closePath()
                ctx.fillStyle = raiz.colorDe(s)
                ctx.fill()
                const marcado = s.ruta === raiz.elegido || s === raiz.encima
                ctx.lineWidth = marcado ? 2 : 1
                ctx.strokeStyle = marcado ? Kirigami.Theme.highlightColor : Kirigami.Theme.backgroundColor
                ctx.stroke()
            }
            ctx.beginPath()
            ctx.arc(cx, cy, raiz.centro, 0, 2 * Math.PI)
            ctx.fillStyle = Kirigami.Theme.alternateBackgroundColor
            ctx.fill()
        }
        MouseArea {
            anchors.fill: parent
            hoverEnabled: true
            acceptedButtons: Qt.LeftButton | Qt.RightButton
            onPositionChanged: mouse => { const s = raiz.segmentoEn(mouse.x, mouse.y); raiz.encima = s && !s.centro ? s : null }
            onExited: raiz.encima = null
            onClicked: mouse => {
                const s = raiz.segmentoEn(mouse.x, mouse.y)
                if (!s) return
                if (s.centro) { if (mouse.button === Qt.LeftButton) raiz.laboratorio.subir(); return }
                if (mouse.button === Qt.RightButton) raiz.menu(s.ruta, s.carpeta)
                else raiz.elegir(s.ruta, s.carpeta && !s.resto)
            }
        }
    }
    // el centro: la carpeta actual y su tamaño
    Column {
        anchors.centerIn: parent
        width: raiz.centro * 1.6
        QQC2.Label { width: parent.width; horizontalAlignment: Text.AlignHCenter; text: raiz.laboratorio ? raiz.laboratorio.nodoActual.nombre || "" : ""; wrapMode: Text.WrapAtWordBoundaryOrAnywhere; maximumLineCount: 2; elide: Text.ElideRight; font.bold: true }
        QQC2.Label { width: parent.width; horizontalAlignment: Text.AlignHCenter; text: raiz.laboratorio ? raiz.laboratorio.nodoActual.tamano || "" : ""; font: Kirigami.Theme.smallFont; color: Kirigami.Theme.disabledTextColor }
        QQC2.Label {
            width: parent.width; horizontalAlignment: Text.AlignHCenter
            visible: !!raiz.laboratorio && !raiz.laboratorio.nodoActual.esRaiz && raiz.laboratorio.hayAnalisis
            text: "clic: subir"; font: Kirigami.Theme.smallFont; color: Kirigami.Theme.disabledTextColor
        }
    }
    // lo que hay bajo el ratón
    QQC2.Label {
        visible: raiz.encima !== null
        anchors { left: parent.left; bottom: parent.bottom; margins: Kirigami.Units.smallSpacing }
        text: raiz.encima ? raiz.encima.nombre + " · " + raiz.encima.texto + (raiz.encima.carpeta && !raiz.encima.resto ? " · clic: entrar en esta carpeta" : "") : ""
        padding: Kirigami.Units.smallSpacing
        background: Rectangle { color: Kirigami.Theme.backgroundColor; border.color: Kirigami.Theme.disabledTextColor; radius: Kirigami.Units.cornerRadius }
    }
    Kirigami.PlaceholderMessage {
        anchors.centerIn: parent
        width: parent.width - Kirigami.Units.gridUnit * 4
        visible: raiz.segmentos.length === 0
        text: raiz.laboratorio && raiz.laboratorio.hayAnalisis ? "Carpeta vacía" : "Sin analizar: F5"
        icon.name: "view-statistics"
    }
}
