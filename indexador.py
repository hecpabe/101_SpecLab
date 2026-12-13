"""Carga cada Markdown con Unstructured y lo indexa como un documento en ChromaDB."""
import os
import time
from getpass import getpass

from dotenv import load_dotenv
from langchain_community.document_loaders import UnstructuredMarkdownLoader
from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_google_genai import GoogleGenerativeAIEmbeddings

from config import (
    BATCH_SIZE,
    CHROMA_DB_PATH,
    COLLECTION_NAME,
    CORPUS_PATH,
    EMBEDDING_MODEL,
    MAX_REINTENTOS_LOTE,
    RETRASO_ENTRE_LOTES,
)

MARCAS_LIMITE_CUOTA = ("429", "RESOURCE_EXHAUSTED", "quota")


def _indexar_lote_con_reintentos(vectorstore: Chroma, lote: list[Document]) -> None:
    """Indexa un lote reintentando con espera creciente si se agota la cuota de la API."""
    for intento in range(1, MAX_REINTENTOS_LOTE + 1):
        try:
            vectorstore.add_documents(lote)
            return
        except Exception as error:
            limite_de_cuota_superado = any(marca in str(error) for marca in MARCAS_LIMITE_CUOTA)
            if not limite_de_cuota_superado or intento == MAX_REINTENTOS_LOTE:
                raise
            espera = RETRASO_ENTRE_LOTES * (2 ** intento)
            print(f"Límite de cuota alcanzado, reintento {intento}/{MAX_REINTENTOS_LOTE} en {espera}s...")
            time.sleep(espera)


def indexar() -> None:
    """Carga los Markdown, los indexa y muestra los registros almacenados."""
    # 1. Obtenemos la clave del proveedor: primero del fichero .env, si no, del entorno.
    load_dotenv()
    api_key = os.environ.get("GOOGLE_API_KEY", "").strip()
    if not api_key:
        api_key = getpass("Introduce tu API key de Google (entrada oculta): ").strip()
    if not api_key:
        raise ValueError("La API key no puede estar vacía. No se ha modificado la base.")

    # 2. Cargamos un documento por Markdown, sin fragmentación.
    archivos = sorted(archivo for archivo in CORPUS_PATH.rglob("*")
                      if archivo.is_file() and archivo.suffix.lower() == ".md")
    if not archivos:
        raise ValueError(f"No hay documentos Markdown en {CORPUS_PATH}")

    documentos = []
    for archivo in archivos:
        documento = UnstructuredMarkdownLoader(str(archivo), mode="single").load()[0]
        documento.metadata = {"fuente": str(archivo.relative_to(CORPUS_PATH))}
        documentos.append(documento)

    # 3. Configuramos embeddings e indexamos en lotes.
    embeddings = GoogleGenerativeAIEmbeddings(model=EMBEDDING_MODEL, google_api_key=api_key)
    vectorstore = Chroma(
        collection_name=COLLECTION_NAME,
        embedding_function=embeddings,
        persist_directory=str(CHROMA_DB_PATH),
    )

    # Indexamos. Previamente borramos la colección en caso de que exista.
    # Lotes pequeños y una pausa entre cada uno para no superar los límites por
    # minuto de la capa en uso; reintentos con espera creciente si aun así se agotan.
    vectorstore.reset_collection()
    for inicio in range(0, len(documentos), BATCH_SIZE):
        lote = documentos[inicio:inicio + BATCH_SIZE]
        _indexar_lote_con_reintentos(vectorstore, lote)
        print(f"Indexados {min(inicio + BATCH_SIZE, len(documentos))}/{len(documentos)} documentos.")
        if inicio + BATCH_SIZE < len(documentos):
            time.sleep(RETRASO_ENTRE_LOTES)

    # 4. Comprobamos y mostramos lo guardado en ChromaDB.
    total = len(vectorstore.get(include=[])["ids"])
    muestra = vectorstore.get(limit=5, include=["metadatas"])
    print(f"Documentos indexados en '{COLLECTION_NAME}': {total}")
    print("Muestra de IDs y metadatos almacenados:")
    for id_documento, metadato in zip(muestra["ids"], muestra["metadatas"]):
        print(f"  {id_documento}: {metadato}")


if __name__ == "__main__":
    indexar()
