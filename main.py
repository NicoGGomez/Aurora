from PySide6.QtWidgets import QApplication
from PySide6.QtQml import QQmlApplicationEngine
from PySide6.QtCore import QObject, Signal, Slot

import os
import re
import speech_recognition as sr
import threading
import queue
import sys
import time

from dotenv import load_dotenv
from groq import Groq

from IA.AnalizadorAudio import AnalizadorAudio
from IA.MotorIA import MotorIA
from Clases.Sonido import Sonido
from Clases.Escuchar import Escuchar
from Clases.Helper import Helper
from Clases.Comandos import Comandos
from Clases.ComandosCustom import ComandosCustom
from Clases.ComandoYT import ComandoYT
from Clases.ComandoSpotify import ComandoSpotify

from Datos.Respuestas import SALUDOS, RESPUESTAS_ACTIVACION, RESPUESTAS_NO_ENTENDI


class AuroraBridge(QObject):
    estadoCambiado = Signal(str)
    comandoCambiado = Signal(str)
    ventanaDespertada = Signal()

    estadoActual = ""

    @Slot(str)
    def cambiarEstado(self, estado):
        if self.estadoActual == estado:
            return
        self.estadoActual = estado
        print(f"🖥️ Estado interfaz: {estado}")
        self.estadoCambiado.emit(estado)

    @Slot(str)
    def mostrarComando(self, comando):
        self.comandoCambiado.emit(comando)


# =========================
# CONFIGURACIÓN
# =========================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(BASE_DIR, ".env"))

r = sr.Recognizer()
r.pause_threshold = 0.8
r.non_speaking_duration = 0.5
r.phrase_threshold = 0.3
r.dynamic_energy_threshold = True
r.dynamic_energy_adjustment_damping = 0.15
r.dynamic_energy_ratio = 1.5

microfono = sr.Microphone()
eventos = queue.Queue()
ejecutando = threading.Event()
ejecutando.set()

# Sesión conversacional activa después de detectar la palabra de activación.
sesion_activa = threading.Event()
DURACION_SESION = 60  # segundos sin detectar una nueva intervención

api_key = os.getenv("GROQ_API_KEY")
analizador_audio = None
motor_ia = None

if api_key:
    cliente_groq = Groq(api_key=api_key)
    analizador_audio = AnalizadorAudio(cliente_groq)
    motor_ia = MotorIA(cliente_groq)
    print("🟢 Whisper y MotorIA configurados.")
else:
    print("⚠️ Falta GROQ_API_KEY en el archivo .env. La IA no estará disponible.")


with microfono as source:
    print("🎙️ Calibrando micrófono...")
    r.adjust_for_ambient_noise(source, duration=2)
print("🟢 Micrófono listo")


