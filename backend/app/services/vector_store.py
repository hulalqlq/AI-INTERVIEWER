import chromadb
from chromadb.utils import embedding_functions

from app.services.data_loader import load_curriculum
from app.services.curriculum_processor import curriculum_to_documents


# --------------------------------------------------
# ChromaDB setup
# --------------------------------------------------

client = chromadb.PersistentClient(
    path="./chroma_db"
)


# --------------------------------------------------
# Embedding model
# --------------------------------------------------

embedding_function = (
    embedding_functions.SentenceTransformerEmbeddingFunction(
        model_name="all-MiniLM-L6-v2"
    )
)


# --------------------------------------------------
# Create / load collection
# --------------------------------------------------

collection = client.get_or_create_collection(
    name="curriculum",
    embedding_function=embedding_function
)


# --------------------------------------------------
# Build vector database
# --------------------------------------------------

def build_curriculum_index():

    curriculum = load_curriculum()

    documents = curriculum_to_documents(
        curriculum
    )

    if not documents:
        return 0

    ids = []
    texts = []
    metadatas = []

    for index, document in enumerate(documents):

        metadata = document.get("metadata", {})

        day = metadata.get("day")

        # Make ID unique even if there are
        # multiple documents for one day.
        document_id = f"day-{day}-{index}"

        ids.append(document_id)

        texts.append(
            document.get("text", "")
        )

        metadatas.append(
            metadata
        )

    # --------------------------------------------------
    # Remove previous curriculum documents
    # --------------------------------------------------

    existing = collection.get()

    if existing["ids"]:

        collection.delete(
            ids=existing["ids"]
        )

    # --------------------------------------------------
    # Add documents to ChromaDB
    # --------------------------------------------------

    collection.add(
        ids=ids,
        documents=texts,
        metadatas=metadatas
    )

    return len(documents)


# --------------------------------------------------
# Search curriculum
# --------------------------------------------------

def search_curriculum(
    query: str,
    n_results: int = 3
):

    results = collection.query(
        query_texts=[query],
        n_results=n_results
    )

    return results