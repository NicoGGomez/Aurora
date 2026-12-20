import QtQuick
import QtQuick.Controls
import QtQuick.Window

Window {
    id: ventana

    width: 900
    height: 600

    visible: true
    title: "Aurora"

    color: "transparent"

    flags: Qt.FramelessWindowHint | Qt.Window


    // ==========================================
    // ESTADOS
    // ==========================================

    property bool modoCompacto: false
    property bool modoOscuro: true
    property string pantallaActual: "inicio"

    // ==========================================
    // TAMAÑO NORMAL
    // ==========================================

    property int anchoNormal: 900
    property int altoNormal: 600


    // ==========================================
    // TAMAÑO COMPACTO
    // ==========================================

    property int anchoCompacto: 300
    property int altoCompacto: 150


    // ==========================================
    // COLORES DEL TEMA
    // ==========================================

    property color fondoOscuro: "#0b0b12"
    property color fondoClaro: "#f4f4f8"

    property color bordeOscuro: "#25253a"
    property color bordeClaro: "#d8d8e2"

    property color nucleoOscuro: "#151522"
    property color nucleoClaro: "#ffffff"

    property color textoOscuro: "#ffffff"
    property color textoClaro: "#20202a"

    property color textoSecundarioOscuro: "#aaaaaa"
    property color textoSecundarioClaro: "#555566"

    property color botonHoverOscuro: "#25253a"
    property color botonHoverClaro: "#dedee8"


    // ==========================================
    // FONDO
    // ==========================================

    Rectangle {
        id: fondo

        anchors.fill: parent

        color: modoOscuro
               ? fondoOscuro
               : fondoClaro

        radius: modoCompacto ? 20 : 25

        border.color: modoOscuro
                      ? bordeOscuro
                      : bordeClaro

        border.width: 1

        property color colorAurora: "#7167ff"

        Behavior on radius {
            NumberAnimation {
                duration: 250
            }
        }

        Behavior on color {
            ColorAnimation {
                duration: 250
            }
        }

        Behavior on border.color {
            ColorAnimation {
                duration: 250
            }
        }


        // ==========================================
        // BARRA SUPERIOR
        // ==========================================

        Rectangle {
            id: barraSuperior

            anchors.top: parent.top
            anchors.left: parent.left
            anchors.right: parent.right

            height: 70

            color: "transparent"

            visible: !modoCompacto

            // ======================================
            // ZONA DE ARRASTRE
            // ======================================

            MouseArea {
                id: arrastrarBarra

                anchors.left: parent.left
                anchors.right: parent.right
                anchors.top: parent.top
                anchors.bottom: parent.bottom

                anchors.rightMargin: 220

                onPressed: {
                    ventana.startSystemMove()
                }
            }


            // ======================================
            // TÍTULO
            // ======================================

            Text {
                anchors.left: parent.left
                anchors.leftMargin: 30

                anchors.verticalCenter: parent.verticalCenter

                text: "AURORA"

                color: modoOscuro
                       ? textoOscuro
                       : textoClaro

                font.pixelSize: 22
                font.bold: true

                z: 2
            }


            // ======================================
            // BOTÓN TEMA
            // ======================================

            Rectangle {
                id: botonTema

                z: 10

                width: 40
                height: 40

                anchors.right: botonMinimizar.left
                anchors.rightMargin: 8

                anchors.verticalCenter: parent.verticalCenter

                radius: 10

                color: mouseTema.containsMouse
                       ? (modoOscuro
                          ? botonHoverOscuro
                          : botonHoverClaro)
                       : "transparent"

                Text {
                    anchors.centerIn: parent

                    text: modoOscuro ? "☀" : "☾"

                    color: modoOscuro
                           ? textoSecundarioOscuro
                           : textoSecundarioClaro

                    font.pixelSize: 18
                }

                MouseArea {
                    id: mouseTema

                    anchors.fill: parent

                    hoverEnabled: true

                    onClicked: {
                        modoOscuro = !modoOscuro
                    }
                }
            }

            // ======================================
            // BOTÓN CONFIGURACION
            // ======================================

            Rectangle {
                id: botonConfiguracion

                z: 10

                width: 40
                height: 40

                anchors.right: botonTema.left
                anchors.rightMargin: 8
                anchors.verticalCenter: parent.verticalCenter

                radius: 10

                color: mouseConfiguracion.containsMouse
                    ? (modoOscuro ? botonHoverOscuro : botonHoverClaro)
                    : "transparent"

                Text {
                    anchors.centerIn: parent
                    text: "⚙"
                    font.pixelSize: 20

                    color: modoOscuro
                        ? textoSecundarioOscuro
                        : textoSecundarioClaro
                }

                MouseArea {
                    id: mouseConfiguracion
                    anchors.fill: parent
                    hoverEnabled: true

                    onClicked: {
                        pantallaActual = pantallaActual === "configuracion"
                                        ? "inicio"
                                        : "configuracion"
                    }
                }
            }

            // ======================================
            // BOTÓN MINIMIZAR
            // ======================================

            Rectangle {
                id: botonMinimizar

                z: 10

                width: 40
                height: 40

                anchors.right: botonCompacto.left
                anchors.rightMargin: 8

                anchors.verticalCenter: parent.verticalCenter

                radius: 10

                color: mouseMinimizar.containsMouse
                       ? (modoOscuro
                          ? botonHoverOscuro
                          : botonHoverClaro)
                       : "transparent"

                Text {
                    anchors.centerIn: parent

                    text: "—"

                    color: modoOscuro
                           ? textoSecundarioOscuro
                           : textoSecundarioClaro

                    font.pixelSize: 17
                }

                MouseArea {
                    id: mouseMinimizar

                    anchors.fill: parent

                    hoverEnabled: true

                    onClicked: {
                        ventana.showMinimized()
                    }
                }
            }


            // ======================================
            // BOTÓN MODO COMPACTO
            // ======================================

            Rectangle {
                id: botonCompacto

                z: 10

                width: 40
                height: 40

                anchors.right: botonCerrar.left
                anchors.rightMargin: 8

                anchors.verticalCenter: parent.verticalCenter

                radius: 10

                color: mouseCompacto.containsMouse
                       ? (modoOscuro
                          ? botonHoverOscuro
                          : botonHoverClaro)
                       : "transparent"

                Text {
                    anchors.centerIn: parent

                    text: "□"

                    color: modoOscuro
                           ? textoSecundarioOscuro
                           : textoSecundarioClaro

                    font.pixelSize: 17
                }

                MouseArea {
                    id: mouseCompacto

                    anchors.fill: parent

                    hoverEnabled: true

                    onClicked: {
                        activarModoCompacto()
                    }
                }
            }


            // ======================================
            // BOTÓN CERRAR
            // ======================================

            Rectangle {
                id: botonCerrar

                z: 10

                width: 40
                height: 40

                anchors.right: parent.right
                anchors.rightMargin: 20

                anchors.verticalCenter: parent.verticalCenter

                radius: 10

                color: mouseCerrar.containsMouse
                       ? "#ef4444"
                       : "transparent"

                Text {
                    anchors.centerIn: parent

                    text: "×"

                    color: mouseCerrar.containsMouse
                           ? "white"
                           : (modoOscuro
                              ? textoSecundarioOscuro
                              : textoSecundarioClaro)

                    font.pixelSize: 22
                }

                MouseArea {
                    id: mouseCerrar

                    anchors.fill: parent

                    hoverEnabled: true

                    onClicked: {
                        Qt.quit()
                    }
                }
            }
        }


        // ==========================================
        // NÚCLEO DE AURORA
        // ==========================================

        Rectangle {
            id: nucleo

            width: modoCompacto ? 90 : 180
            height: modoCompacto ? 90 : 180

            radius: width / 2

            anchors.centerIn: parent

            color: modoOscuro
                   ? nucleoOscuro
                   : nucleoClaro

            border.width: 2
            border.color: fondo.colorAurora

            Behavior on width {
                NumberAnimation {
                    duration: 300
                }
            }

            Behavior on height {
                NumberAnimation {
                    duration: 300
                }
            }

            Behavior on border.color {
                ColorAnimation {
                    duration: 400
                }
            }

            Behavior on color {
                ColorAnimation {
                    duration: 250
                }
            }


            // ======================================
            // AURA EXTERIOR
            // ======================================

            Rectangle {
                width: parent.width * 0.83
                height: parent.height * 0.83

                radius: width / 2

                anchors.centerIn: parent

                color: fondo.colorAurora

                opacity: 0.08

                Behavior on color {
                    ColorAnimation {
                        duration: 400
                    }
                }
            }


            // ======================================
            // AURA INTERIOR
            // ======================================

            Rectangle {
                width: parent.width * 0.61
                height: parent.height * 0.61

                radius: width / 2

                anchors.centerIn: parent

                color: fondo.colorAurora

                opacity: 0.15

                Behavior on color {
                    ColorAnimation {
                        duration: 400
                    }
                }
            }


            // ======================================
            // NÚCLEO
            // ======================================

            Rectangle {
                width: parent.width * 0.25
                height: parent.height * 0.25

                radius: width / 2

                anchors.centerIn: parent

                color: fondo.colorAurora

                Behavior on color {
                    ColorAnimation {
                        duration: 400
                    }
                }
            }
        }


        // ==========================================
        // ESTADO
        // ==========================================

        Text {
            id: estadoTexto

            anchors.horizontalCenter: parent.horizontalCenter

            anchors.top: parent.top
            anchors.topMargin: 90

            text: "Esperando..."

            color: fondo.colorAurora

            font.pixelSize: 16

            visible: !modoCompacto && pantallaActual === "inicio"

            Behavior on color {
                ColorAnimation {
                    duration: 400
                }
            }
        }


        // ==========================================
        // ÚLTIMO COMANDO
        // ==========================================

        Text {
            id: comandoTexto

            anchors.horizontalCenter: parent.horizontalCenter

            anchors.bottom: parent.bottom
            anchors.bottomMargin: 90

            text: "Decime algo..."

            color: modoOscuro
                   ? "#66667a"
                   : "#777788"

            font.pixelSize: 18

            visible: !modoCompacto && pantallaActual === "inicio"

            Behavior on color {
                ColorAnimation {
                    duration: 250
                }
            }
        }


        // ==========================================
        // LÍNEA INFERIOR
        // ==========================================

        Rectangle {
            anchors.horizontalCenter: parent.horizontalCenter

            anchors.bottom: parent.bottom
            anchors.bottomMargin: 35

            width: 250
            height: 3

            radius: 2

            color: fondo.colorAurora

            opacity: 0.5

            visible: !modoCompacto && pantallaActual === "inicio"

            Behavior on color {
                ColorAnimation {
                    duration: 400
                }
            }
        }


        // ==========================================
        // CONFIGURACION
        // ==========================================

        Rectangle {
            id: panelConfiguracion

            z: 5

            anchors.top: parent.top
            anchors.bottom: parent.bottom
            anchors.left: parent.left
            anchors.right: parent.right

            anchors.topMargin: 90
            anchors.bottomMargin: 35
            anchors.leftMargin: 90
            anchors.rightMargin: 90

            visible: !modoCompacto && pantallaActual === "configuracion"

            property real nivelMicrofono: 0

            color: modoOscuro ? "#11111b" : "#f4f4f8"

            border.color: modoOscuro ? "#25253a" : "#d8d8e2"
            border.width: 1
            radius: 18

            Connections {
                target: aurora

                function onVolumenCambiado(volumen) {
                    panelConfiguracion.nivelMicrofono = volumen
                }
            }

            Behavior on color {
                ColorAnimation {
                    duration: 200
                }
            }

            property var dispositivos: []

            function actualizarDispositivos() {

                let lista = [{
                    indice: -1,
                    nombre: "Predeterminado de Windows"
                }]

                let encontrados = aurora.obtenerMicrofonos()

                for (let i = 0; i < encontrados.length; i++) {
                    lista.push(encontrados[i])
                }

                dispositivos = lista

                let seleccionado = aurora.obtenerMicrofonoSeleccionado()

                for (let i = 0; i < dispositivos.length; i++) {
                    if (dispositivos[i].indice === seleccionado) {
                        selectorMicrofono.currentIndex = i
                        return
                    }
                }

                selectorMicrofono.currentIndex = 0
            }

            Column {
                anchors.fill: parent

                anchors.leftMargin: 28
                anchors.rightMargin: 28
                anchors.topMargin: 26
                anchors.bottomMargin: 26

                spacing: 16

                Text {
                    text: "Configuración"
                    color: modoOscuro ? textoOscuro : textoClaro
                    font.pixelSize: 27
                    font.bold: true
                }

                Text {
                    text: "Personalizá el funcionamiento de Aurora."
                    color: modoOscuro
                        ? textoSecundarioOscuro
                        : textoSecundarioClaro
                    font.pixelSize: 14
                }

                Rectangle {
                    width: parent.width
                    height: 1
                    color: modoOscuro ? bordeOscuro : bordeClaro
                }

                // CONFIGURACIÓN DE AUDIO

                Row {
                    spacing: 12

                    Text {
                        text: "🎙"
                        font.pixelSize: 23
                        color: fondo.colorAurora
                    }

                    Column {
                        spacing: 4

                        Text {
                            text: "Micrófono"
                            font.pixelSize: 19
                            font.bold: true
                            color: modoOscuro ? textoOscuro : textoClaro
                        }

                        Text {
                            text: "Dispositivo utilizado para escuchar tus comandos."
                            font.pixelSize: 12
                            color: modoOscuro
                                ? textoSecundarioOscuro
                                : textoSecundarioClaro
                        }
                    }
                }

                Text {
                    text: "DISPOSITIVO DE ENTRADA"
                    font.pixelSize: 11
                    font.bold: true
                    color: modoOscuro
                        ? textoSecundarioOscuro
                        : textoSecundarioClaro
                }

                
                ComboBox {
                    id: selectorMicrofono

                    width: parent.width
                    height: 45

                    model: panelConfiguracion.dispositivos
                    textRole: "nombre"

                    displayText: currentIndex >= 0
                                ? currentText
                                : "Seleccionar micrófono..."

                    // Fondo del selector cerrado
                    background: Rectangle {
                        color: modoOscuro ? "#1b1b29" : "#ffffff"
                        border.color: modoOscuro ? "#39394b" : "#d8d8e2"
                        radius: 8
                    }

                    // Texto del selector
                    contentItem: Text {
                        leftPadding: 12
                        rightPadding: 30

                        text: selectorMicrofono.displayText

                        color: modoOscuro ? "#ffffff" : "#20202a"
                        verticalAlignment: Text.AlignVCenter
                        elide: Text.ElideRight
                        font.pixelSize: 13
                    }

                    // Flecha
                    indicator: Text {
                        x: selectorMicrofono.width - width - 12
                        anchors.verticalCenter: parent.verticalCenter

                        text: "⌄"
                        color: modoOscuro ? "#aaaaaa" : "#555566"
                        font.pixelSize: 18
                    }

                    // Lista desplegable
                    delegate: ItemDelegate {
                        width: selectorMicrofono.width
                        height: 40

                        contentItem: Text {
                            text: modelData.nombre

                            color: modoOscuro ? "#ffffff" : "#20202a"

                            verticalAlignment: Text.AlignVCenter
                            elide: Text.ElideRight
                            font.pixelSize: 12
                        }

                        background: Rectangle {
                            color: parent.highlighted
                                ? "#7167ff"
                                : (modoOscuro ? "#1b1b29" : "#ffffff")
                        }
                    }

                    popup: Popup {
                        y: selectorMicrofono.height + 4
                        width: selectorMicrofono.width

                        padding: 4

                        implicitHeight: Math.min(
                            contentItem.implicitHeight + padding * 2,
                            240
                        )

                        contentItem: ListView {
                            clip: true

                            implicitHeight: contentHeight

                            model: selectorMicrofono.popup.visible
                                ? selectorMicrofono.delegateModel
                                : null

                            currentIndex: selectorMicrofono.highlightedIndex

                            ScrollIndicator.vertical: ScrollIndicator {}
                        }

                        background: Rectangle {
                            color: modoOscuro ? "#151522" : "#ffffff"
                            border.color: modoOscuro ? "#39394b" : "#d8d8e2"
                            radius: 8
                        }
                    }

                    onActivated: function(index) {
                        let dispositivo = panelConfiguracion.dispositivos[index]

                        let resultado = aurora.seleccionarMicrofono(
                            dispositivo.indice
                        )

                        estadoMicrofono.text = resultado
                            ? "Micrófono actualizado correctamente."
                            : "No se pudo cambiar el micrófono."

                        estadoMicrofono.color = resultado ? "#22c55e" : "#ef4444"
                    }
                }

                Column {
                    width: parent.width
                    spacing: 9

                    Row {
                        width: parent.width
                        height: 20

                        Text {
                            width: parent.width - porcentaje.width
                            height: parent.height

                            verticalAlignment: Text.AlignVCenter

                            text: "NIVEL DE ENTRADA"

                            font.pixelSize: 11
                            font.bold: true

                            color: modoOscuro
                                ? textoSecundarioOscuro
                                : textoSecundarioClaro
                        }

                        Text {
                            id: porcentaje

                            height: parent.height

                            verticalAlignment: Text.AlignVCenter

                            text: Math.round(panelConfiguracion.nivelMicrofono) + "%"

                            font.pixelSize: 12
                            font.bold: true

                            color: "#8b7cff"
                        }
                    }

                    Rectangle {
                        width: parent.width
                        height: 9
                        radius: 5

                        color: modoOscuro ? "#292938" : "#dedee8"

                        clip: true

                        Rectangle {
                            height: parent.height

                            width: parent.width *
                                panelConfiguracion.nivelMicrofono / 100

                            radius: 5
                            color: "#8273ff"

                            Behavior on width {
                                NumberAnimation {
                                    duration: 100
                                    easing.type: Easing.OutQuad
                                }
                            }
                        }
                    }

                    Text {
                        text: panelConfiguracion.nivelMicrofono > 3
                            ? "Micrófono captando audio"
                            : "Esperando entrada de audio..."

                        font.pixelSize: 11

                        color: modoOscuro
                            ? textoSecundarioOscuro
                            : textoSecundarioClaro
                    }
                }


                Text {
                    id: estadoMicrofono

                    text: "Seleccioná el dispositivo que querés utilizar."
                    font.pixelSize: 12

                    color: modoOscuro
                        ? textoSecundarioOscuro
                        : textoSecundarioClaro
                }

                Rectangle {
                    width: parent.width
                    height: 42

                    radius: 10

                    color: mouseActualizar.containsMouse
                        ? (modoOscuro ? "#29283d" : "#eeeeF8")
                        : (modoOscuro ? "#1b1b29" : "#ffffff")

                    border.color: modoOscuro ? bordeOscuro : bordeClaro

                    Text {
                        anchors.centerIn: parent
                        text: "↻  Actualizar dispositivos"

                        color: modoOscuro ? textoOscuro : textoClaro
                        font.pixelSize: 13
                    }

                    MouseArea {
                        id: mouseActualizar

                        anchors.fill: parent
                        hoverEnabled: true

                        onClicked: {
                            panelConfiguracion.actualizarDispositivos()
                            estadoMicrofono.text = "Lista de dispositivos actualizada."
                        }
                    }
                }
            }

            Component.onCompleted: {
                actualizarDispositivos()
            }
        }



        // ==========================================
        // BOTÓN VOLVER DEL MODO COMPACTO
        // ==========================================

        Rectangle {
            id: botonExpandir

            z: 10

            width: 32
            height: 28

            anchors.bottom: parent.bottom
            anchors.right: parent.right

            anchors.bottomMargin: 8
            anchors.rightMargin: 8

            radius: 7

            color: mouseExpandir.containsMouse
                   ? (modoOscuro
                      ? botonHoverOscuro
                      : botonHoverClaro)
                   : "transparent"

            visible: modoCompacto

            Text {
                anchors.centerIn: parent

                text: "↗"

                color: modoOscuro
                       ? textoSecundarioOscuro
                       : textoSecundarioClaro

                font.pixelSize: 17
            }

            MouseArea {
                id: mouseExpandir

                anchors.fill: parent

                hoverEnabled: true

                onClicked: {
                    activarModoNormal()
                }
            }
        }


        // ==========================================
        // CONTROLES DEL MODO COMPACTO
        // ==========================================

        Row {
            id: controlesCompacto

            z: 10

            anchors.top: parent.top
            anchors.right: parent.right

            anchors.topMargin: 8
            anchors.rightMargin: 8

            spacing: 4

            visible: modoCompacto


            // ======================================
            // CAMBIAR TEMA
            // ======================================

            Rectangle {
                width: 30
                height: 28

                radius: 7

                color: mouseTemaCompacto.containsMouse
                       ? (modoOscuro
                          ? botonHoverOscuro
                          : botonHoverClaro)
                       : "transparent"

                Text {
                    anchors.centerIn: parent

                    text: modoOscuro ? "☀" : "☾"

                    color: modoOscuro
                           ? textoSecundarioOscuro
                           : textoSecundarioClaro

                    font.pixelSize: 15
                }

                MouseArea {
                    id: mouseTemaCompacto

                    anchors.fill: parent

                    hoverEnabled: true

                    onClicked: {
                        modoOscuro = !modoOscuro
                    }
                }
            }


            // ======================================
            // MINIMIZAR
            // ======================================

            Rectangle {
                width: 30
                height: 28

                radius: 7

                color: mouseMinCompacto.containsMouse
                       ? (modoOscuro
                          ? botonHoverOscuro
                          : botonHoverClaro)
                       : "transparent"

                Text {
                    anchors.centerIn: parent

                    text: "—"

                    color: modoOscuro
                           ? textoSecundarioOscuro
                           : textoSecundarioClaro

                    font.pixelSize: 17
                }

                MouseArea {
                    id: mouseMinCompacto

                    anchors.fill: parent

                    hoverEnabled: true

                    onClicked: {
                        ventana.showMinimized()
                    }
                }
            }


            // ======================================
            // CERRAR
            // ======================================

            Rectangle {
                width: 30
                height: 28

                radius: 7

                color: mouseCerrarCompacto.containsMouse
                       ? "#ef4444"
                       : "transparent"

                Text {
                    anchors.centerIn: parent

                    text: "×"

                    color: mouseCerrarCompacto.containsMouse
                           ? "white"
                           : (modoOscuro
                              ? textoSecundarioOscuro
                              : textoSecundarioClaro)

                    font.pixelSize: 19
                }

                MouseArea {
                    id: mouseCerrarCompacto

                    anchors.fill: parent

                    hoverEnabled: true

                    onClicked: {
                        Qt.quit()
                    }
                }
            }
        }


        // ==========================================
        // ARRASTRAR MODO COMPACTO
        // ==========================================

        MouseArea {
            id: arrastrarCompacto

            anchors.left: parent.left
            anchors.right: parent.right
            anchors.top: parent.top
            anchors.bottom: parent.bottom

            anchors.topMargin: 38
            anchors.bottomMargin: 32

            visible: modoCompacto

            property point posicionInicial
            property point ventanaInicial

            onPressed: {
                posicionInicial = Qt.point(
                    mouseX,
                    mouseY
                )

                ventanaInicial = Qt.point(
                    ventana.x,
                    ventana.y
                )
            }

            onPositionChanged: {
                if (pressed) {

                    ventana.x =
                            ventanaInicial.x +
                            (mouseX - posicionInicial.x)

                    ventana.y =
                            ventanaInicial.y +
                            (mouseY - posicionInicial.y)
                }
            }
        }


        // ==========================================
        // COMUNICACIÓN PYTHON → QML
        // ==========================================

        Connections {
            target: aurora

            function onVentanaDespertada() {
                ventana.showNormal()
                ventana.raise()
                ventana.requestActivate()
            }

            function onEstadoCambiado(estado) {

                if (estado === "escuchando") {

                    estadoTexto.text = "Escuchando..."

                    fondo.colorAurora = "#3b82f6"

                } else if (estado === "procesando") {

                    estadoTexto.text = "Pensando..."

                    fondo.colorAurora = "#f59e0b"

                } else if (estado === "hablando") {

                    estadoTexto.text = "Hablando..."

                    fondo.colorAurora = "#22c55e"

                } else {

                    estadoTexto.text = "Esperando..."

                    fondo.colorAurora = "#7167ff"
                }
            }

            function onComandoCambiado(comando) {

                comandoTexto.text = comando
            }
        }
    }


    // ==========================================
    // MODO COMPACTO
    // ==========================================

    function activarModoCompacto() {

        modoCompacto = true

        ventana.width = anchoCompacto
        ventana.height = altoCompacto

        ventana.x = 20
        ventana.y = 20
    }


    // ==========================================
    // MODO NORMAL
    // ==========================================

    function activarModoNormal() {

        modoCompacto = false

        ventana.width = anchoNormal
        ventana.height = altoNormal

        ventana.x = (Screen.width - anchoNormal) / 2
        ventana.y = (Screen.height - altoNormal) / 2
    }
}