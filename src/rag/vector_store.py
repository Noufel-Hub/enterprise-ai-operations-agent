from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings

from langchain_community.vectorstores import FAISS
from langchain_community.vectorstores.utils import DistanceStrategy

from src.rag.document_loader import load_documents
from src.rag.chunking import chunk_documents
from src.rag.embeddings import get_embedding_model

from functools import lru_cache


def build_vector_store(
    chunks: list[Document],
    embedding_model: Embeddings
) -> FAISS:
    """Build a FAISS index using normalized document embeddings."""

    vector_store = FAISS.from_documents(
        documents=chunks,
        embedding=embedding_model,
        distance_strategy=DistanceStrategy.MAX_INNER_PRODUCT
    )

    return vector_store


def create_knowledge_base_index() -> FAISS:
    """Load, chunk, embed and index the technical knowledge base."""

    documents = load_documents()

    chunks = chunk_documents(documents)

    embedding_model = get_embedding_model()

    vector_store = build_vector_store(
        chunks,
        embedding_model
    )

    return vector_store


@lru_cache(maxsize=1)
def get_vector_store() -> FAISS:
    """Return the cached technical knowledge base index."""

    return create_knowledge_base_index()