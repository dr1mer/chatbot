import weaviate
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_weaviate.vectorstores import WeaviateVectorStore
from config import WEAVIATE_COLLECTION


class ParkingRetriever:
    """Wraps the Weaviate retriever and closes the client when done."""

    def __init__(self, k: int = 3):
        self._embeddings = GoogleGenerativeAIEmbeddings(
            model="models/gemini-embedding-001"
        )
        self._client = weaviate.connect_to_local()
        self._store = WeaviateVectorStore(
            client=self._client,
            index_name=WEAVIATE_COLLECTION,
            text_key="text",
            embedding=self._embeddings,
        )
        self._retriever = self._store.as_retriever(search_kwargs={"k": k})

    def __enter__(self):
        return self._retriever

    def __exit__(self, exc_type, exc_val, exc_tb):
        self._client.close()


def get_retriever(k: int = 3) -> ParkingRetriever:
    return ParkingRetriever(k=k)