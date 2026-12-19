from typing import Optional


class AnalizadorAudio:
    """Transcribe audio capturado por el micrófono usando Groq + Whisper."""

    def __init__(self, cliente_groq):
        self.cliente_groq = cliente_groq

    def transcribir_audio(self, audio_wav: bytes) -> Optional[str]:
        if not audio_wav:
            return None

        try:
            resultado = self.cliente_groq.audio.transcriptions.create(
                file=("aurora.wav", audio_wav),
                model="whisper-large-v3-turbo",
                language="es",
                response_format="json",
                temperature=0.0,
                prompt=(
                    "Audio en español rioplatense. Es una persona hablando con "
                    "su asistente de computadora Aurora. Conservá nombres de "
                    "aplicaciones, canciones y sitios web."
                ),
            )
            texto = (resultado.text or "").strip()
            return texto or None

        except Exception as error:
            print(f"❌ Error transcribiendo audio con Whisper: {error}")
            return None
