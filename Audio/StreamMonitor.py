# Clase para interfaz visual (Detección de microfono)

from Core.Helper import Helper

import math
import struct
import time

class StreamMonitor:
    """Mide volumen y detecta el inicio de voz del usuario durante el TTS."""

    def __init__(self, stream, callback, recognizer, interrupcion_audio):
        self.stream = stream
        self.callback = callback
        self.recognizer = recognizer
        self.interrupcion_audio = interrupcion_audio

        self.ultimo_envio = 0
        self.lecturas_voz = 0
        self.ya_interrumpio = False

    def read(self, size):
        data = self.stream.read(size)

        try:
            cantidad = len(data) // 2
            if cantidad > 0:
                muestras = struct.unpack(
                    "<" + "h" * cantidad,
                    data[:cantidad * 2]
                )
                rms = math.sqrt(
                    sum(muestra * muestra for muestra in muestras) / cantidad
                )
                db = 20 * math.log10(max(rms / 32768, 0.000001))
                volumen = max(0, min(100, (db + 60) * 100 / 60))

                ahora = time.monotonic()
                if ahora - self.ultimo_envio >= 0.08:
                    self.callback(volumen)
                    self.ultimo_envio = ahora

                # El umbral se adapta al nivel de ruido medido por SpeechRecognition.
                # Se exigen dos bloques consecutivos para reducir falsos positivos.
                umbral = max(900.0, float(self.recognizer.energy_threshold) * 1.35)
                if Helper.esta_hablando() and rms >= umbral:
                    self.lecturas_voz += 1
                else:
                    self.lecturas_voz = 0
                    if not Helper.esta_hablando():
                        self.ya_interrumpio = False

                if (
                    self.lecturas_voz >= 2
                    and Helper.esta_hablando()
                    and not self.ya_interrumpio
                ):
                    self.ya_interrumpio = True
                    self.interrupcion_audio.set()
                    print("🛑 Voz detectada mientras Aurora hablaba: deteniendo TTS.")
                    Helper.interrumpir_voz()

        except Exception as error:
            print("Error midiendo audio:", error)

        return data

    def close(self):
        return self.stream.close()

    def __getattr__(self, nombre):
        return getattr(self.stream, nombre)