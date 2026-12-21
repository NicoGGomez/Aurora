
from Audio.StreamMonitor import StreamMonitor
from Audio.Escuchar import Escuchar

from Core.Helper import Helper

import speech_recognition as sr
import threading
import time
import re


class Listener:

    def __init__(
        self,
        microfono_manager,
        gestor_eventos,
        analizador_audio,
        bridge,
        ejecutando,
        sesion_manager
    ):

        self.microfono_manager = microfono_manager
        self.gestor_eventos = gestor_eventos
        self.analizador_audio = analizador_audio
        self.bridge = bridge
        self.ejecutando = ejecutando
        self.sesion_manager = sesion_manager

        self.r = sr.Recognizer()
        self.r.pause_threshold = 0.45
        self.r.non_speaking_duration = 0.3
        self.r.phrase_threshold = 0.3
        self.r.dynamic_energy_threshold = True
        self.r.dynamic_energy_adjustment_damping = 0.15
        self.r.dynamic_energy_ratio = 1.5

        self.interrupcion_audio = threading.Event()

    def listener(self):

        while self.ejecutando.is_set():
            try:
                microfono = self.microfono_manager.crear_microfono()

                with microfono as source:

                    source.stream = StreamMonitor(
                        source.stream,
                        self.bridge.actualizarVolumen,
                        self.r,
                        self.interrupcion_audio
                    )

                    print("🎙️ Calibrando micrófono...")
                    self.r.adjust_for_ambient_noise(source, duration=1)
                    print("🟢 Micrófono listo")

                    while self.ejecutando.is_set():

                        if self.bridge.cambio_microfono.is_set():
                            self.bridge.cambio_microfono.clear()
                            self.gestor_eventos.vaciar_cola_eventos()
                            break

                        hablando = Helper.esta_hablando()

                        # ---------------------------------
                        # AURORA ESTÁ HABLANDO
                        # ---------------------------------

                        if hablando:

                            self.bridge.cambiarEstado("hablando")

                            generacion_captura = Helper.generacion_voz()
                            self.interrupcion_audio.clear()

                            audio_wav = Escuchar.escuchar_audio(
                                self.r,
                                source,
                                timeout=0.5,
                                phrase_time_limit=8
                            )

                            if not self.ejecutando.is_set():
                                break

                            if audio_wav:

                                confirmada = self.interrupcion_audio.is_set()

                                if confirmada:

                                    # Si todavía no existe una sesión,
                                    # la intervención inicia una nueva.
                                    if not self.sesion_manager.renovar_sesion():
                                        self.sesion_manager.iniciar_sesion()

                                    generacion_sesion = (
                                        self.sesion_manager.obtener_generacion()
                                    )

                                    print(
                                        "📨 Intervención capturada; "
                                        "se procesa después de detener TTS."
                                    )

                                    self.gestor_eventos.encolar_audio(
                                        audio_wav,
                                        durante_habla=True,
                                        generacion=generacion_captura,
                                        interrupcion_confirmada=True,
                                        generacion_sesion=generacion_sesion
                                    )

                                elif (
                                    Helper.esta_hablando()
                                    and generacion_captura == Helper.generacion_voz()
                                ):

                                    generacion_sesion = (
                                        self.sesion_manager.obtener_generacion()
                                    )

                                    self.gestor_eventos.encolar_audio(
                                        audio_wav,
                                        durante_habla=True,
                                        generacion=generacion_captura,
                                        generacion_sesion=generacion_sesion
                                    )

                                else:
                                    print(
                                        "🔇 Captura descartada: Aurora terminó "
                                        "sin detectar una intervención."
                                    )

                            continue

                        # ---------------------------------
                        # SESIÓN CONVERSACIONAL ACTIVA
                        # ---------------------------------

                        if self.sesion_manager.sesion_activa():

                            if self.sesion_manager.sesion_vencida():

                                self.sesion_manager.finalizar_sesion()

                                self.bridge.cambiarEstado("escuchando")
                                self.bridge.mostrarComando(
                                    "Esperando palabra de activación..."
                                )

                                continue

                            self.bridge.cambiarEstado("escuchando")

                            audio_wav = Escuchar.escuchar_audio(
                                self.r,
                                source,
                                timeout=0.8,
                                phrase_time_limit=12
                            )

                            if audio_wav:

                                if self.sesion_manager.renovar_sesion():

                                    generacion_sesion = (
                                        self.sesion_manager.obtener_generacion()
                                    )

                                    self.gestor_eventos.encolar_audio(
                                        audio_wav,
                                        durante_habla=False,
                                        generacion_sesion=generacion_sesion
                                    )

                            continue

                        # ---------------------------------
                        # ESPERA DE PALABRA DE ACTIVACIÓN
                        # ---------------------------------

                        self.bridge.cambiarEstado("escuchando")

                        texto = Escuchar.escuchar(
                            self.analizador_audio,
                            self.r,
                            source,
                            timeout=1,
                            phrase_time_limit=5
                        )

                        if not texto or Helper.esta_hablando():
                            continue

                        texto = Helper.normalizar_texto(texto)

                        print("👂 Escuchado:", texto)

                        if re.search(r"\baurora\b", texto):

                            self.bridge.ventanaDespertada.emit()

                            if re.search(r"\bdormite\b", texto):
                                continue

                            generacion_sesion = (
                                self.sesion_manager.iniciar_sesion()
                            )

                            self.bridge.mostrarComando(
                                "Sesión activa. Te escucho..."
                            )

                            texto_sin_activacion = re.sub(
                                r"\baurora\b",
                                "",
                                texto
                            ).strip(" ,.!?")

                            if texto_sin_activacion:

                                self.gestor_eventos.encolar_texto_directo(
                                    texto_sin_activacion,
                                    generacion_sesion=generacion_sesion
                                )

            except Exception as error:

                print("❌ Error en el micrófono:", error)
                time.sleep(1)
