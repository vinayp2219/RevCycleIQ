
from pathlib import Path

import chromadb
from sentence_transformers import SentenceTransformer


# ==========================================
# 1. PROJECT PATHS
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CHROMA_DIR = PROJECT_ROOT / "data" / "chroma_db"


# ==========================================
# 2. LOAD EMBEDDING MODEL
# ==========================================

print("Loading embedding model...")

embedding_model = SentenceTransformer(
    "all-MiniLM-L6-v2"
)

print("Embedding model loaded successfully!")


# ==========================================
# 3. CONNECT TO CHROMADB
# ==========================================

client = chromadb.PersistentClient(
    path=str(CHROMA_DIR)
)

collection = client.get_collection(
    name="revcycleiq_documents"
)

print("Connected to ChromaDB.")
print("Stored chunks:", collection.count())


# ==========================================
# 4. RETRIEVAL FUNCTION
# ==========================================

def retrieve_documents(question, top_k=3):

    question_embedding = embedding_model.encode(
        [question]
    ).tolist()

    results = collection.query(
        query_embeddings=question_embedding,
        n_results=min(top_k, collection.count()),
        include=["documents", "metadatas", "distances"]
    )

    retrieved_documents = []

    for index in range(len(results["documents"][0])):

        retrieved_documents.append({
            "content": results["documents"][0][index],
            "source": results["metadatas"][0][index]["source"],
            "chunk_number": results["metadatas"][0][index]["chunk_number"],
            "distance": results["distances"][0][index]
        })

    return retrieved_documents


# ==========================================
# 5. CONTINUOUS QUESTION-ANSWER LOOP
# ==========================================

def start_chat():

    print("\n" + "=" * 60)
    print("       REV CYCLE IQ - HEALTHCARE ASSISTANT")
    print("=" * 60)

    print("Ask questions about healthcare billing and denials.")
    print("Type 'exit' to close the assistant.")

    while True:

        question = input("\nYou: ").strip()

        # Exit condition
        if question.lower() in ["exit", "quit", "bye"]:
            print("\nRevCycleIQ: Thank you! Goodbye.")
            break

        # Empty input validation
        if not question:
            print("RevCycleIQ: Please enter a question.")
            continue

        try:

            results = retrieve_documents(question)

            print("\nRevCycleIQ: Here is the relevant information:")

            for index, result in enumerate(results, start=1):

                print(f"\n--- Reference {index} ---")

                print("Source:", result["source"])

                print(result["content"])

        except Exception as error:

            print("\nRevCycleIQ: Something went wrong.")
            print("Error:", error)


# ==========================================
# 6. RUN ASSISTANT
# ==========================================

if __name__ == "__main__":
    start_chat()
