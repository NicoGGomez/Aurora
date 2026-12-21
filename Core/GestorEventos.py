
import queue
import time

from Core.Helper import Helper


class GestorEventos:

    def __init__(self):
        self.eventos = queue.Queue(maxsize=1)

    def encolar_audio(
        self,
        audio_wav,
        durante_habla=False,
        generacion=None,
        interrupcion_confirmada=False,
        generacion_sesion=None
    ):
        if not audio_wav:
            return

        elemento = {
            "audio": audio_wav,
            "texto_directo": None,
            "durante_habla": durante_habla,
            "capturado_en": time.monotonic(),

            # Identifica la reproducción de Aurora.
            "generacion_voz": (
                Helper.generacion_voz()
                if generacion is None else generacion
            ),

            # Identifica la sesión conversacional.
            "generacion_sesion": generacion_sesion,

            "interrupcion_confirmada": interrupcion_confirmada
        }

        self._encolar(elemento)

    def encolar_texto_directo(
        self,
        texto,
        generacion_sesion=None
    ):
        texto = (texto or "").strip(" ,.!?¡¿")

        if not texto:
            return

        elemento = {
            "texto_directo": texto,
            "audio": None,
            "durante_habla": False,
            "capturado_en": time.monotonic(),
            "generacion_voz": Helper.generacion_voz(),
            "generacion_sesion": generacion_sesion,
            "interrupcion_confirmada": False
        }

        self._encolar(elemento)

    def _encolar(self, elemento):
        try:
            self.eventos.put_nowait(elemento)

        except queue.Full:
            try:
                self.eventos.get_nowait()
                self.eventos.task_done()

            except queue.Empty:
                pass

            try:
                self.eventos.put_nowait(elemento)

            except queue.Full:
                print("🔇 No se pudo agregar el evento.")

    def obtener_evento(self, timeout=0.5):
        return self.eventos.get(timeout=timeout)

    def finalizar_evento(self):
        self.eventos.task_done()

    def vaciar_cola_eventos(self):
        while True:
            try:
                self.eventos.get_nowait()
                self.eventos.task_done()

            except queue.Empty:
                break
