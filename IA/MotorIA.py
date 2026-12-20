
import json
import urllib.request
import urllib.error
from typing import Any, Optional


class MotorIA:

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

    MAX_INTERCAMBIOS = 10

    def __init__(
        self,
        modelo: str = "qwen2.5:3b",
        url: str = "http://localhost:11434/api/chat"
    ):
        self.modelo = modelo
        self.url = url
        self.historial = []

        print(f"🧠 Conectando MotorIA con Ollama ({modelo})...")

    def limpiar_historial(self):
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
- Usalos para entender referencias como "él", "ella", "eso" o preguntas de seguimiento.
- El mensaje actual tiene prioridad.
- No inventes datos ni acciones.

Respondé SIEMPRE con un único objeto JSON válido, sin Markdown ni texto externo.

Formato para conversar:
{"tipo":"conversacion","accion":"conversacion","parametros":{},"respuesta":"respuesta natural y breve"}

Formato para ejecutar:
{"tipo":"accion","accion":"NOMBRE_ACCION","parametros":{},"respuesta":"frase breve que Aurora dirá"}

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

REGLAS:
- Elegí únicamente acciones de la lista.
- Si pide abrir una aplicación, extraé su nombre en aplicacion.
- Si pide música sin especificar plataforma, elegí youtube_reproducir.
- Si pide una canción en Spotify, elegí spotify_reproducir.
- Para volumen, devolvé un entero entre 0 y 100.
- Para pausar, reanudar o saltar canciones, usá control_multimedia.
- Si falta un dato indispensable, preguntá usando tipo conversacion.
- No interpretes una conversación casual como una orden.
- No ejecutes apagar, reiniciar, suspender, bloquear ni otras acciones destructivas.
- Para WhatsApp y Visual Studio Code usá sus acciones específicas.
- No afirmes que una acción se realizó antes de que Aurora la ejecute.
- Mantené las respuestas breves y naturales.
"""

        mensajes = [
            {"role": "system", "content": system_prompt},
            *self.historial,
            {"role": "user", "content": mensaje_usuario.strip()}
        ]

        datos = {
            "model": self.modelo,
            "messages": mensajes,
            "stream": False,
            "format": "json",
            "options": {
                "temperature": 0.2
            }
        }

        try:
            solicitud = urllib.request.Request(
                self.url,
                data=json.dumps(datos).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST"
            )

            with urllib.request.urlopen(solicitud, timeout=120) as respuesta:
                contenido_api = json.loads(
                    respuesta.read().decode("utf-8")
                )

            contenido = contenido_api["message"]["content"]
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

            if not isinstance(parametros, dict):
                return None

            if not isinstance(respuesta, str):
                return None

            if tipo == "accion" and accion == "conversacion":
                return None

            resultado["parametros"] = parametros
            resultado["respuesta"] = respuesta.strip()

            self.historial.extend([
                {"role": "user", "content": mensaje_usuario.strip()},
                {"role": "assistant", "content": contenido}
            ])

            max_mensajes = self.MAX_INTERCAMBIOS * 2

            if len(self.historial) > max_mensajes:
                self.historial = self.historial[-max_mensajes:]

            print(
                f"🧠 Historial: "
                f"{len(self.historial) // 2} intercambios guardados"
            )

            return resultado

        except urllib.error.URLError as error:
            print(f"❌ Error conectando con Ollama: {error}")
            return None

        except Exception as error:
            print(f"❌ Error interpretando el mensaje con Ollama: {error}")
            return None

import json
import urllib.request
import urllib.error
from typing import Any, Optional


class MotorIA:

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

    MAX_INTERCAMBIOS = 10

    def __init__(
        self,
        modelo: str = "qwen2.5:3b",
        url: str = "http://localhost:11434/api/chat"
    ):
        self.modelo = modelo
        self.url = url
        self.historial = []

        print(f"🧠 Conectando MotorIA con Ollama ({modelo})...")

    def limpiar_historial(self):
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
- Usalos para entender referencias como "él", "ella", "eso" o preguntas de seguimiento.
- El mensaje actual tiene prioridad.
- No inventes datos ni acciones.

Respondé SIEMPRE con un único objeto JSON válido, sin Markdown ni texto externo.

Formato para conversar:
{"tipo":"conversacion","accion":"conversacion","parametros":{},"respuesta":"respuesta natural y breve"}

Formato para ejecutar:
{"tipo":"accion","accion":"NOMBRE_ACCION","parametros":{},"respuesta":"frase breve que Aurora dirá"}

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

REGLAS:
- Elegí únicamente acciones de la lista.
- Si pide abrir una aplicación, extraé su nombre en aplicacion.
- Si pide música sin especificar plataforma, elegí youtube_reproducir.
- Si pide una canción en Spotify, elegí spotify_reproducir.
- Para volumen, devolvé un entero entre 0 y 100.
- Para pausar, reanudar o saltar canciones, usá control_multimedia.
- Si falta un dato indispensable, preguntá usando tipo conversacion.
- No interpretes una conversación casual como una orden.
- No ejecutes apagar, reiniciar, suspender, bloquear ni otras acciones destructivas.
- Para WhatsApp y Visual Studio Code usá sus acciones específicas.
- No afirmes que una acción se realizó antes de que Aurora la ejecute.
- Mantené las respuestas breves y naturales.
"""

        mensajes = [
            {"role": "system", "content": system_prompt},
            *self.historial,
            {"role": "user", "content": mensaje_usuario.strip()}
        ]

        datos = {
            "model": self.modelo,
            "messages": mensajes,
            "stream": False,
            "format": "json",
            "options": {
                "temperature": 0.2
            }
        }

        try:
            solicitud = urllib.request.Request(
                self.url,
                data=json.dumps(datos).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST"
            )

            with urllib.request.urlopen(solicitud, timeout=120) as respuesta:
                contenido_api = json.loads(
                    respuesta.read().decode("utf-8")
                )

            contenido = contenido_api["message"]["content"]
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

            if not isinstance(parametros, dict):
                return None

            if not isinstance(respuesta, str):
                return None

            if tipo == "accion" and accion == "conversacion":
                return None

            resultado["parametros"] = parametros
            resultado["respuesta"] = respuesta.strip()

            self.historial.extend([
                {"role": "user", "content": mensaje_usuario.strip()},
                {"role": "assistant", "content": contenido}
            ])

            max_mensajes = self.MAX_INTERCAMBIOS * 2

            if len(self.historial) > max_mensajes:
                self.historial = self.historial[-max_mensajes:]

            print(
                f"🧠 Historial: "
                f"{len(self.historial) // 2} intercambios guardados"
            )

            return resultado

        except urllib.error.URLError as error:
            print(f"❌ Error conectando con Ollama: {error}")
            return None

        except Exception as error:
            print(f"❌ Error interpretando el mensaje con Ollama: {error}")
            return None
