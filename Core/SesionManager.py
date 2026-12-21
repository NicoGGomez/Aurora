
import threading
import time

class SesionManager:

    def __init__(self, motor_ia, gestor_eventos, duracion=30):

        self.motor_ia = motor_ia
        self.gestor_eventos = gestor_eventos
        self.duracion = duracion

        self.activa = threading.Event()
        self.fin_sesion = 0.0

        self.generacion = 0

        self.lock = threading.Lock()

    def iniciar_sesion(self):
        """Inicia una nueva sesión conversacional."""

        with self.lock:
            self.generacion += 1
            self.activa.set()
            self.fin_sesion = time.monotonic() + self.duracion

            return self.generacion

    def renovar_sesion(self):
        """Extiende el tiempo de una sesión activa."""

        with self.lock:
            if not self.activa.is_set():
                return False

            self.fin_sesion = time.monotonic() + self.duracion
            return True

    def finalizar_sesion(self):
        """Cierra la sesión y limpia el contexto conversacional."""

        with self.lock:
            if not self.activa.is_set():
                return False

            self.activa.clear()
            self.fin_sesion = 0.0
            self.generacion += 1

        self.motor_ia.limpiar_historial()
        self.gestor_eventos.vaciar_cola_eventos()

        return True

    def sesion_activa(self):
        return self.activa.is_set()

    def sesion_vencida(self):
        with self.lock:
            return (
                self.activa.is_set()
                and time.monotonic() >= self.fin_sesion
            )

    def obtener_generacion(self):
        with self.lock:
            return self.generacion

    def generacion_valida(self, generacion):
        with self.lock:
            return (
                self.activa.is_set()
                and self.generacion == generacion
            )
