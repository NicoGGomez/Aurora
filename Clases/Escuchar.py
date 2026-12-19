import speech_recognition as sr


class Escuchar:

    @staticmethod
    def escuchar(r, source):
        """Reconocimiento de voz usado para detectar la palabra de activación."""
        try:
            audio = r.listen(source, timeout=None, phrase_time_limit=8)
            texto = r.recognize_google(audio, language="es-AR")
            return texto.lower()
        except sr.UnknownValueError:
            return None
        except sr.RequestError as error:
            print("❌ Error con Google Speech:", error)
            return None
        except Exception as error:
            print("❌ Error escuchando:", error)
            return None

    @staticmethod
    def escuchar_audio(r, source, phrase_time_limit=12, timeout=6):
        """Captura audio sin transcribirlo; Whisper realizará la transcripción."""
        try:
            audio = r.listen(
                source,
                timeout=timeout,
                phrase_time_limit=phrase_time_limit,
            )
            return audio.get_wav_data()
        except sr.WaitTimeoutError:
            # Es normal en modo conversación: se usa para controlar la inactividad.
            return None
        except Exception as error:
            print("❌ Error capturando audio:", error)
            return None
