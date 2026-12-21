
from faster_whisper import WhisperModel
import tempfile
import os


class WhisperLocal:

    def __init__(self, modelo="small"):
        print("Cargando Whisper local...")

        self.modelo = WhisperModel(
            modelo,
            device="cpu",
            compute_type="int8"
        )

        print("Whisper local listo.")

    def transcribir_audio(self, audio_wav):

        archivo_temporal = None

        try:
            with tempfile.NamedTemporaryFile(
                suffix=".wav",
                delete=False
            ) as archivo:
                archivo.write(audio_wav)
                archivo_temporal = archivo.name

            segmentos, info = self.modelo.transcribe(
                archivo_temporal,
                language="es",
                beam_size=5,
                vad_filter=True
            )

            texto = " ".join(
                segmento.text.strip()
                for segmento in segmentos
            )

            return texto.strip()

        except Exception as error:
            print("Error en Whisper local:", error)
            return None

        finally:
            if archivo_temporal and os.path.exists(archivo_temporal):
                os.remove(archivo_temporal)
