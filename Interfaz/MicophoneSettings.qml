
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

ColumnLayout {
    id: root

    property var microfonos: []

    spacing: 15

    Component.onCompleted: {
        actualizarMicrofonos()
    }

    function actualizarMicrofonos() {
        microfonos = aurora.obtenerMicrofonos()

        let indice = aurora.obtenerMicrofonoSeleccionado()

        for (let i = 0; i < microfonos.length; i++) {
            if (microfonos[i].indice === indice) {
                selector.currentIndex = i
                return
            }
        }

        selector.currentIndex = -1
    }

    Label {
        text: "Configuración del micrófono"
        font.pixelSize: 22
        font.bold: true
    }

    Label {
        text: "Seleccioná el dispositivo que utilizará Aurora."
        color: "#888888"
    }

    ComboBox {
        id: selector

        Layout.fillWidth: true

        model: root.microfonos
        textRole: "nombre"

        onActivated: function(index) {
            let dispositivo = root.microfonos[index]

            let resultado = aurora.seleccionarMicrofono(
                dispositivo.indice
            )

            if (resultado) {
                estado.text = "Micrófono actualizado correctamente"
            } else {
                estado.text = "No se pudo cambiar el micrófono"
            }
        }
    }

    Button {
        text: "Actualizar dispositivos"

        onClicked: {
            root.actualizarMicrofonos()
        }
    }

    Label {
        id: estado
        text: "Seleccioná un dispositivo."
        color: "#888888"
    }
}
