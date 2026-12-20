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
from Clases.Escuchara import Escuchar
from Clases.Helper import Helper
from Clases.Comandos import Comandos
from Clases.ComandosCustom import ComandosCustom
from Clases.ComandoYT import ComandoYT
from Clases.ComandoSpotify import ComandoSpotify
from Clases.MicrofonoManager import MicrofonoManager

from Datos.Respuestas import SALUDOS, RESPUESTAS_ACTIVACION, RESPUESTAS_NO_ENTENDI



class AuroraBridge(QObject):

    estadoCambiado = Signal(str)
    comandoCambiado = Signal(str)
    ventanaDespertada = Signal()
    volumenCambiado = Signal(float)

    def __init__(self, microfono_manager):
        super().__init__()

        self.estadoActual = ""
        self.microfono_manager = microfono_manager
        self.cambio_microfono = threading.Event()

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

    @Slot(result="QVariantList")
    def obtenerMicrofonos(self):
        return self.microfono_manager.obtener_microfonos()

    @Slot(result=int)
    def obtenerMicrofonoSeleccionado(self):
        return self.microfono_manager.obtener_indice()

    @Slot(int, result=bool)
    def seleccionarMicrofono(self, indice):

        if not self.microfono_manager.seleccionar(indice):
            return False

        print(f"🎙️ Micrófono seleccionado: {indice}")

        self.cambio_microfono.set()

        return True

    def actualizarVolumen(self, volumen):
        self.volumenCambiado.emit(volumen)

# =========================
# CONFIGURACIÓN
# =========================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(BASE_DIR, ".env"))

r = sr.Recognizer()
r.pause_threshold = 0.45
r.non_speaking_duration = 0.3
r.phrase_threshold = 0.3
r.dynamic_energy_threshold = True
r.dynamic_energy_adjustment_damping = 0.15
r.dynamic_energy_ratio = 1.5

# microfono = sr.Microphone()

eventos = queue.Queue(maxsize=1)
MAX_ANTIGUEDAD_AUDIO = 6.0
# Se activa cuando el micrófono detecta voz del usuario mientras Aurora habla.
interrupcion_audio = threading.Event()
ejecutando = threading.Event()
ejecutando.set()

# Sesión conversacional activa después de detectar la palabra de activación.
sesion_activa = threading.Event()
DURACION_SESION = 60  # segundos sin detectar una nueva intervención

analizador_audio = AnalizadorAudio(modelo="small")

motor_ia = MotorIA(modelo="qwen2.5:1.5b")

print("🟢 Whisper local configurado.")
print("🟢 MotorIA configurado con Ollama.")

# with microfono as source:
#     print("🎙️ Calibrando micrófono...")
#     r.adjust_for_ambient_noise(source, duration=2)
# print("🟢 Micrófono listo")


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


def encolar_audio(audio_wav, durante_habla=False, generacion=None, interrupcion_confirmada=False):
    """Encola únicamente la captura más reciente."""
    if not audio_wav:
        return

    elemento = {
        "audio": audio_wav,
        "texto_directo": None,
        "durante_habla": durante_habla,
        "capturado_en": time.monotonic(),
        "generacion_voz": (
            Helper.generacion_voz() if generacion is None else generacion
        ),
        "interrupcion_confirmada": interrupcion_confirmada,
    }

    try:
        eventos.put_nowait(elemento)
        print("📤 Audio agregado a la cola")
    except queue.Full:
        try:
            eventos.get_nowait()
            eventos.task_done()
            print("♻️ Cola llena: se descartó la captura anterior")
        except queue.Empty:
            pass

        try:
            eventos.put_nowait(elemento)
            print("📤 Captura más reciente agregada a la cola")
        except queue.Full:
            print("🔇 Cola ocupada: audio descartado")


