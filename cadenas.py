"""Cadenas de conversación y generación estructurada del único asistente."""
import time
from typing import Callable, Iterator, TypedDict

import pydantic
from langchain_core.messages import BaseMessage
from langchain_google_genai import ChatGoogleGenerativeAI

from esquemas import PRD, DocumentoTecnico
from prompts import (CONVERSACION_PRODUCTO_PROMPT, CONVERSACION_TECNICA_PROMPT,
                      DOCUMENTO_TECNICO_PROMPT, PRD_PROMPT)

MARCAS_LIMITE_CUOTA = ("429", "RESOURCE_EXHAUSTED", "quota")
MARCAS_CLAVE_INVALIDA = ("API_KEY_INVALID", "PERMISSION_DENIED", "401", "UNAUTHENTICATED")
MAX_REINTENTOS_GENERACION = 3
RETRASO_ENTRE_REINTENTOS = 3

# (intento, máx_intentos, segundos_de_espera) -> None. Permite a quien llame mostrar un
# aviso propio (p. ej. un st.status de Streamlit); cadenas.py no depende de la interfaz.
CallbackReintento = Callable[[int, int, float], None]


class ResultadoPRD(TypedDict):
    """Resultado de generar el PRD: el documento validado o el error en castellano."""

    prd: PRD | None
    error: str | None


class ResultadoDocumentoTecnico(TypedDict):
    """Resultado de generar el documento técnico: el documento o el error en castellano."""

    documento_tecnico: DocumentoTecnico | None
    error: str | None


def responder_conversacion(mensaje: str, historial: list[BaseMessage], fase: str,
                            llm: ChatGoogleGenerativeAI) -> Iterator[str]:
    """Ejecuta la cadena de conversación adecuada para la fase controlada por Python.

    Emite la respuesta en fragmentos (streaming) en vez de esperar al texto completo, para
    que quien llame pueda mostrarla progresivamente (p. ej. `st.write_stream`).
    """
    prompt = CONVERSACION_PRODUCTO_PROMPT if fase == "producto" else CONVERSACION_TECNICA_PROMPT
    cadena = prompt | llm
    for fragmento in cadena.stream({"historial": historial, "mensaje": mensaje}):
        yield fragmento.text


def _invocar_con_reintentos(cadena, entrada: dict,
                             on_reintento: CallbackReintento | None):
    """Invoca una cadena reintentando con espera creciente si se agota la cuota de la API."""
    for intento in range(1, MAX_REINTENTOS_GENERACION + 1):
        try:
            return cadena.invoke(entrada)
        except Exception as error:
            limite_de_cuota_superado = any(marca in str(error) for marca in MARCAS_LIMITE_CUOTA)
            if not limite_de_cuota_superado or intento == MAX_REINTENTOS_GENERACION:
                raise
            espera = RETRASO_ENTRE_REINTENTOS * (2 ** intento)
            if on_reintento is not None:
                on_reintento(intento, MAX_REINTENTOS_GENERACION, espera)
            time.sleep(espera)


def _traducir_error(error: Exception) -> str:
    """Convierte cualquier fallo de generación en un mensaje en castellano para la interfaz."""
    texto = str(error)
    if isinstance(error, pydantic.ValidationError):
        return f"La respuesta del modelo no cumplió el formato esperado: {error}"
    if any(marca in texto for marca in MARCAS_LIMITE_CUOTA):
        return "Se agotó la cuota de la API de Google tras varios reintentos. Inténtalo de nuevo más tarde."
    if any(marca in texto for marca in MARCAS_CLAVE_INVALIDA):
        return "La clave de API de Google no es válida o no tiene permisos para este modelo."
    return f"No se pudo generar el documento: {error}"


def generar_prd(historial: list[BaseMessage], llm: ChatGoogleGenerativeAI,
                 on_reintento: CallbackReintento | None = None) -> ResultadoPRD:
    """Genera el PRD como salida estructurada a partir del historial de conversación.

    No consulta el RAG (la fase de producto no requiere el corpus).
    Cualquier fallo de la llamada o de validación se traduce a `error`; nunca se propaga,
    para que quien llame pueda conservar la última versión válida.
    """
    # Pasamos el prompt de PRD al LLM estructurando la salida al formato PRD
    cadena = PRD_PROMPT | llm.with_structured_output(PRD)
    try:
        prd = _invocar_con_reintentos(cadena, {"historial": historial}, on_reintento)
    except Exception as error:
        return ResultadoPRD(prd=None, error=_traducir_error(error))
    return ResultadoPRD(prd=prd, error=None)


def generar_documento_tecnico(prd_markdown: str, preferencias: str, contexto: str,
                               llm: ChatGoogleGenerativeAI,
                               on_reintento: CallbackReintento | None = None
                               ) -> ResultadoDocumentoTecnico:
    """Genera el documento técnico a partir del PRD, las preferencias y el contexto RAG.

    La recuperación (`rag.recuperar_documentos`) ya se ha ejecutado antes de llamar aquí
    (en app.py); esta función solo genera, no recupera. Mismo tratamiento de errores que
    `generar_prd`.
    """
    # Misma idea de flujo que en generar_prd
    cadena = DOCUMENTO_TECNICO_PROMPT | llm.with_structured_output(DocumentoTecnico)
    entrada = {"prd": prd_markdown, "preferencias": preferencias, "contexto": contexto}
    try:
        documento = _invocar_con_reintentos(cadena, entrada, on_reintento)
    except Exception as error:
        return ResultadoDocumentoTecnico(documento_tecnico=None, error=_traducir_error(error))
    return ResultadoDocumentoTecnico(documento_tecnico=documento, error=None)


def construir_consulta_tecnica(prd: PRD, preferencias: list[str]) -> str:
    """Construye la consulta para el RAG a partir del PRD acordado y las preferencias técnicas.

    Determinista: no invoca ningún modelo, sino que prepara la entrada del RAG. Combina la
    introducción del PRD con las preferencias técnicas literales expresadas en la
    conversación, que es de donde salen las tecnologías a buscar en el corpus.
    """
    preferencias_texto = "\n".join(preferencias) if preferencias else ""
    return f"{prd.introduccion}\n{preferencias_texto}".strip()
