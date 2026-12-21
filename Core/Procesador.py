
from Core.Helper import Helper

import queue
import time
import re

class Procesador:

    def __init__(
        self,
        gestor_eventos,
        analizador_audio,
        motor_ia,
        bridge,
        ejecutando,
        sesion_manager,
        ejecutor
    ):
        self.gestor_eventos = gestor_eventos
        self.analizador_audio = analizador_audio
        self.motor_ia = motor_ia
        self.bridge = bridge
        self.ejecutando = ejecutando
        self.sesion_manager = sesion_manager
        self.ejecutor = ejecutor

        self.MAX_ANTIGUEDAD_AUDIO = 6.0

    # Método procesador de acciones

    def processor(self):

        while self.ejecutando.is_set():

            try:
                elemento = self.gestor_eventos.obtener_evento()

            except queue.Empty:
                continue

            try:
                self.procesar_audio(elemento)

            except Exception as error:
                print("❌ Error procesando audio:", error)
                self.bridge.cambiarEstado("escuchando")

            finally:
                self.gestor_eventos.finalizar_evento()

    # Método para procesar audio y detectar acción

    def procesar_audio(self, elemento):
        edad = time.monotonic() - elemento["capturado_en"]
        if edad > self.MAX_ANTIGUEDAD_AUDIO:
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

            self.bridge.cambiarEstado("procesando")
            inicio = time.perf_counter()
            texto = self.analizador_audio.transcribir_audio(audio_wav)
            print(f"⏱️ Whisper: {time.perf_counter() - inicio:.2f}s")

        if not texto:
            if not durante_habla:
                self.bridge.mostrarComando("No pude reconocer el mensaje. Te escucho...")
            return

        texto = texto.strip()
        if len(texto) < 2:
            print("🔇 Transcripción demasiado corta; descartada.")
            return

        if durante_habla and not interrupcion_confirmada and generacion != Helper.generacion_voz():
            print("🗑️ Intervención obsoleta descartada después de Whisper")
            return

        print("👂 Texto reconocido:", texto)
        self.bridge.mostrarComando(texto)

        if durante_habla:
            if not interrupcion_confirmada:
                # La voz pudo terminar naturalmente mientras Whisper trabajaba.
                print("🔇 Captura sin interrupción confirmada; descartada.")
                return
            print("🛑 Interrupción confirmada por actividad de voz.")
            self.bridge.cambiarEstado("escuchando")

        # Las órdenes de detenerse se resuelven localmente, sin consultar Ollama.
        if re.search(
            r"\b(?:aurora\s+)?(?:para|pará|detente|detenete|callate|cállate|silencio|basta)\b",
            Helper.normalizar_texto(texto)
        ):
            print("🛑 Orden de silencio reconocida localmente.")
            self.bridge.mostrarComando("Aurora interrumpida. Te escucho...")
            return

        texto_normalizado = Helper.normalizar_texto(texto)
        if re.search(r"\b(?:aurora\s+)?dormite\b", texto_normalizado):
            self.sesion_manager.finalizar_sesion()

            Helper.interrumpir_voz()

            self.bridge.mostrarComando(
                "Esperando palabra de activación..."
            )

            Helper.hablar(
                "Está bien, vuelvo a dormir. Llamame cuando me necesites."
            )
            return

        inicio_ia = time.perf_counter()
        intencion = self.motor_ia.interpretar(texto)
        print(f"🧠 Tiempo Ollama (interpretar): {time.perf_counter() - inicio_ia:.2f}s")
        print("🧠 INTENCIÓN:", intencion)

        if not intencion:
            self.bridge.cambiarEstado("hablando")
            Helper.hablar("No pude interpretar bien lo que me pediste.")
            return

        accion = intencion["accion"]
        respuesta = intencion.get("respuesta", "")
        print("💬 RESPUESTA:", repr(respuesta))

        try:
            if intencion["tipo"] == "accion":
                ejecutada = self.ejecutor.ejecutar_intencion(intencion)
                if not ejecutada:
                    respuesta = (
                        "Me falta información para realizar esa acción. "
                        "¿Podés especificarla?"
                    )
                elif not respuesta:
                    respuesta = "Listo."

            if accion != "desconectar" and respuesta:
                self.bridge.cambiarEstado("hablando")
                Helper.hablar(respuesta)

        except Exception as error:
            print(f"❌ Error ejecutando la intención '{accion}': {error}")
            self.bridge.cambiarEstado("hablando")
            Helper.hablar("Tuve un problema al intentar realizar esa acción.")