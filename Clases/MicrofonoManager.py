
import speech_recognition as sr
from PySide6.QtCore import QObject, QSettings


class MicrofonoManager(QObject):

    def __init__(self):
        super().__init__()

        self.settings = QSettings("Aurora", "AuroraAssistant")

        self.indice = self.settings.value(
            "microfono/indice",
            -1,
            type=int
        )

    @staticmethod
    def es_micro(nombre):

        nombre = nombre.lower()

        palabras_excluidas = [
            "altavoz",
            "speakers",
            "stereo mix",
            "mezcla estéreo",
            "loopback",
            "output",
            "wave",
            "steam streaming"
        ]

        return not any(
            palabra in nombre
            for palabra in palabras_excluidas
        )

    def obtener_microfonos(self):

        pyaudio_module = sr.Microphone.get_pyaudio()
        audio = pyaudio_module.PyAudio()

        dispositivos = []
        nombres_agregados = set()

        try:
            for indice in range(audio.get_device_count()):

                info = audio.get_device_info_by_index(indice)

                if info.get("maxInputChannels", 0) <= 0:
                    continue

                nombre = info.get("name", "").strip()

                if not nombre:
                    continue

                if not self.es_micro(nombre):
                    continue

                nombre_normalizado = nombre.lower()

                if nombre_normalizado in nombres_agregados:
                    continue

                nombres_agregados.add(nombre_normalizado)

                dispositivos.append({
                    "indice": indice,
                    "nombre": nombre
                })

        finally:
            audio.terminate()

        print(f"🎙️ Micrófonos detectados: {len(dispositivos)}")

        return dispositivos

    def obtener_indice(self):
        return self.indice

    def seleccionar(self, indice):

        indice = int(indice)

        dispositivos = self.obtener_microfonos()

        if indice != -1 and not any(
            dispositivo["indice"] == indice
            for dispositivo in dispositivos
        ):
            return False

        self.indice = indice

        self.settings.setValue(
            "microfono/indice",
            indice
        )

        return True

    def crear_microfono(self):

        if self.indice == -1:
            return sr.Microphone()

        return sr.Microphone(
            device_index=self.indice
        )
