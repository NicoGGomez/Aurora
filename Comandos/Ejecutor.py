
import os
import pyautogui

from Core.Helper import Helper

from Comandos.Comandos import Comandos
from Comandos.ComandosCustom import ComandosCustom
from Comandos.ComandoYT import ComandoYT
from Comandos.ComandoSpotify import ComandoSpotify

from Audio.Sonido import Sonido


class Ejecutor:

    def __init__(self, ejecutando):
        self.ejecutando = ejecutando

    def ejecutar_intencion(self, intencion):
        """Ejecuta una intención validada por MotorIA."""

        accion = intencion.get("accion")
        parametros = intencion.get("parametros", {})

        if accion == "abrir_aplicacion":
            aplicacion = parametros.get("aplicacion", "").strip()

            if not aplicacion:
                return False

            Helper.abrir_aplicacion(aplicacion)

        elif accion == "buscar_archivo":
            nombre = parametros.get("nombre", "").strip()

            if not nombre:
                return False

            return Comandos.buscar_y_abrir_dispositivo(nombre)

        elif accion == "abrir_whatsapp":
            Helper.abrir_aplicacion("whatsapp")

        elif accion == "abrir_vscode":
            Helper.abrir_aplicacion("vscode")

        elif accion == "control_pc_seguro":
            operacion = parametros.get("accion", "").strip().lower()

            if operacion == "bluetooth":
                os.system("start ms-settings:bluetooth")

            elif operacion == "configuracion":
                os.system("start ms-settings:")

            elif operacion == "cerrar_ventana":
                pyautogui.hotkey("alt", "f4")

            else:
                return False

        elif accion == "buscar_web":
            consulta = parametros.get("consulta", "").strip()

            if not consulta:
                return False

            return Comandos.procesar_comando_buscar(
                f"buscar {consulta}"
            )

        elif accion == "buscar_imagen":
            consulta = parametros.get("consulta", "").strip()

            if not consulta:
                return False

            return Comandos.procesar_comando_buscar_imagen(
                f"buscar imagen {consulta}"
            )

        elif accion == "youtube_buscar":
            consulta = parametros.get("consulta", "").strip()

            if not consulta:
                return False

            ComandoYT.manejar_busqueda_youtube(consulta)

        elif accion == "youtube_reproducir":
            consulta = parametros.get("consulta", "").strip()

            if not consulta:
                return False

            ComandoYT.manejar_play_youtube(consulta)

        elif accion == "spotify_abrir":
            ComandoSpotify.abrir_spotify()

        elif accion == "spotify_reproducir":
            consulta = parametros.get("consulta", "").strip()

            if not consulta:
                return False

            ComandoSpotify.reproducir_cancion_spotify(
                f"reproducir {consulta}"
            )

        elif accion == "control_multimedia":
            operacion = parametros.get("accion", "").strip().lower()

            frases = {
                "pausar": "pausar música",
                "reproducir": "reproducir música",
                "siguiente": "siguiente canción",
                "anterior": "anterior canción"
            }

            if operacion not in frases:
                return False

            Sonido.procesar_sonido(frases[operacion])

        elif accion == "ajustar_volumen":
            porcentaje = parametros.get("porcentaje")

            if isinstance(porcentaje, bool) or not isinstance(porcentaje, int):
                return False

            Sonido.set_volumen(max(0, min(100, porcentaje)))

        elif accion == "programar":
            ComandosCustom.comando_programar()

        elif accion == "mostrar_escritorio":
            Comandos.mostrar_escritorio("despejar pantalla")

        elif accion == "desconectar":
            Comandos.desconectar(None, self.ejecutando)

        elif accion == "conversacion":
            return True

        else:
            return False

        return True
