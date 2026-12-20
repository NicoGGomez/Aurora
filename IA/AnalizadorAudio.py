
from typing import Optional
from faster_whisper import WhisperModel
import tempfile
import os


class AnalizadorAudio:

    def __init__(self, modelo="small"):
        print("🎙️ Cargando Whisper local...")

        self.modelo = WhisperModel(
            modelo,
            device="cpu",
            compute_type="int8"
        )

        print("🟢 Whisper local configurado.")

    def transcribir_audio(self, audio_wav: bytes) -> Optional[str]:

        if not audio_wav:
            return None

        archivo_temporal = None

        try:
            with tempfile.NamedTemporaryFile(
                suffix=".wav",
                delete=False
            ) as archivo:
                archivo.write(audio_wav)
                archivo_temporal = archivo.name

            segmentos, informacion = self.modelo.transcribe(
                archivo_temporal,
                language="es",
                beam_size=5,
                vad_filter=True,
                initial_prompt=(
                    "Español rioplatense. "
                    "El usuario habla con su asistente Aurora. "
                    "Puede mencionar aplicaciones, canciones y sitios web."
                )
            )

            texto = " ".join(
                segmento.text.strip()
                for segmento in segmentos
            )

            texto = texto.strip()

            if texto:
                print("📝 Transcripción local:", texto)

            return texto or None

        except Exception as error:
            print(f"❌ Error transcribiendo con Whisper local: {error}")
            return None

        finally:
            if archivo_temporal and os.path.exists(archivo_temporal):
                os.remove(archivo_temporal)
