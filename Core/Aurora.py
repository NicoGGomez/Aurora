import threading

from Interfaz.AuroraBridge import AuroraBridge

from Audio.MicrofonoManager import MicrofonoManager
from Audio.AnalizadorAudio import AnalizadorAudio
from Audio.Listener import Listener

from Core.GestorEventos import GestorEventos
from Core.SesionManager import SesionManager
from Core.Procesador import Procesador
from Core.Helper import Helper

from Comandos.Ejecutor import Ejecutor

from Datos.Respuestas import SALUDOS 

from IA.MotorIA import MotorIA

class Aurora:

    def __init__(self):

        # Estado general

        self.ejecutando = threading.Event()
        self.ejecutando.set()

        self.ejecutor = Ejecutor(self.ejecutando)

        # Componentes

        self.microfono_manager = MicrofonoManager()
        self.bridge = AuroraBridge(self.microfono_manager)

        self.gestor_eventos = GestorEventos()

        self.analizador_audio = AnalizadorAudio(modelo="small")
        print("🟢 Whisper local configurado.")

        self.motor_ia = MotorIA(modelo="qwen2.5:1.5b")
        print("🟢 MotorIA configurado con Ollama.")

        self.sesion_manager = SesionManager(
            self.motor_ia,
            self.gestor_eventos,
            duracion=30
        )

        # Procesamiento

        self.procesador = Procesador(
            self.gestor_eventos,
            self.analizador_audio,
            self.motor_ia,
            self.bridge,
            self.ejecutando,
            self.sesion_manager,
            self.ejecutor
        )

        # Escucha

        self.listener = Listener(
            self.microfono_manager,
            self.gestor_eventos,
            self.analizador_audio,
            self.bridge,
            self.ejecutando,
            self.sesion_manager
        )

    def iniciar(self):

        self.bridge.cambiarEstado("escuchando")
        Helper.hablar(Helper.respuesta_aleatoria(SALUDOS))

        self.thread_listener = threading.Thread(
            target=self.listener.listener,
            daemon=True
        )

        self.thread_procesador = threading.Thread(
            target=self.procesador.processor,
            daemon=True
        )

        self.thread_listener.start()
        self.thread_procesador.start()

    def detener(self):
        """Detiene el asistente y sus procesos."""
        self.ejecutando.clear()

