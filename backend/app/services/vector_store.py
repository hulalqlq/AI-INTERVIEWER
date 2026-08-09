import chromadb
from chromadb.utils import embedding_functions

from app.services.data_loader import load_curriculum
from app.services.curriculum_processor import curriculum_to_documents


# --------------------------------------------------
# Lazy-loaded ChromaDB setup
# --------------------------------------------------

def get_chroma_client():
    """Create a persistent ChromaDB client using /tmp on Render."""
    return chromadb.PersistentClient(
        path="/tmp/chroma_db"  # /tmp is writable on Render
    )


def get_embedding_function():
    """Lazy-load the embedding model only when needed."""
    return embedding_functions.SentenceTransformerEmbeddingFunction(
        model_name="all-MiniLM-L6-v2"
    )


def get_collection():
    """Get or create the curriculum collection."""
    client = get_chroma_client()
    embedding_function = get_embedding_function()
    return client.get_or_create_collection(
        name="curriculum",
        embedding_function=embedding_function
    )


# --------------------------------------------------
# Build vector database
# --------------------------------------------------

def build_curriculum_index():
    """Build the curriculum index in ChromaDB."""
    collection = get_collection()  # Lazy-loaded

    curriculum = load_curriculum()
    documents = curriculum_to_documents(curriculum)

    if not documents:
        return 0

    ids = []
    texts = []
    metadatas = []

    for index, document in enumerate(documents):
        metadata = document.get("metadata", {})
        day = metadata.get("day")

        # Make ID unique even if there are multiple documents for one day
        document_id = f"day-{day}-{index}"

        ids.append(document_id)
        texts.append(document.get("text", ""))
        metadatas.append(metadata)

    # Remove previous curriculum documents
    existing = collection.get()
    if existing["ids"]:
        collection.delete(ids=existing["ids"])

    # Add documents to ChromaDB
    collection.add(
        ids=ids,
        documents=texts,
        metadatas=metadatas
    )

    return len(documents)


# --------------------------------------------------
# Search curriculum
# --------------------------------------------------

def search_curriculum(query: str, n_results: int = 3):
    """Search the curriculum index for relevant content."""
    collection = get_collection()  # Lazy-loaded
    results = collection.query(
        query_texts=[query],
        n_results=n_results
    )
    return results


# --------------------------------------------------
# OPTIONAL: Call this on first request to build the index
# --------------------------------------------------

def ensure_index_built():
    """
    Check if the index has data; if not, build it.
    Call this from your main.py startup or first API call.
    """
    collection = get_collection()
    existing = collection.get()
    if not existing["ids"]:
        print("Building curriculum index for the first time...")
        count = build_curriculum_index()
        print(f"Index built with {count} documents.")
    return collection