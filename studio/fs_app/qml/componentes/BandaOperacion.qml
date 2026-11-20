// BandaOperacion — abajo, en todas las vistas, la operación en sus seis pasos (la forma aprobada del 2026-11-18):
// Planear · Simular · Respaldar · Aplicar · Verificar · Deshacer, con su cuenta, sobre el `PasosEscritura` de gui-comun.
// Elegir un paso abre Operaciones en ese paso; «Aplicar…» (Ctrl+Intro) y «Deshacer…» son las acciones del registro
// (`op.ejecutar`, `op.deshacer`), que confirman antes de escribir. Sin plan, la banda lo dice y lleva a planear.
import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as QQC2
import org.kde.kirigami as Kirigami
import GuiComun

ColumnLayout {
    id: raiz
    property var operacion
    property var acciones
    property int actual: 0                       // el paso que se muestra en Operaciones
    property var iconos: ({})
    signal elegido(int paso)
    spacing: 0

    readonly property var resultado: operacion.resultado
    readonly property bool hayPlan: operacion.paso > 0

    Kirigami.Separator { Layout.fillWidth: true }
    RowLayout {
        Layout.fillWidth: true
        Layout.leftMargin: Kirigami.Units.largeSpacing
        Layout.rightMargin: Kirigami.Units.smallSpacing
        Layout.topMargin: Kirigami.Units.smallSpacing / 2
        Layout.bottomMargin: Kirigami.Units.smallSpacing / 2
        spacing: Kirigami.Units.smallSpacing
        Kirigami.Icon {
            visible: raiz.hayPlan                 // sin plan, solo el texto tenue (antes, un icono de cuadrícula sin sentido)
            source: raiz.iconos[raiz.operacion.tipo] || "system-run"
            implicitWidth: Kirigami.Units.iconSizes.small
            implicitHeight: implicitWidth
            color: raiz.operacion.bloqueado ? Kirigami.Theme.negativeTextColor : Kirigami.Theme.textColor
        }
        QQC2.Label {
            text: raiz.hayPlan ? raiz.operacion.titulo : "Ninguna operación planificada"
            font.bold: raiz.hayPlan
            color: raiz.hayPlan ? Kirigami.Theme.textColor : Kirigami.Theme.disabledTextColor
            elide: Text.ElideRight
            Layout.maximumWidth: Kirigami.Units.gridUnit * 14
        }
        PasosEscritura {
            Layout.fillWidth: true
            pasos: raiz.operacion.pasos
            alcanzado: raiz.operacion.alcanzado
            actual: raiz.actual
            bloqueado: raiz.operacion.bloqueado
            cuentas: ["",
                      raiz.hayPlan ? String(raiz.operacion.afectados.filas) + (raiz.operacion.conflictos.filas ? " · " + raiz.operacion.conflictos.filas + " se omiten" : "") : "",
                      "",
                      raiz.resultado.hechos !== undefined ? String(raiz.resultado.hechos) : "",
                      raiz.resultado.verificado === undefined ? "" : (raiz.resultado.verificado ? "✓" : "✗"),
                      ""]
            onElegido: paso => raiz.elegido(paso)
        }
        BotonPrincipal { visible: raiz.operacion.puedeEjecutar; accion: raiz.acciones.accion("op.ejecutar"); Layout.topMargin: Kirigami.Units.smallSpacing / 2; Layout.bottomMargin: Kirigami.Units.smallSpacing / 2 }
        BotonAccion { visible: raiz.operacion.hayDeshacer; accion: raiz.acciones.accion("op.deshacer"); conTexto: true }
    }
}