def ejecutar_intencion(intencion):
    """Ejecuta únicamente acciones explícitamente permitidas por MotorIA."""
    accion = intencion["accion"]
    parametros = intencion.get("parametros", {})

    if accion == "abrir_aplicacion":
        aplicacion = str(parametros.get("aplicacion", "")).strip()
        if not aplicacion:
            return False
        Helper.abrir_aplicacion(aplicacion)

    elif accion == "buscar_archivo":
        nombre = str(parametros.get("nombre", "")).strip()
        if not nombre:
            return False
        Comandos.buscar_y_abrir_dispositivo(nombre)

    elif accion == "abrir_whatsapp":
        Helper.abrir_aplicacion("whatsapp")

    elif accion == "abrir_vscode":
        Helper.abrir_aplicacion("vscode")

    elif accion == "control_pc_seguro":
        operacion = str(parametros.get("accion", "")).lower().strip()
        if operacion == "bluetooth":
            os.system("start ms-settings:bluetooth")
        elif operacion == "configuracion":
            os.system("start ms-settings:")
        elif operacion == "cerrar_ventana":
            import pyautogui
            pyautogui.hotkey("alt", "f4")
        else:
            return False

    elif accion == "buscar_web":
        consulta = str(parametros.get("consulta", "")).strip()
        if not consulta:
            return False
        Comandos.procesar_comando_buscar(f"buscar {consulta}")

    elif accion == "buscar_imagen":
        consulta = str(parametros.get("consulta", "")).strip()
        if not consulta:
            return False
        Comandos.procesar_comando_buscar_imagen(f"buscar imagen {consulta}")

    elif accion == "youtube_buscar":
        consulta = str(parametros.get("consulta", "")).strip()
        if not consulta:
            return False
        ComandoYT.manejar_busqueda_youtube(consulta)

    elif accion == "youtube_reproducir":
        consulta = str(parametros.get("consulta", "")).strip()
        if not consulta:
            return False
        ComandoYT.manejar_play_youtube(consulta)

    elif accion == "spotify_abrir":
        ComandoSpotify.abrir_spotify()

    elif accion == "spotify_reproducir":
        consulta = str(parametros.get("consulta", "")).strip()
        if not consulta:
            return False
        ComandoSpotify.reproducir_cancion_spotify(f"reproducir {consulta}")

    elif accion == "control_multimedia":
        operacion = str(parametros.get("accion", "")).lower().strip()
        frases = {
            "pausar": "pausar música",
            "reproducir": "reproducir música",
            "siguiente": "siguiente canción",
            "anterior": "anterior canción",
        }
        if operacion not in frases:
            return False
        Sonido.procesar_sonido(frases[operacion])

    elif accion == "ajustar_volumen":
        try:
            porcentaje = int(parametros.get("porcentaje"))
        except (TypeError, ValueError):
            return False
        Sonido.set_volumen(max(0, min(100, porcentaje)))

    elif accion == "programar":
        ComandosCustom.comando_programar()

    elif accion == "mostrar_escritorio":
        Comandos.mostrar_escritorio("despejar pantalla")

    elif accion == "desconectar":
        Comandos.desconectar(None, ejecutando)

    elif accion == "conversacion":
        return True

    else:
        return False

    return True


def procesar_audio(audio_wav, bridge):
    bridge.cambiarEstado("procesando")

    if not analizador_audio or not motor_ia:
        Helper.hablar("Todavía no tengo configurada la conexión con Groq. Revisá la clave de API.")
        bridge.cambiarEstado("esperando")
        return

    texto = analizador_audio.transcribir_audio(audio_wav)
    if not texto:
        Helper.hablar(Helper.respuesta_aleatoria(RESPUESTAS_NO_ENTENDI))
        bridge.cambiarEstado("esperando")
        bridge.mostrarComando("Esperando mensaje...")
        return

    print("👂 Whisper transcribió:", texto)
    bridge.mostrarComando(texto)

    # Comando especial para cerrar la conversación sin pasar por Groq.
    texto_normalizado = Helper.normalizar_texto(texto)
    if re.search(r"\b(?:aurora\s+)?dormite\b", texto_normalizado):
        sesion_activa.clear()
        if motor_ia:
            motor_ia.limpiar_historial()
        bridge.cambiarEstado("hablando")
        Helper.hablar("Está bien, vuelvo a dormir. Llamame cuando me necesites.")
        Helper._cola_voz.join()
        bridge.cambiarEstado("escuchando")
        bridge.mostrarComando("Esperando palabra de activación...")
        return

    intencion = motor_ia.interpretar(texto)

    print("🧠 INTENCIÓN:", intencion)

    if not intencion:
        Helper.hablar("No pude interpretar bien lo que me pediste.")
        bridge.cambiarEstado("esperando")
        return

    accion = intencion["accion"]
    respuesta = intencion.get("respuesta", "")

    print("💬 RESPUESTA:", repr(respuesta))

    try:
        if intencion["tipo"] == "accion":
            ejecutada = ejecutar_intencion(intencion)
            if not ejecutada:
                respuesta = "Me falta información para realizar esa acción. ¿Podés especificarla?"
        if accion != "desconectar" and respuesta:
            bridge.cambiarEstado("hablando")
            Helper.hablar(respuesta)
    except Exception as error:
        print(f"❌ Error ejecutando la intención '{accion}': {error}")
        Helper.hablar("Tuve un problema al intentar realizar esa acción.")

    if respuesta and accion != "desconectar":
        Helper._cola_voz.join()

    bridge.cambiarEstado("esperando")
    bridge.mostrarComando("Esperando mensaje...")