def procesar_audio(elemento, bridge):
    edad = time.monotonic() - elemento["capturado_en"]
    if edad > MAX_ANTIGUEDAD_AUDIO:
        print(f"🗑️ Entrada obsoleta descartada ({edad:.1f}s)")
        return

    durante_habla = elemento.get("durante_habla", False)
    generacion = elemento.get("generacion_voz")
    interrupcion_confirmada = elemento.get("interrupcion_confirmada", False)

    if durante_habla and not interrupcion_confirmada and generacion != Helper.generacion_voz():
        print("🗑️ Captura de una reproducción anterior descartada")
        return

    # La activación puede traer una consulta en la misma frase.
    texto_directo = elemento.get("texto_directo")
    if texto_directo is not None:
        texto = texto_directo.strip()
    else:
        audio_wav = elemento.get("audio")
        if not audio_wav:
            return

        bridge.cambiarEstado("procesando")
        inicio = time.perf_counter()
        texto = analizador_audio.transcribir_audio(audio_wav)
        print(f"⏱️ Whisper: {time.perf_counter() - inicio:.2f}s")

    if not texto:
        if not durante_habla:
            bridge.mostrarComando("No pude reconocer el mensaje. Te escucho...")
        return

    texto = texto.strip()
    if len(texto) < 2:
        print("🔇 Transcripción demasiado corta; descartada.")
        return

    if durante_habla and not interrupcion_confirmada and generacion != Helper.generacion_voz():
        print("🗑️ Intervención obsoleta descartada después de Whisper")
        return

    print("👂 Texto reconocido:", texto)
    bridge.mostrarComando(texto)

    if durante_habla:
        if not interrupcion_confirmada:
            # La voz pudo terminar naturalmente mientras Whisper trabajaba.
            print("🔇 Captura sin interrupción confirmada; descartada.")
            return
        print("🛑 Interrupción confirmada por actividad de voz.")
        bridge.cambiarEstado("escuchando")

    # Las órdenes de detenerse se resuelven localmente, sin consultar Ollama.
    if re.search(
        r"\b(?:aurora\s+)?(?:para|pará|detente|detenete|callate|cállate|silencio|basta)\b",
        Helper.normalizar_texto(texto)
    ):
        print("🛑 Orden de silencio reconocida localmente.")
        bridge.mostrarComando("Aurora interrumpida. Te escucho...")
        return

    texto_normalizado = Helper.normalizar_texto(texto)
    if re.search(r"\b(?:aurora\s+)?dormite\b", texto_normalizado):
        sesion_activa.clear()
        motor_ia.limpiar_historial()
        Helper.interrumpir_voz()
        bridge.mostrarComando("Esperando palabra de activación...")
        Helper.hablar("Está bien, vuelvo a dormir. Llamame cuando me necesites.")
        return

    inicio_ia = time.perf_counter()
    intencion = motor_ia.interpretar(texto)
    print(f"🧠 Tiempo Ollama (interpretar): {time.perf_counter() - inicio_ia:.2f}s")
    print("🧠 INTENCIÓN:", intencion)

    if not intencion:
        bridge.cambiarEstado("hablando")
        Helper.hablar("No pude interpretar bien lo que me pediste.")
        return

    accion = intencion["accion"]
    respuesta = intencion.get("respuesta", "")
    print("💬 RESPUESTA:", repr(respuesta))

    try:
        if intencion["tipo"] == "accion":
            ejecutada = ejecutar_intencion(intencion)
            if not ejecutada:
                respuesta = (
                    "Me falta información para realizar esa acción. "
                    "¿Podés especificarla?"
                )
            elif not respuesta:
                respuesta = "Listo."

        if accion != "desconectar" and respuesta:
            bridge.cambiarEstado("hablando")
            Helper.hablar(respuesta)

    except Exception as error:
        print(f"❌ Error ejecutando la intención '{accion}': {error}")
        bridge.cambiarEstado("hablando")
        Helper.hablar("Tuve un problema al intentar realizar esa acción.")


