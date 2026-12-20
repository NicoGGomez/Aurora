
import speech_recognition as sr


class Escuchar:

    @staticmethod
    def escuchar(r, source, timeout=None, phrase_time_limit=8):
        """Reconoce voz para activación e interrupciones."""

        try:
            audio = r.listen(
                source,
                timeout=timeout,
                phrase_time_limit=phrase_time_limit
            )

            texto = r.recognize_google(audio, language="es-AR")
            return texto.lower()

        except sr.UnknownValueError:
            return None

        except sr.WaitTimeoutError:
            return None

        except sr.RequestError as error:
            print("❌ Error con Google Speech:", error)
            return None

        except Exception as error:
            print("❌ Error escuchando:", error)
            return None

    @staticmethod
    def escuchar_audio(r, source, phrase_time_limit=12, timeout=6):
        """Captura audio para transcribir posteriormente con Whisper local."""

        try:
            audio = r.listen(
                source,
                timeout=timeout,
                phrase_time_limit=phrase_time_limit
            )

            return audio.get_wav_data()

        except sr.WaitTimeoutError:
            return None

        except Exception as error:
            print("❌ Error capturando audio:", error)
            return None
