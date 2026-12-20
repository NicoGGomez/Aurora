import pyttsx3
import os
import webbrowser
import random
import winsound
import unicodedata
import subprocess
import webbrowser
import threading
import queue
import pythoncom

from Clases.Busqueda import Busqueda
from Datos.Aplicaciones import APLICACIONES

class Helper:

    _cola_voz = queue.Queue()
    _hilo_voz = None
    _lock_voz = threading.Lock()
    _estado_lock = threading.Lock()
    _pendientes_voz = 0
    _hablando = threading.Event()
    _detener_voz = threading.Event()

    @classmethod
    def iniciar_motor_voz(cls):
        with cls._lock_voz:
            if cls._hilo_voz and cls._hilo_voz.is_alive():
                return

            cls._hilo_voz = threading.Thread(
                target=cls._procesar_voz,
                name="Aurora-TTS",
                daemon=True
            )
            cls._hilo_voz.start()

    
    @classmethod
    def _procesar_voz(cls):
        pythoncom.CoInitialize()
        print("🟢 Hilo de voz iniciado")

        try:
            while True:
                texto = cls._cola_voz.get()

                try:
                    if texto is None:
                        break

                    # Si se solicitó una interrupción, no reproducimos el mensaje.
                    if cls._detener_voz.is_set():
                        continue

                    print("🔊 Aurora hablando:", texto)

                    voz = None

                    try:
                        voz = pyttsx3.init()
                        voz.setProperty("rate", 175)
                        voz.setProperty("volume", 1.0)

                        voz.say(texto)
                        voz.startLoop(False)

                        while voz.isBusy():

                            # La interrupción se procesa desde este mismo hilo.
                            if cls._detener_voz.is_set():
                                voz.stop()
                                break

                            voz.iterate()
                            threading.Event().wait(0.01)

                        voz.endLoop()

                        if not cls._detener_voz.is_set():
                            print("✅ Aurora terminó de hablar")

                    except Exception as error:
                        print("❌ Error reproduciendo voz:", repr(error))

                    finally:
                        if voz is not None:
                            try:
                                voz.stop()
                            except Exception:
                                pass
                            del voz

                finally:
                    cls._cola_voz.task_done()

                    with cls._estado_lock:
                        cls._pendientes_voz = max(
                            0,
                            cls._pendientes_voz - 1
                        )

                        if cls._pendientes_voz == 0:
                            cls._hablando.clear()
                            cls._detener_voz.clear()

        finally:
            pythoncom.CoUninitialize()


    # @classmethod
    # def _procesar_voz(cls):
    #     # SAPI5 necesita que el hilo que usa COM inicialice su propio contexto.
    #     pythoncom.CoInitialize()
    #     print("🟢 Hilo de voz iniciado")

    #     try:
    #         while True:
    #             texto = cls._cola_voz.get()
    #             try:
    #                 if texto is None:
    #                     break

    #                 print("🔊 Aurora hablando:", texto)

    #                 # Se crea un motor nuevo por mensaje. Esto evita reutilizar
    #                 # una instancia de pyttsx3 que puede quedar bloqueada o muda
    #                 # después de una primera reproducción en Windows.
    #                 voz = None
    #                 try:
    #                     voz = pyttsx3.init()
    #                     voz.setProperty("rate", 175)
    #                     voz.setProperty("volume", 1.0)
    #                     voz.say(texto)
    #                     voz.runAndWait()
    #                     print("✅ Aurora terminó de hablar")
    #                 except Exception as error:
    #                     print("❌ Error reproduciendo voz:", repr(error))
    #                 finally:
    #                     if voz is not None:
    #                         try:
    #                             voz.stop()
    #                         except Exception:
    #                             pass
    #                         del voz

    #             finally:
    #                 cls._cola_voz.task_done()
    #                 with cls._estado_lock:
    #                     cls._pendientes_voz = max(0, cls._pendientes_voz - 1)
    #                     if cls._pendientes_voz == 0:
    #                         cls._hablando.clear()
    #     finally:
    #         pythoncom.CoUninitialize()

    @classmethod
    def hablar(cls, texto):
        if not texto or not str(texto).strip():
            return

        texto = str(texto).strip()
        print("📥 Texto recibido:", texto)

        # Marcamos ocupado antes de encolar para que el listener no se active
        # en el pequeño intervalo previo a que el hilo TTS tome el mensaje.
        with cls._estado_lock:
            cls._pendientes_voz += 1
            cls._hablando.set()

        cls.iniciar_motor_voz()
        cls._cola_voz.put(texto)
        print("📤 Texto agregado a la cola")

    @classmethod
    def interrumpir_voz(cls):
        """Detiene la voz actual y descarta mensajes pendientes."""

        print("🛑 Interrumpiendo voz de Aurora...")

        # Solicita al hilo TTS que detenga la reproducción actual.
        cls._detener_voz.set()

        # Descarta los mensajes que todavía no comenzaron a reproducirse.
        while True:
            try:
                cls._cola_voz.get_nowait()
                cls._cola_voz.task_done()

                with cls._estado_lock:
                    cls._pendientes_voz = max(
                        0,
                        cls._pendientes_voz - 1
                    )

            except queue.Empty:
                break

        print("✅ Interrupción solicitada")

    @classmethod
    def esta_hablando(cls):
        return cls._hablando.is_set()

    @staticmethod
    def limpiar_busqueda(texto):

        palabras_clave = [
            "aurora",
            "abrir",
            "reproducir",
            "poné",
            "poner",
            "buscá",
            "buscar",
            "youtube",
            "en",
            "internet"
        ]

        for palabra in palabras_clave:
            texto = texto.replace(palabra, "")

        return texto.strip()

    @staticmethod
    def abrir_aplicacion(app):

        app = app.lower().strip()
        app = Helper.limpiar_busqueda(app)

        if "configuracion" in app:

            os.system("start ms-settings:")
            return

        # Si tenemos la aplicación en nuestro diccionario
        if app in APLICACIONES:

            for ejecutable in APLICACIONES[app]:

                try:

                    resultado = subprocess.run(
                        ["where", ejecutable],
                        capture_output=True,
                        text=True
                    )

                    if resultado.returncode == 0:

                        ruta = resultado.stdout.splitlines()[0]

                        print(f"✅ Encontrado: {ruta}")

                        subprocess.Popen(
                            ruta,
                            shell=True
                        )

                        return

                except Exception as e:

                    print(f"⚠️ Error: {e}")

        # Buscar aplicación de forma general
        print(f"🔎 Buscando {app}")

        if Busqueda.busqueda_profunda(app):
            return

        # Si no encontró nada → Google
        print(f"🌐 No encontré {app}")
        Helper.hablar(f"No encontré {app}, así que abrí la aplicación web")

        webbrowser.open(
            f"https://www.google.com/search?q={app}"
        )

    @staticmethod
    def respuesta_aleatoria(respuestas):
        return random.choice(respuestas)

    @staticmethod
    def sonido_activacion():

        winsound.PlaySound(
            "Sonidos/activacion.wav",
            winsound.SND_FILENAME
        )

    @staticmethod
    def normalizar_texto(texto):

        texto = texto.lower().strip()

        texto = unicodedata.normalize(
            "NFD",
            texto
        )

        texto = "".join(
            c for c in texto
            if unicodedata.category(c) != "Mn"
        )

        return texto

    