"""Recuperación de documentación técnica desde ChromaDB."""
import time
from typing import Callable, TypedDict

from langchain_chroma import Chroma
from langchain_google_genai import GoogleGenerativeAIEmbeddings

from config import CHROMA_DB_PATH, COLLECTION_NAME, EMBEDDING_MODEL

MARCAS_LIMITE_CUOTA = ("429", "RESOURCE_EXHAUSTED", "quota")
MAX_REINTENTOS_CONSULTA = 3
RETRASO_ENTRE_REINTENTOS = 3

# (intento, máx_intentos, segundos_de_espera) -> None. Permite a quien llame mostrar un
# aviso propio (p. ej. un st.status de Streamlit); rag.py no depende de la interfaz.
CallbackReintento = Callable[[int, int, float], None]


class ResultadoRecuperacion(TypedDict):
    """Resultado de una consulta RAG: contexto citable, fuentes y error si lo hubo."""

    contexto: str
    fuentes: list[str]
    error: str | None


def _buscar_con_reintentos(
    vectorstore: Chroma, consulta: str, k: int, on_reintento: CallbackReintento | None
) -> list:
    """Busca por similitud reintentando con espera creciente si se agota la cuota."""
    for intento in range(1, MAX_REINTENTOS_CONSULTA + 1):
        try:
            return vectorstore.similarity_search(consulta, k=k)
        except Exception as error:
            limite_de_cuota_superado = any(marca in str(error) for marca in MARCAS_LIMITE_CUOTA)
            if not limite_de_cuota_superado or intento == MAX_REINTENTOS_CONSULTA:
                raise
            espera = RETRASO_ENTRE_REINTENTOS * (2 ** intento)
            if on_reintento is not None:
                on_reintento(intento, MAX_REINTENTOS_CONSULTA, espera)
            time.sleep(espera)


def recuperar_documentos(
    consulta: str, api_key: str, k: int, on_reintento: CallbackReintento | None = None
) -> ResultadoRecuperacion:
    """Recupera los k fragmentos más similares a la consulta desde la colección indexada.

    La `api_key` es la introducida en la barra lateral de la app en ese momento, no la del
    entorno local: a diferencia de `indexador.py`, este módulo no lee `.env` ni `os.environ`.
    `on_reintento`, si se indica, se llama antes de cada espera por límite de cuota, para
    que quien llame pueda mostrar un aviso propio sin que este módulo dependa de Streamlit.
    """
    # 1. Abrimos la colección con el mismo modelo de embeddings usado al indexar.
    embeddings = GoogleGenerativeAIEmbeddings(model=EMBEDDING_MODEL, google_api_key=api_key)
    vectorstore = Chroma(
        collection_name=COLLECTION_NAME,
        embedding_function=embeddings,
        persist_directory=str(CHROMA_DB_PATH),
    )

    # 2. Comprobamos que hay base documental antes de buscar (cubre colección inexistente o vacía).
    total = len(vectorstore.get(include=[])["ids"])
    if total == 0:
        return ResultadoRecuperacion(
            contexto="",
            fuentes=[],
            error="No se encontró la base documental. (ERROR DE SERVIDOR)",
        )

    # 3. Búsqueda por similitud, con reintentos ante límites de cuota de la API.
    try:
        resultados = _buscar_con_reintentos(vectorstore, consulta, k, on_reintento)
    except Exception as error:
        return ResultadoRecuperacion(
            contexto="", fuentes=[], error=f"Error al consultar la base documental: {error}"
        )

    # 4. Construimos el contexto delimitado por fuente, para que el LLM pueda citarla.
    fuentes = [documento.metadata.get("fuente", "desconocida") for documento in resultados]
    bloques = [
        f"### Fuente: {fuente}\n{documento.page_content}"
        for documento, fuente in zip(resultados, fuentes)
    ]
    return ResultadoRecuperacion(contexto="\n\n---\n\n".join(bloques), fuentes=fuentes, error=None)
