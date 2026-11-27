from pathlib import Path

import chromadb
from chromadb.utils.embedding_functions.ollama_embedding_function import (
    OllamaEmbeddingFunction,
)

DOCS_DIR = Path("knowledge_base")

# Load every .txt document and split each one into chunks by paragraph
ids, documents, metadatas = [], [], []
for doc_path in sorted(DOCS_DIR.glob("*.txt")):
    text = doc_path.read_text(encoding="utf-8")
    chunks = [chunk.strip() for chunk in text.split("\n\n") if chunk.strip()]
    for i, chunk in enumerate(chunks):
        ids.append(f"{doc_path.stem}-{i}")  # e.g. vpn_troubleshooting-0
        documents.append(chunk)
        metadatas.append({"source": doc_path.name, "chunk_index": i})

if not documents:
    raise SystemExit("No documents found. Add .txt files to the knowledge_base folder.")

print(f"Loaded {len(documents)} chunks from {len(set(m['source'] for m in metadatas))} documents")

# Initialize ChromaDB - PersistentClient saves data to disk so it survives restarts
client = chromadb.PersistentClient(path="./chroma_db")

# Connect to Ollama's embedding model to convert text into vectors
ef = OllamaEmbeddingFunction(
    model_name="nomic-embed-text",
    url="http://localhost:11434",  # Ollama's default local address
)

# Create (or reuse) a collection - like a table in a database
collection = client.get_or_create_collection(
    name="it_knowledge_base",
    embedding_function=ef,  # Tells ChromaDB how to convert text to vectors
)

# Upsert = insert new chunks or update existing ones, so re-running is safe
collection.upsert(ids=ids, documents=documents, metadatas=metadatas)

print(f"Knowledge base ready: {collection.count()} chunks in 'it_knowledge_base'")