from langchain_core.messages import BaseMessage
from langchain_google_genai import ChatGoogleGenerativeAI

from prompts import CONVERSACION_PRODUCTO_PROMPT, CONVERSACION_TECNICA_PROMPT


def responder_conversacion(mensaje: str, historial: list[BaseMessage], fase: str,
                            llm: ChatGoogleGenerativeAI) -> str:
    """Ejecuta la cadena de conversación adecuada para la fase controlada por Python."""
    prompt = CONVERSACION_PRODUCTO_PROMPT if fase == "producto" else CONVERSACION_TECNICA_PROMPT
    cadena = prompt | llm
    respuesta = cadena.invoke({"historial": historial, "mensaje": mensaje})
    return respuesta.text


def generar_prd(historial: list, llm):
    pass


def generar_documento_tecnico(prd_markdown: str, preferencias: str, contexto: str, llm):
    pass
