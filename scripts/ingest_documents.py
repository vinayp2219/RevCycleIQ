
from pathlib import Path

import chromadb
from sentence_transformers import SentenceTransformer
from langchain_text_splitters import RecursiveCharacterTextSplitter


# ==========================================
# 1. PROJECT PATHS
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

DOCS_DIR = PROJECT_ROOT / "docs"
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
# 3. INITIALIZE CHROMADB
# ==========================================

client = chromadb.PersistentClient(
    path=str(CHROMA_DIR)
)

collection = client.get_or_create_collection(
    name="revcycleiq_documents",
    metadata={"description": "RevCycleIQ healthcare billing references"}
)


# ==========================================
# 4. CONFIGURE TEXT SPLITTER
# ==========================================

text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=500,
    chunk_overlap=50,
    separators=["\n\n", "\n", ". ", " ", ""]
)


# ==========================================
# 5. READ AND SPLIT DOCUMENTS
# ==========================================

documents = []
metadatas = []
ids = []

document_files = list(DOCS_DIR.glob("*.txt"))

if not document_files:
    raise FileNotFoundError(
        f"No .txt documents found in {DOCS_DIR}"
    )

print(f"\nFound {len(document_files)} documents.")

for file_path in document_files:

    print(f"\nProcessing: {file_path.name}")

    text = file_path.read_text(encoding="utf-8")

    chunks = text_splitter.split_text(text)

    for index, chunk in enumerate(chunks):

        documents.append(chunk)

        metadatas.append({
            "source": file_path.name,
            "chunk_number": index
        })

        ids.append(
            f"{file_path.stem}_{index}"
        )

    print(f"Created {len(chunks)} chunks.")


# ==========================================
# 6. GENERATE EMBEDDINGS
# ==========================================

print("\nGenerating embeddings...")

embeddings = embedding_model.encode(
    documents,
    show_progress_bar=True
).tolist()


# ==========================================
# 7. STORE DOCUMENTS IN CHROMADB
# ==========================================

print("\nStoring documents in ChromaDB...")

collection.upsert(
    ids=ids,
    documents=documents,
    embeddings=embeddings,
    metadatas=metadatas
)


# ==========================================
# 8. VERIFY INGESTION
# ==========================================

stored_count = collection.count()

print("\n" + "=" * 50)
print("DOCUMENT INGESTION COMPLETED")
print("=" * 50)

print("Documents processed:", len(document_files))
print("Total chunks created:", len(documents))
print("Total chunks stored:", stored_count)

print("\nStored document sources:")

for source in sorted(set(
    metadata["source"] for metadata in metadatas
)):
    print("-", source)
