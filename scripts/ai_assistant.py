
import os
from pathlib import Path

import chromadb
from dotenv import load_dotenv
from openai import OpenAI
from sentence_transformers import SentenceTransformer


# --------------------------------------------------
# 1. PROJECT CONFIGURATION
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent

load_dotenv(PROJECT_ROOT / ".env")

API_KEY = os.getenv("OPENROUTER_API_KEY")

if not API_KEY:
    raise ValueError(
        "OPENROUTER_API_KEY is missing. Please check your .env file."
    )

MODEL = "openrouter/free"

# OpenRouter connection
client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=API_KEY
)


# --------------------------------------------------
# 2. LOAD CHROMADB AND EMBEDDING MODEL
# --------------------------------------------------

print("Loading RevCycleIQ knowledge base...")

embedding_model = SentenceTransformer("all-MiniLM-L6-v2")

chroma_client = chromadb.PersistentClient(
    path=str(PROJECT_ROOT / "data" / "chroma_db")
)

collection = chroma_client.get_collection(
    name="revcycleiq_documents"
)

print(f"Knowledge base loaded: {collection.count()} chunks")


# --------------------------------------------------
# 3. RETRIEVE RELEVANT DOCUMENTS
# --------------------------------------------------


def retrieve_context(question, top_k=3):

    question_embedding = embedding_model.encode(
        question
    ).tolist()

    results = collection.query(
        query_embeddings=[question_embedding],
        n_results=min(top_k, collection.count()),
        include=["documents", "metadatas", "distances"]
    )

    documents = results["documents"][0]
    metadatas = results["metadatas"][0]
    distances = results["distances"][0]

    context_parts = []
    sources = []

    for i, (document, metadata, distance) in enumerate(
        zip(documents, metadatas, distances),
        start=1
    ):

        source = metadata.get("source", "Unknown source")
        chunk = metadata.get("chunk_number", "Unknown")

        context_parts.append(
            f"[Source {i}]\n"
            f"Document: {source}\n"
            f"Chunk: {chunk}\n"
            f"Content: {document}"
        )

        sources.append({
            "number": i,
            "source": source,
            "chunk": chunk,
            "content": document,
            "distance": round(float(distance), 4)
        })

    context = "\n\n".join(context_parts)

    return context, sources


# --------------------------------------------------
# 4. GENERATE ANSWER USING OPENROUTER
# --------------------------------------------------

def generate_answer(question, context, history):

    system_prompt = """
    You are RevCycleIQ, an AI assistant for healthcare
    revenue cycle management.

    Answer questions using the supplied knowledge-base context.

    Instructions:
    1. Use the retrieved context as your primary source.
    2. Do not invent healthcare billing rules or payer policies.
    3. If the context does not contain the answer, clearly say so.
    4. Explain answers in simple, professional language.
    5. Cite supporting material using [Source 1], [Source 2], etc.
    6. Do not claim that synthetic educational documents are
       official payer policies.
    7. Previous conversation can help interpret the question,
       but it must not replace supporting knowledge-base evidence.

    The knowledge base contains synthetic educational examples.
    """

    messages = [
        {"role": "system", "content": system_prompt}
    ]

    # Include recent conversation history
    messages.extend(history[-6:])

    messages.append({
        "role": "user",
        "content": f"""
        Question:
        {question}

        Retrieved knowledge-base context:
        {context}

        Answer the question using this context and include
        source references.
        """
    })

    response = client.chat.completions.create(
        model=MODEL,
        messages=messages,
        temperature=0.2
    )

    return response.choices[0].message.content


# --------------------------------------------------
# 5. START INTERACTIVE AI ASSISTANT
# --------------------------------------------------

def start_chat():

    conversation_history = []

    print("\n======================================")
    print("       RevCycleIQ AI Assistant")
    print("======================================")
    print("Ask questions about healthcare billing,")
    print("denial management, payment posting and AR.")
    print("Type 'exit' to stop.\n")

    while True:

        question = input("You: ").strip()

        if question.lower() in ["exit", "quit", "bye"]:
            print("\nRevCycleIQ: Goodbye!")
            break

        if not question:
            continue

        try:

            print("\nSearching knowledge base...")

            context,sources = retrieve_context(question)

            if not context:
                print(
                    "\nRevCycleIQ: I could not find relevant "
                    "information in the knowledge base.\n"
                )
                continue

            print("Generating answer...\n")

            answer = generate_answer(
                question,
                context,
                conversation_history
            )

            print("RevCycleIQ:", answer)
            print("\n--------------------------------------\n")
            print("\nRetrieved Sources:")

            for source in sources:
                print(f"\n[Source {source['number']}]")
                print(f"File: {source['source']}")
                print(f"Chunk: {source['chunk']}")
                print(f"Distance: {source['distance']}")
                print(f"Content: {source['content']}")

            # Save conversation for follow-up questions
            conversation_history.append({
                "role": "user",
                "content": question
            })

            conversation_history.append({
                "role": "assistant",
                "content": answer
            })

        except Exception as error:

            print("\nSomething went wrong:")
            print(error)
            print("\nPlease try again.\n")


if __name__ == "__main__":
    start_chat()
