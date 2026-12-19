import json
from typing import Any, Optional


class MotorIA:
    """Interpreta intenciones y conserva contexto durante la sesión actual."""

    ACCIONES_PERMITIDAS = {
        "abrir_aplicacion",
        "buscar_archivo",
        "abrir_whatsapp",
        "abrir_vscode",
        "control_pc_seguro",
        "buscar_web",
        "buscar_imagen",
        "youtube_buscar",
        "youtube_reproducir",
        "spotify_abrir",
        "spotify_reproducir",
        "control_multimedia",
        "ajustar_volumen",
        "programar",
        "mostrar_escritorio",
        "desconectar",
        "conversacion",
    }

    # Cantidad máxima de intercambios anteriores que se envían a Groq.
    MAX_INTERCAMBIOS = 10

    def __init__(self, cliente_groq, modelo: str = "openai/gpt-oss-120b"):
        self.cliente_groq = cliente_groq
        self.modelo = modelo
        self.historial = []

    def limpiar_historial(self):
        """Borra el contexto de la sesión actual."""
        self.historial.clear()
        print("🧹 Historial conversacional de Aurora borrado")

    def interpretar(self, mensaje_usuario: str) -> Optional[dict[str, Any]]:
        if not mensaje_usuario or not mensaje_usuario.strip():
            return None

        system_prompt = """
Sos Aurora, una asistente virtual de escritorio que habla español rioplatense.
Tu trabajo es interpretar la intención del usuario y decidir si corresponde
responder conversando o solicitar una acción de la lista permitida.

CONTEXTO CONVERSACIONAL:
- Recibís mensajes anteriores de esta misma conversación.
- Usalos para entender referencias como "él", "ella", "eso", "lo mismo",
  "¿y después?" o preguntas de seguimiento.
- Si el usuario hace una pregunta de seguimiento, relacionála con el tema anterior
  cuando sea razonable. No le pidas que repita información ya disponible.
- El mensaje actual tiene prioridad. No supongas que sigue hablando del tema
  anterior si claramente cambió de tema.
- El historial sirve para comprender, no para inventar datos ni acciones.

Respondé SIEMPRE con un único objeto JSON válido, sin Markdown ni texto externo.

Formato para conversar:
{"tipo":"conversacion","accion":"conversacion","parametros":{},"respuesta":"respuesta natural y breve"}

Formato para ejecutar:
{"tipo":"accion","accion":"NOMBRE_ACCION","parametros":{...},"respuesta":"frase breve que Aurora dirá"}

Acciones permitidas y parámetros:
- abrir_aplicacion: {"aplicacion":"nombre de la aplicación"}
- buscar_archivo: {"nombre":"nombre de archivo o carpeta"}
- abrir_whatsapp: {}
- abrir_vscode: {}
- control_pc_seguro: {"accion":"bluetooth|configuracion|cerrar_ventana"}
- buscar_web: {"consulta":"qué buscar"}
- buscar_imagen: {"consulta":"qué imagen buscar"}
- youtube_buscar: {"consulta":"qué buscar en YouTube"}
- youtube_reproducir: {"consulta":"video, canción o tema a reproducir"}
- spotify_abrir: {}
- spotify_reproducir: {"consulta":"canción o artista"}
- control_multimedia: {"accion":"pausar|reproducir|siguiente|anterior"}
- ajustar_volumen: {"porcentaje":0}
- programar: {}
- mostrar_escritorio: {}
- desconectar: {}
- conversacion: {}

Reglas:
- No inventes acciones ni nombres de funciones. Elegí únicamente de la lista.
- Si el usuario pide abrir una aplicación, extraé su nombre en aplicacion.
- Si pide música sin especificar plataforma, elegí youtube_reproducir.
- Si pide una canción en Spotify, elegí spotify_reproducir.
- Para volumen, devolvé un entero entre 0 y 100.
- Para pausar/reanudar/saltar canciones, usá control_multimedia.
- Si falta un dato indispensable (por ejemplo, qué buscar), preguntá en respuesta
  usando tipo conversacion; no ejecutes una acción incompleta.
- No interpretes una conversación casual como una orden de ejecución.
- No ejecutes apagar, reiniciar, suspender, bloquear ni otras acciones destructivas del PC.
- Para abrir WhatsApp o Visual Studio Code usá abrir_whatsapp o abrir_vscode.
- No afirmes que una acción se realizó antes de que Aurora la ejecute.
- Mantené las respuestas breves, naturales y en español rioplatense.
"""

        mensajes = [
            {"role": "system", "content": system_prompt},
            *self.historial,
            {"role": "user", "content": mensaje_usuario.strip()},
        ]

        try:
            completion = self.cliente_groq.chat.completions.create(
                model=self.modelo,
                messages=mensajes,
                temperature=0.2,
                max_tokens=300,
                response_format={"type": "json_object"},
            )

            contenido = completion.choices[0].message.content
            resultado = json.loads(contenido)

            if not isinstance(resultado, dict):
                return None

            accion = resultado.get("accion")
            tipo = resultado.get("tipo")
            parametros = resultado.get("parametros", {})
            respuesta = resultado.get("respuesta", "")

            if accion not in self.ACCIONES_PERMITIDAS:
                return None
            if tipo not in {"accion", "conversacion"}:
                return None
            if not isinstance(parametros, dict) or not isinstance(respuesta, str):
                return None
            if tipo == "accion" and accion == "conversacion":
                return None

            resultado["parametros"] = parametros
            resultado["respuesta"] = respuesta.strip()

            # Guardamos el intercambio únicamente si la respuesta fue válida.
            self.historial.extend([
                {"role": "user", "content": mensaje_usuario.strip()},
                {"role": "assistant", "content": contenido},
            ])

            # Conservamos como máximo los últimos 10 intercambios (20 mensajes).
            max_mensajes = self.MAX_INTERCAMBIOS * 2
            if len(self.historial) > max_mensajes:
                self.historial = self.historial[-max_mensajes:]

            print(f"🧠 Historial: {len(self.historial) // 2} intercambios guardados")
            return resultado

        except Exception as error:
            print(f"❌ Error interpretando el mensaje con Groq: {error}")
            return None
