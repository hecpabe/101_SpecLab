from pathlib import Path

DIRECTORIO = Path(__file__).resolve().parent
CORPUS_PATH = DIRECTORIO / "corpus"
CHROMA_DB_PATH = DIRECTORIO / "chroma_db"
COLLECTION_NAME = "speclab"
EMBEDDING_MODEL = "gemini-embedding-001"
MODELOS = ["gemini-flash-latest", "gemini-pro-latest", "gemini-3.5-flash-lite"]
TEMPERATURE = 0.2
SEARCH_K = 3
BATCH_SIZE = 8
# La capa de la API de embeddings limita por peticiones/min,
# tokens/min y peticiones/día. Estas constantes espacian las peticiones del
# indexador y reintentan con espera creciente si aun así se agota la cuota.
RETRASO_ENTRE_LOTES = 6
MAX_REINTENTOS_LOTE = 5
