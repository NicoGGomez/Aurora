
import json
import re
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

    DECISIONES_INTERVENCION = {
        "complementar",
        "corregir",
        "interrumpir",
        "cambiar_tema",
        "continuar",
        "ignorar",
    }

    MAX_INTERCAMBIOS = 10

    # Esquemas cerrados: ninguna acción puede ejecutarse con parámetros
    # inventados, faltantes o de un tipo inesperado.
    ESQUEMAS_ACCIONES = {
        "abrir_aplicacion": {"aplicacion": "texto"},
        "buscar_archivo": {"nombre": "texto"},
        "abrir_whatsapp": {},
        "abrir_vscode": {},
        "control_pc_seguro": {"accion": {"bluetooth", "configuracion", "cerrar_ventana"}},
        "buscar_web": {"consulta": "texto"},
        "buscar_imagen": {"consulta": "texto"},
        "youtube_buscar": {"consulta": "texto"},
        "youtube_reproducir": {"consulta": "texto"},
        "spotify_abrir": {},
        "spotify_reproducir": {"consulta": "texto"},
        "control_multimedia": {"accion": {"pausar", "reproducir", "siguiente", "anterior"}},
        "ajustar_volumen": {"porcentaje": "entero_0_100"},
        "programar": {},
        "mostrar_escritorio": {},
        "desconectar": {},
    }

    @classmethod
    def _validar_parametros_accion(cls, accion: str, parametros: Any) -> bool:
        esquema = cls.ESQUEMAS_ACCIONES.get(accion)
        if esquema is None or not isinstance(parametros, dict):
            return False

        # Se exige coincidencia exacta de claves para evitar argumentos extra.
        if set(parametros.keys()) != set(esquema.keys()):
            return False

        for clave, regla in esquema.items():
            valor = parametros[clave]

            if regla == "texto":
                if not isinstance(valor, str) or not valor.strip():
                    return False
            elif regla == "entero_0_100":
                # bool es subtipo de int en Python, por eso se excluye explícitamente.
                if isinstance(valor, bool) or not isinstance(valor, int):
                    return False
                if not 0 <= valor <= 100:
                    return False
            elif isinstance(regla, set):
                if not isinstance(valor, str) or valor.strip().lower() not in regla:
                    return False
                parametros[clave] = valor.strip().lower()

        return True

    def __init__(
        self,
        modelo: str = "qwen2.5:1.5b",
        url: str = "http://localhost:11434/api/chat"
    ):
        self.modelo = modelo
        self.url = url
        self.historial = []

        print(f"🧠 Conectando MotorIA con Ollama ({modelo})...")

    # --------------------------------------------------
    # HISTORIAL
    # --------------------------------------------------

    def limpiar_historial(self):
        self.historial.clear()
        print("🧹 Historial conversacional de Aurora borrado")

    def _guardar_intercambio(self, usuario: str, asistente: str):
        self.historial.extend([
            {"role": "user", "content": usuario},
            {"role": "assistant", "content": asistente}
        ])

        max_mensajes = self.MAX_INTERCAMBIOS * 2

        if len(self.historial) > max_mensajes:
            self.historial = self.historial[-max_mensajes:]

    # --------------------------------------------------
    # COMUNICACIÓN CON OLLAMA
    # --------------------------------------------------

    def _consultar_ollama(
        self,
        mensajes: list,
        temperature: float = 0.2,
        num_predict: int = 150
    ) -> Optional[dict]:

        datos = {
            "model": self.modelo,
            "messages": mensajes,
            "stream": False,
            "format": "json",
            "keep_alive": "30m",
            "options": {
                "temperature": temperature,
                "num_predict": num_predict,
                "num_ctx": 2048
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

            contenido = contenido_api.get("message", {}).get("content", "")

            if not isinstance(contenido, str) or not contenido.strip():
                return None

            resultado = json.loads(contenido)

            if not isinstance(resultado, dict):
                return None

            return resultado

        except urllib.error.URLError as error:
            print(f"❌ Error conectando con Ollama: {error}")
            return None

        except json.JSONDecodeError as error:
            print(f"❌ JSON inválido recibido de Ollama: {error}")
            return None

        except Exception as error:
            print(f"❌ Error consultando Ollama: {error}")
            return None

    # --------------------------------------------------
    # INTERPRETACIÓN PRINCIPAL
    # --------------------------------------------------

    def interpretar(self, mensaje_usuario: str) -> Optional[dict[str, Any]]:

        if not isinstance(mensaje_usuario, str):
            return None

        mensaje_usuario = mensaje_usuario.strip()

        if not mensaje_usuario:
            return None

        system_prompt = """
Sos Aurora, una asistente virtual de escritorio que habla español rioplatense.

Tu trabajo es interpretar lo que el usuario quiere y decidir si corresponde
responder conversando o ejecutar una acción.

CONTEXTO:
- Tenés acceso al historial de la conversación.
- Usalo para entender referencias como "él", "ella", "eso" o preguntas de seguimiento.
- El mensaje actual tiene prioridad.
- No inventes información ni acciones.

FORMATO OBLIGATORIO:
Respondé exclusivamente con un objeto JSON válido.

Para conversar:
{
  "tipo": "conversacion",
  "accion": "conversacion",
  "parametros": {},
  "respuesta": "respuesta natural y breve"
}

Para ejecutar una acción:
{
  "tipo": "accion",
  "accion": "NOMBRE_ACCION",
  "parametros": {},
  "respuesta": "frase breve que Aurora dirá"
}

ACCIONES PERMITIDAS Y PARÁMETROS:

- abrir_aplicacion: {"aplicacion":"nombre"}
- buscar_archivo: {"nombre":"archivo o carpeta"}
- abrir_whatsapp: {}
- abrir_vscode: {}
- control_pc_seguro: {"accion":"bluetooth|configuracion|cerrar_ventana"}
- buscar_web: {"consulta":"qué buscar"}
- buscar_imagen: {"consulta":"qué imagen buscar"}
- youtube_buscar: {"consulta":"qué buscar"}
- youtube_reproducir: {"consulta":"video o canción"}
- spotify_abrir: {}
- spotify_reproducir: {"consulta":"canción o artista"}
- control_multimedia: {"accion":"pausar|reproducir|siguiente|anterior"}
- ajustar_volumen: {"porcentaje":0}
- programar: {}
- mostrar_escritorio: {}
- desconectar: {}

REGLAS IMPORTANTES:

1. Una pregunta, opinión, explicación o conversación casual
   siempre corresponde a tipo "conversacion".

2. Si tipo es "conversacion":
   - accion debe ser "conversacion".
   - parametros debe ser {}.
   - respuesta nunca puede estar vacía.

3. Si tipo es "accion":
   - accion debe pertenecer a la lista permitida.
   - parametros debe respetar el formato de esa acción.

4. No uses buscar_web para responder preguntas generales
   que puedas contestar conversando.

5. Si el usuario pide explícitamente buscar información en Internet,
   utilizá buscar_web.

6. Si pide abrir una aplicación, extraé su nombre.

7. Si pide música sin especificar plataforma,
   elegí youtube_reproducir.

8. Si pide una canción en Spotify,
   elegí spotify_reproducir.

9. Para volumen, devolvé un entero entre 0 y 100.

10. Para pausar, reanudar o saltar canciones,
    usá control_multimedia.

11. Si falta un dato indispensable, preguntá usando conversación.

12. No interpretes una conversación casual como una orden.

13. No ejecutes acciones destructivas como apagar,
    reiniciar, suspender o bloquear el equipo.

14. No afirmes que una acción se realizó antes de ejecutarla.

15. Mantené las respuestas breves, naturales y en español rioplatense.
"""

        mensajes = [
            {"role": "system", "content": system_prompt},
            *self.historial,
            {"role": "user", "content": mensaje_usuario}
        ]

        print(f"🧠 Interpretando: {mensaje_usuario}")

        resultado = self._consultar_ollama(
            mensajes,
            temperature=0.2,
            num_predict=150
        )

        if resultado is None:
            return None

        # Validar tipos antes de utilizarlos.
        tipo = resultado.get("tipo")
        accion = resultado.get("accion")
        parametros = resultado.get("parametros", {})
        respuesta = resultado.get("respuesta", "")

        if tipo not in {"conversacion", "accion"}:
            print("⚠️ Tipo de intención inválido")
            return None

        if not isinstance(parametros, dict):
            print("⚠️ Parámetros inválidos")
            return None

        if not isinstance(respuesta, str):
            print("⚠️ Respuesta inválida")
            return None

        respuesta = respuesta.strip()

        if tipo == "conversacion":

            # Normalización: una conversación nunca es una acción.
            accion = "conversacion"
            parametros = {}

            if not respuesta:
                print("⚠️ Respuesta conversacional vacía")
                return None

        elif tipo == "accion":

            if accion not in self.ACCIONES_PERMITIDAS or accion == "conversacion":
                print(f"⚠️ Acción no permitida o incompatible: {accion}")
                return None

            if not self._validar_parametros_accion(accion, parametros):
                print(
                    f"⚠️ Parámetros rechazados para '{accion}': "
                    f"{parametros!r}"
                )
                return None

            # Una acción no es una respuesta factual de la conversación.
            # Se mantiene fuera del historial para no contaminar seguimientos.

        resultado_final = {
            "tipo": tipo,
            "accion": accion,
            "parametros": parametros,
            "respuesta": respuesta
        }

        print(f"🧠 INTENCIÓN: {resultado_final}")

        if tipo == "conversacion":
            self._guardar_intercambio(mensaje_usuario, respuesta)

        return resultado_final

    # --------------------------------------------------
    # ANÁLISIS DE INTERVENCIONES
    # --------------------------------------------------

    def analizar_intervencion(self, mensaje_usuario: str) -> dict:

        if not isinstance(mensaje_usuario, str):
            return {"decision": "ignorar"}

        mensaje_usuario = mensaje_usuario.strip()

        if not mensaje_usuario:
            return {"decision": "ignorar"}

        # Las órdenes inequívocas no necesitan una consulta a Ollama.
        normalizado = mensaje_usuario.lower().strip()
        normalizado = normalizado.replace("á", "a").replace("é", "e").replace("í", "i").replace("ó", "o").replace("ú", "u")
        normalizado = re.sub(r"[,.!?¡¿]", "", normalizado)
        normalizado = " ".join(normalizado.split())

        if normalizado in {"para", "para aurora", "aurora para", "callate", "callate aurora", "silencio", "basta", "detente", "detenete", "corta"}:
            resultado = {"decision": "interrumpir", "motivo": "orden explícita de detener la voz"}
            print(f"🧠 Análisis contextual: {resultado['decision']} | {resultado['motivo']}")
            return resultado

        if normalizado in {"segui", "continua", "continua aurora", "aurora continua", "retoma", "segui aurora"}:
            resultado = {"decision": "continuar", "motivo": "pedido explícito de continuar"}
            print(f"🧠 Análisis contextual: {resultado['decision']} | {resultado['motivo']}")
            return resultado

        if re.match(r"^(no,|no\b|en realidad\b|quise decir\b|me referia a\b|eso no\b)", normalizado):
            resultado = {"decision": "corregir", "motivo": "el usuario parece estar corrigiendo la respuesta"}
            print(f"🧠 Análisis contextual: {resultado['decision']} | {resultado['motivo']}")
            return resultado

        # Una pregunta nueva dirigida a Aurora se procesa directamente. No hace
        # falta gastar otra inferencia clasificándola primero.
        interrogativos = ("que ", "quien ", "quién ", "como ", "cómo ", "cuando ", "donde ", "por que ", "por qué ", "cual ", "cuál ", "cuanto ", "cuánto ", "y quien ", "y quién ", "y que ", "y qué ")
        if "?" in mensaje_usuario or normalizado.startswith(interrogativos):
            resultado = {"decision": "cambiar_tema", "motivo": "pregunta nueva dirigida a Aurora"}
            print(f"🧠 Análisis contextual: {resultado['decision']} | {resultado['motivo']}")
            return resultado

        system_prompt = """
Sos el analizador contextual de Aurora.

El usuario acaba de decir algo mientras Aurora estaba hablando.

Tu tarea es determinar qué quiere hacer el usuario.

CLASIFICACIONES:

- complementar: agrega información relacionada con el tema actual.
- corregir: corrige o cuestiona algo que Aurora está diciendo.
- interrumpir: pide explícitamente detener la respuesta.
- cambiar_tema: inicia otra pregunta o asunto.
- continuar: pide explícitamente que Aurora retome su respuesta.
- ignorar: ruido, conversación ajena o mensaje sin relación clara.

Respondé exclusivamente con JSON:

{
  "decision": "complementar",
  "motivo": "explicación breve"
}

REGLAS:

- Interpretá referencias utilizando el historial.
- No ignores automáticamente mensajes cortos.
- Una pregunta nueva dirigida a Aurora es cambiar_tema.
- Una corrección sobre el tema actual es corregir.
- "Pará", "callate", "silencio" o "detenete"
  son interrumpir cuando están dirigidos a Aurora.
- "Aurora, continuá", "seguí" o "retomá"
  son continuar cuando están dirigidos a Aurora.
- Una frase aislada sobre otro asunto no implica cambiar_tema.
- Si hay dudas sobre si el mensaje está dirigido a Aurora,
  elegí ignorar.
"""

        mensajes = [
            {"role": "system", "content": system_prompt},
            *self.historial,
            {"role": "user", "content": mensaje_usuario}
        ]

        resultado = self._consultar_ollama(
            mensajes,
            temperature=0.1,
            num_predict=80
        )

        if resultado is None:
            return {"decision": "ignorar"}

        decision = resultado.get("decision")

        if decision not in self.DECISIONES_INTERVENCION:
            return {"decision": "ignorar"}

        resultado_final = {
            "decision": decision,
            "motivo": str(resultado.get("motivo", ""))
        }

        print(
            f"🧠 Análisis contextual: "
            f"{decision} | {resultado_final['motivo']}"
        )

        return resultado_final
