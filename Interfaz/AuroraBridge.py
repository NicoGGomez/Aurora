from PySide6.QtCore import QObject, Signal, Slot
import threading

class AuroraBridge(QObject):

    estadoCambiado = Signal(str)
    comandoCambiado = Signal(str)
    ventanaDespertada = Signal()
    volumenCambiado = Signal(float)

    def __init__(self, microfono_manager):
        super().__init__()

        self.estadoActual = ""
        self.microfono_manager = microfono_manager
        self.cambio_microfono = threading.Event()

    @Slot(str)
    def cambiarEstado(self, estado):
        if self.estadoActual == estado:
            return

        self.estadoActual = estado
        print(f"🖥️ Estado interfaz: {estado}")
        self.estadoCambiado.emit(estado)

    @Slot(str)
    def mostrarComando(self, comando):
        self.comandoCambiado.emit(comando)

    @Slot(result="QVariantList")
    def obtenerMicrofonos(self):
        return self.microfono_manager.obtener_microfonos()

    @Slot(result=int)
    def obtenerMicrofonoSeleccionado(self):
        return self.microfono_manager.obtener_indice()

    @Slot(int, result=bool)
    def seleccionarMicrofono(self, indice):

        if not self.microfono_manager.seleccionar(indice):
            return False

        print(f"🎙️ Micrófono seleccionado: {indice}")

        self.cambio_microfono.set()

        return True

    def actualizarVolumen(self, volumen):
        self.volumenCambiado.emit(volumen)