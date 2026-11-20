// MenuRuta — el menú de una ruta en cualquier vista del laboratorio: abrir con su aplicación, mostrar en Dolphin
// (señalada), usar como carpeta de análisis (si es carpeta), copiar la ruta. Lo hace `Espacio` con el `Escritorio` de
// gui-comun; tres operaciones distintas que no se confunden.
import QtQuick
import QtQuick.Controls as QQC2

QQC2.Menu {
    id: menu
    property string ruta: ""
    property bool carpeta: false
    function abrirEn(ruta, carpeta) { menu.ruta = ruta; menu.carpeta = !!carpeta; popup() }
    QQC2.MenuItem { text: "Abrir con su aplicación"; icon.name: "document-open"; onTriggered: studio.espacio.abrir(menu.ruta) }
    QQC2.MenuItem { text: "Mostrar en Dolphin"; icon.name: "folder-open-symbolic"; onTriggered: studio.espacio.abrirDolphin(menu.ruta) }
    QQC2.MenuItem { visible: menu.carpeta; height: visible ? implicitHeight : 0; text: "Usar como carpeta de análisis"; icon.name: "folder-open"; onTriggered: studio.espacio.fijarCarpeta(menu.ruta) }
    QQC2.MenuSeparator {}
    QQC2.MenuItem { text: "Copiar la ruta"; icon.name: "edit-copy"; onTriggered: studio.espacio.copiarRuta(menu.ruta) }
}