def listener(bridge):
    """Escucha la palabra de activación y luego mantiene una sesión de 60 s."""
    fin_sesion = 0.0
    with microfono as source:
        while ejecutando.is_set():

            if Helper.esta_hablando():
                bridge.cambiarEstado("hablando")
                threading.Event().wait(0.1)
                continue

            # Modo conversación: espera nuevas intervenciones sin pedir "Aurora".
            if sesion_activa.is_set():
                if time.monotonic() >= fin_sesion:
                    sesion_activa.clear()
                    if motor_ia:
                        motor_ia.limpiar_historial()
                    print("⌛ Sesión finalizada por inactividad.")
                    bridge.cambiarEstado("escuchando")
                    bridge.mostrarComando("Esperando palabra de activación...")
                    continue

                bridge.cambiarEstado("escuchando")
                audio_wav = Escuchar.escuchar_audio(r, source, timeout=1)

                if not ejecutando.is_set():
                    break

                if audio_wav:
                    # Cada intervención renueva los 60 segundos.
                    fin_sesion = time.monotonic() + DURACION_SESION
                    eventos.put(audio_wav)
                continue

            # Modo espera: solo reconoce la palabra "Aurora".
            bridge.cambiarEstado("escuchando")
            texto = Escuchar.escuchar(r, source)

            if not ejecutando.is_set():
                break
            if not texto or Helper.esta_hablando():
                continue

            texto = Helper.normalizar_texto(texto)
            print("👂 Escuchado:", texto)

            if re.search(r"\baurora\b", texto):
                print("🟢 Aurora activada")
                bridge.ventanaDespertada.emit()

                if re.search(r"\bdormite\b", texto):
                    print("😴 Aurora vuelve al modo de espera.")
                    continue

                sesion_activa.set()
                fin_sesion = time.monotonic() + DURACION_SESION
                bridge.mostrarComando("Sesión activa. Te escucho...")

                # Si la frase de activación contenía algo más que "Aurora",
                # se captura igualmente el siguiente audio como primera intervención.
                audio_wav = Escuchar.escuchar_audio(r, source, timeout=1)
                if not ejecutando.is_set():
                    break
                if audio_wav:
                    fin_sesion = time.monotonic() + DURACION_SESION
                    eventos.put(audio_wav)
    # Modo espera: solo reconoce la palabra "Aurora".
            bridge.cambiarEstado("escuchando")
            texto = Escuchar.escuchar(r, source)

            if not ejecutando.is_set():
                break
            if not texto or Helper.esta_hablando():
                continue

            texto = Helper.normalizar_texto(texto)
            print("👂 Escuchado:", texto)

            if re.search(r"\baurora\b", texto):
                print("🟢 Aurora activada")
                bridge.ventanaDespertada.emit()

                if re.search(r"\bdormite\b", texto):
                    print("😴 Aurora vuelve al modo de espera.")
                    continue

                sesion_activa.set()
                fin_sesion = time.monotonic() + DURACION_SESION
                bridge.mostrarComando("Sesión activa. Te escucho...")

                # Si la frase de activación contenía algo más que "Aurora",
                # se captura igualmente el siguiente audio como primera intervención.
                audio_wav = Escuchar.escuchar_audio(r, source, timeout=1)
                if not ejecutando.is_set():
                    break
                if audio_wav:
                    fin_sesion = time.monotonic() + DURACION_SESION
                    eventos.put(audio_wav)


def processor(bridge):
    while ejecutando.is_set():
        try:
            audio_wav = eventos.get(timeout=0.5)
            procesar_audio(audio_wav, bridge)
        except queue.Empty:
            continue
        except Exception as error:
            print("❌ Error procesando audio:", error)
            bridge.cambiarEstado("esperando")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    engine = QQmlApplicationEngine()
    bridge = AuroraBridge()

    engine.rootContext().setContextProperty("aurora", bridge)
    engine.load(os.path.join(BASE_DIR, "Interfaz", "Main.qml"))

    if not engine.rootObjects():
        sys.exit(-1)

    bridge.cambiarEstado("escuchando")
    Helper.hablar(Helper.respuesta_aleatoria(SALUDOS))

    t1 = threading.Thread(target=listener, args=(bridge,), daemon=True)
    t2 = threading.Thread(target=processor, args=(bridge,), daemon=True)
    t1.start()
    t2.start()

    sys.exit(app.exec())