def listener(bridge):
    fin_sesion = 0.0

    while ejecutando.is_set():
        try:
            microfono = bridge.microfono_manager.crear_microfono()
            with microfono as source:
                source.stream = StreamMonitor(source.stream, bridge.actualizarVolumen, r)
                print("🎙️ Calibrando micrófono...")
                r.adjust_for_ambient_noise(source, duration=1)
                print("🟢 Micrófono listo")

                while ejecutando.is_set():
                    if bridge.cambio_microfono.is_set():
                        bridge.cambio_microfono.clear()
                        # Evita conservar capturas del dispositivo anterior.
                        vaciar_cola_eventos()
                        break

                    hablando = Helper.esta_hablando()

                    if hablando:
                        bridge.cambiarEstado("hablando")
                        generacion_captura = Helper.generacion_voz()
                        interrupcion_audio.clear()

                        audio_wav = Escuchar.escuchar_audio(
                            r, source, timeout=0.5, phrase_time_limit=8
                        )
                        if not ejecutando.is_set():
                            break

                        if audio_wav:
                            confirmada = interrupcion_audio.is_set()
                            if confirmada:
                                print("📨 Intervención capturada; se procesa después de detener TTS.")
                                encolar_audio(
                                    audio_wav,
                                    durante_habla=True,
                                    generacion=generacion_captura,
                                    interrupcion_confirmada=True
                                )
                            elif Helper.esta_hablando() and generacion_captura == Helper.generacion_voz():
                                # Captura que no disparó la detección de voz:
                                # se conserva como candidata, pero no se procesa
                                # si no hay una interrupción confirmada.
                                encolar_audio(
                                    audio_wav,
                                    durante_habla=True,
                                    generacion=generacion_captura
                                )
                            else:
                                print("🔇 Captura descartada: Aurora terminó sin detectar una intervención.")
                        continue

                    if sesion_activa.is_set():
                        if time.monotonic() >= fin_sesion:
                            sesion_activa.clear()
                            motor_ia.limpiar_historial()
                            vaciar_cola_eventos()
                            bridge.cambiarEstado("escuchando")
                            bridge.mostrarComando("Esperando palabra de activación...")
                            continue

                        bridge.cambiarEstado("escuchando")
                        audio_wav = Escuchar.escuchar_audio(
                            r, source, timeout=0.8, phrase_time_limit=12
                        )
                        if audio_wav:
                            fin_sesion = time.monotonic() + DURACION_SESION
                            encolar_audio(audio_wav, durante_habla=False)
                        continue

                    bridge.cambiarEstado("escuchando")
                    texto = Escuchar.escuchar(
                        analizador_audio, r, source, timeout=1, phrase_time_limit=5
                    )
                    if not texto or Helper.esta_hablando():
                        continue

                    texto = Helper.normalizar_texto(texto)
                    print("👂 Escuchado:", texto)
                    if re.search(r"\baurora\b", texto):
                        bridge.ventanaDespertada.emit()
                        if re.search(r"\bdormite\b", texto):
                            continue

                        sesion_activa.set()
                        fin_sesion = time.monotonic() + DURACION_SESION
                        bridge.mostrarComando("Sesión activa. Te escucho...")

                        # Si la frase de activación incluye una consulta, no la
                        # perdemos: la enviamos como un audio de conversación.
                        texto_sin_activacion = re.sub(r"\baurora\b", "", texto).strip(" ,.!?")
                        if texto_sin_activacion:
                            # Ya tenemos texto transcripto; se procesa directamente
                            # en un elemento especial para evitar una segunda captura.
                            encolar_texto_directo(texto_sin_activacion)

        except Exception as error:
            print("❌ Error en el micrófono:", error)
            time.sleep(1)


def vaciar_cola_eventos():
    while True:
        try:
            eventos.get_nowait()
            eventos.task_done()
        except queue.Empty:
            break


def encolar_texto_directo(texto):
    texto = (texto or "").strip(" ,.!?¡¿")
    if not texto:
        return

    elemento = {
        "texto_directo": texto,
        "audio": None,
        "durante_habla": False,
        "capturado_en": time.monotonic(),
        "generacion_voz": Helper.generacion_voz(),
        "interrupcion_confirmada": False,
    }
    try:
        eventos.put_nowait(elemento)
    except queue.Full:
        try:
            eventos.get_nowait()
            eventos.task_done()
        except queue.Empty:
            pass
        try:
            eventos.put_nowait(elemento)
        except queue.Full:
            print("🔇 No se pudo encolar el texto de activación.")


import math
import struct


class StreamMonitor:
    """Mide volumen y detecta el inicio de voz del usuario durante el TTS."""

    def __init__(self, stream, callback, recognizer):
        self.stream = stream
        self.callback = callback
        self.recognizer = recognizer
        self.ultimo_envio = 0
        self.lecturas_voz = 0
        self.ya_interrumpio = False

    def read(self, size):
        data = self.stream.read(size)

        try:
            cantidad = len(data) // 2
            if cantidad > 0:
                muestras = struct.unpack(
                    "<" + "h" * cantidad,
                    data[:cantidad * 2]
                )
                rms = math.sqrt(
                    sum(muestra * muestra for muestra in muestras) / cantidad
                )
                db = 20 * math.log10(max(rms / 32768, 0.000001))
                volumen = max(0, min(100, (db + 60) * 100 / 60))

                ahora = time.monotonic()
                if ahora - self.ultimo_envio >= 0.08:
                    self.callback(volumen)
                    self.ultimo_envio = ahora

                # El umbral se adapta al nivel de ruido medido por SpeechRecognition.
                # Se exigen dos bloques consecutivos para reducir falsos positivos.
                umbral = max(900.0, float(self.recognizer.energy_threshold) * 1.35)
                if Helper.esta_hablando() and rms >= umbral:
                    self.lecturas_voz += 1
                else:
                    self.lecturas_voz = 0
                    if not Helper.esta_hablando():
                        self.ya_interrumpio = False

                if (
                    self.lecturas_voz >= 2
                    and Helper.esta_hablando()
                    and not self.ya_interrumpio
                ):
                    self.ya_interrumpio = True
                    interrupcion_audio.set()
                    print("🛑 Voz detectada mientras Aurora hablaba: deteniendo TTS.")
                    Helper.interrumpir_voz()

        except Exception as error:
            print("Error midiendo audio:", error)

        return data

    def close(self):
        return self.stream.close()

    def __getattr__(self, nombre):
        return getattr(self.stream, nombre)


