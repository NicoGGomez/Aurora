from typing import Optional
from faster_whisper import WhisperModel
import tempfile
import os
import wave


class AnalizadorAudio:

    def __init__(self, modelo="small"):
        print(f"🎙️ Cargando Whisper local ({modelo})...")
        self.modelo = WhisperModel(
            modelo,
            device="cpu",
            compute_type="int8",
            cpu_threads=4,
            num_workers=1
        )
        print("🟢 Whisper local configurado.")

    def transcribir_audio(self, audio_wav: bytes) -> Optional[str]:
        if not audio_wav:
            return None

        archivo_temporal = None
        try:
            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as archivo:
                archivo.write(audio_wav)
                archivo_temporal = archivo.name

            # Evita mandar a Whisper archivos WAV vacíos o prácticamente nulos.
            try:
                with wave.open(archivo_temporal, "rb") as wav:
                    duracion = wav.getnframes() / float(wav.getframerate())
                    if duracion < 0.25:
                        print(f"🔇 Audio demasiado corto ({duracion:.2f}s), descartado.")
                        return None
            except (wave.Error, ZeroDivisionError):
                print("⚠️ WAV inválido; audio descartado.")
                return None

            segmentos, informacion = self.modelo.transcribe(
                archivo_temporal,
                language="es",
                task="transcribe",
                beam_size=1,
                best_of=1,
                temperature=0.0,
                vad_filter=True,
                vad_parameters={
                    "min_silence_duration_ms": 450,
                    "speech_pad_ms": 250
                },
                condition_on_previous_text=False,
                no_speech_threshold=0.65,
                compression_ratio_threshold=2.4,
                initial_prompt=(
                    "Español argentino rioplatense. Conversación natural con una "
                    "asistente virtual llamada Aurora. Puede recibir órdenes para "
                    "controlar una computadora y responder preguntas generales. "
                    "Respetar las palabras pronunciadas y no inventar contenido."
                )
            )

            textos = []
            for segmento in segmentos:
                fragmento = segmento.text.strip()
                if fragmento:
                    textos.append(fragmento)
            texto = " ".join(textos).strip()

            if texto:
                print("📝 Transcripción local:", texto)
            return texto or None

        except Exception as error:
            print(f"❌ Error transcribiendo con Whisper: {error}")
            return None
        finally:
            if archivo_temporal and os.path.exists(archivo_temporal):
                try:
                    os.remove(archivo_temporal)
                except OSError:
                    pass
