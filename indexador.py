"""Carga cada Markdown con Unstructured y lo indexa como un documento en ChromaDB."""
import os
from getpass import getpass


from config import CORPUS_PATH


def indexar() -> None:
    """Carga los Markdown, los indexa y muestra los registros almacenados."""
    # 1. Obtenemos la clave del proveedor.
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

    # TODO LOADER

    # 3. Configuramos embeddings e indexamos en lotes.
    # TODO

    # Indexamos. Previamente borramos la colección en caso de que exista
    # TODO

    # 4. Comprobamos y mostramos lo guardado en ChromaDB.
    # TODO


if __name__ == "__main__":
    indexar()
