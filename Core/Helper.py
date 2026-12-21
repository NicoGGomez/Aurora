import pyttsx3
import os
import webbrowser
import random
import winsound
import unicodedata
import subprocess
import webbrowser
import threading
import time
import queue
import pythoncom

from Comandos.Busqueda import Busqueda
from Datos.Aplicaciones import APLICACIONES

class Helper:

    # Cada respuesta tiene una generación. Al interrumpir, la generación cambia:
    # el hilo TTS detiene el mensaje actual y descarta cualquier mensaje anterior.
    _cola_voz = queue.Queue()
    _hilo_voz = None
    _lock_voz = threading.Lock()
    _estado_lock = threading.RLock()
    _pendientes_voz = 0
    _hablando = threading.Event()
    _generacion_voz = 0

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
    def _actualizar_estado_voz(cls):
        if cls._pendientes_voz > 0:
            cls._hablando.set()
        else:
            cls._hablando.clear()

    @classmethod
    def _procesar_voz(cls):
        pythoncom.CoInitialize()
        print("🟢 Hilo de voz iniciado")
        try:
            while True:
                elemento = cls._cola_voz.get()
                try:
                    if elemento is None:
                        return

                    generacion, texto = elemento
                    with cls._estado_lock:
                        vigente = generacion == cls._generacion_voz
                    if not vigente:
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
                            with cls._estado_lock:
                                vigente = generacion == cls._generacion_voz
                            if not vigente:
                                voz.stop()
                                break
                            voz.iterate()
                            time.sleep(0.01)

                        try:
                            voz.endLoop()
                        except Exception:
                            pass

                        with cls._estado_lock:
                            vigente = generacion == cls._generacion_voz
                        if vigente:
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
                    if elemento is not None:
                        with cls._estado_lock:
                            cls._pendientes_voz = max(0, cls._pendientes_voz - 1)
                            cls._actualizar_estado_voz()
        finally:
            pythoncom.CoUninitialize()

    @classmethod
    def hablar(cls, texto):
        if not texto or not str(texto).strip():
            return
        texto = str(texto).strip()
        with cls._estado_lock:
            generacion = cls._generacion_voz
            cls._pendientes_voz += 1
            cls._actualizar_estado_voz()
        cls.iniciar_motor_voz()
        cls._cola_voz.put((generacion, texto))
        print("📥 Texto agregado a la cola de voz:", texto)

    @classmethod
    def interrumpir_voz(cls):
        """Invalida el mensaje actual y descarta los mensajes pendientes."""
        print("🛑 Interrumpiendo voz de Aurora...")
        with cls._estado_lock:
            cls._generacion_voz += 1
            # El mensaje que está reproduciéndose se descuenta cuando el worker
            # detecta el cambio de generación y termina. Los pendientes se drenan.
            while True:
                try:
                    elemento = cls._cola_voz.get_nowait()
                except queue.Empty:
                    break
                else:
                    cls._cola_voz.task_done()
                    if elemento is not None:
                        cls._pendientes_voz = max(0, cls._pendientes_voz - 1)
            cls._actualizar_estado_voz()
        print("✅ Interrupción solicitada")

    @classmethod
    def esta_hablando(cls):
        return cls._hablando.is_set()

    @classmethod
    def generacion_voz(cls):
        with cls._estado_lock:
            return cls._generacion_voz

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

    