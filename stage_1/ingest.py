from pathlib import Path
import weaviate
from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_weaviate.vectorstores import WeaviateVectorStore
from config import WEAVIATE_COLLECTION

DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "parking_knowledge.txt"

def ingest():
    print("Loading from:", DATA_FILE)

    loader = TextLoader(str(DATA_FILE), encoding="utf-8")
    docs = loader.load()

    splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
    chunks = splitter.split_documents(docs)

    embeddings = GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001")

    client = weaviate.connect_to_local()

    WeaviateVectorStore.from_documents(
        documents=chunks,
        embedding=embeddings,
        client=client,
        index_name=WEAVIATE_COLLECTION,
        text_key="text",
    )

    client.close()
    print(f"Ingested {len(chunks)} chunks into Weaviate.")

if __name__ == "__main__":
    ingest()