# def listener(bridge):
#     """Escucha la activación, la conversación y las interrupciones por voz."""
#     fin_sesion = 0.0

#     # Frases que el usuario puede decir mientras Aurora está hablando.
#     patron_interrupcion = re.compile(
#         r"\b(?:aurora\s+)?(?:para|pará|detente|callate|cállate|silencio|basta)\b"
#     )

#     with microfono as source:
#         while ejecutando.is_set():

#             # Mientras Aurora habla, el micrófono sigue activo para detectar
#             # una orden de interrupción. No enviamos el audio de Aurora a Whisper.
#             if Helper.esta_hablando():
#                 bridge.cambiarEstado("hablando")
#                 texto = Escuchar.escuchar(
#                     r,
#                     source,
#                     timeout=1,
#                     phrase_time_limit=5,
#                 )

#                 if not ejecutando.is_set():
#                     break

#                 if texto:
#                     texto = Helper.normalizar_texto(texto)
#                     print("🎙️ Detectado mientras Aurora hablaba:", texto)

#                     if patron_interrupcion.search(texto):
#                         print("🛑 Orden de interrupción detectada")
#                         Helper.interrumpir_voz()
#                         bridge.cambiarEstado("escuchando")
#                         bridge.mostrarComando("Aurora interrumpida. Te escucho...")

#                         # La sesión continúa y vuelve a contar los 60 segundos.
#                         if sesion_activa.is_set():
#                             fin_sesion = time.monotonic() + DURACION_SESION
#                 continue

#             # Modo conversación: espera nuevas intervenciones sin pedir "Aurora".
#             if sesion_activa.is_set():
#                 if time.monotonic() >= fin_sesion:
#                     sesion_activa.clear()
#                     if motor_ia:
#                         motor_ia.limpiar_historial()
#                     print("⌛ Sesión finalizada por inactividad.")
#                     bridge.cambiarEstado("escuchando")
#                     bridge.mostrarComando("Esperando palabra de activación...")
#                     continue

#                 bridge.cambiarEstado("escuchando")
#                 audio_wav = Escuchar.escuchar_audio(r, source, timeout=1)

#                 if not ejecutando.is_set():
#                     break

#                 if audio_wav:
#                     fin_sesion = time.monotonic() + DURACION_SESION
#                     eventos.put(audio_wav)
#                 continue

#             # Modo espera: solo reconoce la palabra "Aurora".
#             bridge.cambiarEstado("escuchando")
#             texto = Escuchar.escuchar(r, source)

#             if not ejecutando.is_set():
#                 break
#             if not texto or Helper.esta_hablando():
#                 continue

#             texto = Helper.normalizar_texto(texto)
#             print("👂 Escuchado:", texto)

#             if re.search(r"\baurora\b", texto):
#                 print("🟢 Aurora activada")
#                 bridge.ventanaDespertada.emit()

#                 if re.search(r"\bdormite\b", texto):
#                     print("😴 Aurora vuelve al modo de espera.")
#                     continue

#                 sesion_activa.set()
#                 fin_sesion = time.monotonic() + DURACION_SESION
#                 bridge.mostrarComando("Sesión activa. Te escucho...")

#                 audio_wav = Escuchar.escuchar_audio(r, source, timeout=1)
#                 if not ejecutando.is_set():
#                     break
#                 if audio_wav:
#                     fin_sesion = time.monotonic() + DURACION_SESION
#                     eventos.put(audio_wav)


def processor(bridge):
    while ejecutando.is_set():
        try:
            elemento = eventos.get(timeout=0.5)
        except queue.Empty:
            continue

        try:
            # Audio y texto directo de activación pasan por el mismo flujo:
            # validaciones, ejecución y respuesta quedan centralizadas.
            procesar_audio(elemento, bridge)
        except Exception as error:
            print("❌ Error procesando audio:", error)
            bridge.cambiarEstado("escuchando")
        finally:
            eventos.task_done()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    engine = QQmlApplicationEngine()
    # bridge = AuroraBridge()
    microfono_manager = MicrofonoManager()
    bridge = AuroraBridge(microfono_manager)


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
