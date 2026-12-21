import speech_recognition as sr


class Escuchar:

    @staticmethod
    def escuchar(
        analizador_audio,
        r,
        source,
        timeout=None,
        phrase_time_limit=8
    ):
        """Captura una frase y la transcribe localmente con Whisper."""
        try:
            audio = r.listen(
                source,
                timeout=timeout,
                phrase_time_limit=phrase_time_limit
            )
            texto = analizador_audio.transcribir_audio(audio.get_wav_data())
            if texto:
                print(f"👂 Whisper reconoció: {texto}")
            return texto.lower().strip() if texto else None
        except sr.WaitTimeoutError:
            return None
        except Exception as error:
            print(f"❌ Error escuchando con Whisper: {error}")
            return None

    @staticmethod
    def escuchar_audio(r, source, phrase_time_limit=12, timeout=6):
        """Captura una sola frase; no la transcribe ni la encola."""
        try:
            print("🎧 Esperando intervención...")
            audio = r.listen(
                source,
                timeout=timeout,
                phrase_time_limit=phrase_time_limit
            )
            audio_wav = audio.get_wav_data()
            if not audio_wav:
                return None
            print(f"✅ Audio capturado: {len(audio_wav)} bytes")
            return audio_wav
        except sr.WaitTimeoutError:
            return None
        except Exception as error:
            print(f"❌ Error capturando audio: {error}")
            return None
