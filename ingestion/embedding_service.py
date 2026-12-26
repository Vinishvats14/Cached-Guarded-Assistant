
from langchain_huggingface import HuggingFaceEmbeddings

# Load the embedding model
embedding_model = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2",
    model_kwargs={"device": "cpu"},
    encode_kwargs={"normalize_embeddings": True}
)


def generate_embedding(text: str) -> list[float]:
    """
    Convert one text chunk into a 384-dimensional vector.
    """
    return embedding_model.embed_query(text)


def generate_embeddings(texts: list[str]) -> list[list[float]]:
    """
    Convert multiple text chunks into embeddings.
    """
    return embedding_model.embed_documents(texts)
