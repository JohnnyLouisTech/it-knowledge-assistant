from fastapi import FastAPI, Query
import ollama
import chromadb
from chromadb.utils.embedding_functions.ollama_embedding_function import (
    OllamaEmbeddingFunction,
)

app = FastAPI(title="IT Knowledge Assistant")  # Create the FastAPI application

# Connect to the same ChromaDB collection you built in Step 2
client = chromadb.PersistentClient(path="./chroma_db")
ef = OllamaEmbeddingFunction(
    model_name="nomic-embed-text",
    url="http://localhost:11434",
)

collection = client.get_or_create_collection(
    name="it_knowledge_base",
    embedding_function=ef,
)

@app.get("/ask")  # This creates a GET endpoint at /ask
def ask(question: str = Query(..., min_length=3, max_length=500)):
    # Step 1: RETRIEVE - search ChromaDB for the 2 most relevant chunks
    results = collection.query(
        query_texts=[question],  # ChromaDB converts this to a vector and finds similar chunks
        n_results=2,  # Return the top 2 matches
    )
    chunks = results["documents"][0]
    sources = sorted({m["source"] for m in results["metadatas"][0]})
    context = "\n\n".join(chunks)

    # Step 2: AUGMENT - build a prompt that includes the retrieved context
    augmented_prompt = f"""You are an internal IT support assistant.
Answer the question using only the context below.
If the context doesn't contain the answer, say "I couldn't find that in the IT knowledge base."

Context:
{context}

Question: {question}"""

    # Step 3: GENERATE - send the augmented prompt to the local LLM
    response = ollama.chat(
        model="qwen2.5:0.5b",
        messages=[{"role": "user", "content": augmented_prompt}],
    )

    # Return the answer with its sources so employees can verify it
    return {
        "question": question,
        "answer": response["message"]["content"],
        "sources": sources,
        "context_used": chunks,
    }