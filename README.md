# Internal IT Knowledge Assistant (RAG with FastAPI, ChromaDB, and Ollama)

A private AI assistant that answers IT support questions from approved company documents (SOPs, troubleshooting guides, security policies), and lists the sources for every answer. It runs entirely on your own machine: no cloud services, no API keys, and no company data sent to a public AI provider.

Full walkthrough on Medium: [Build an Internal IT Knowledge Assistant with RAG, FastAPI, and Ollama](https://medium.com/@jlouis26/build-a-rag-api-with-fastapi-d77f49767cb5)

![RAG pipeline diagram](rag_pipeline_diagram.png)

## How it works

1. **Build the knowledge base.** `build_knowledge_base.py` loads every `.txt` file in `knowledge_base/`, splits it into paragraph chunks, embeds them with `nomic-embed-text`, and stores them in ChromaDB, tagging each chunk with its source file.
2. **Answer a question.** `GET /ask` finds the 2 most similar chunks, adds them to the prompt, and has `qwen2.5:0.5b` generate an answer that uses only that context.

## Tech stack

| Component | Tool |
|---|---|
| API | FastAPI + Uvicorn |
| Vector database | ChromaDB (persistent, local) |
| Embeddings | `nomic-embed-text` via Ollama |
| LLM | `qwen2.5:0.5b` via Ollama |
| Language | Python 3.13+ |

## Setup

1. Install [Ollama](https://ollama.com/download) and pull the models:
   ```
   ollama pull nomic-embed-text
   ollama pull qwen2.5:0.5b
   ```
2. Clone the repo and create a virtual environment.

   **Windows (PowerShell)**
   ```powershell
   git clone https://github.com/JohnnyLouisTech/it-knowledge-assistant.git
   cd it-knowledge-assistant
   python -m venv venv
   .\venv\Scripts\activate
   python -m pip install -r requirements.txt
   ```

   **macOS / Linux**
   ```bash
   git clone https://github.com/JohnnyLouisTech/it-knowledge-assistant.git
   cd it-knowledge-assistant
   python3 -m venv venv
   source venv/bin/activate
   python -m pip install -r requirements.txt
   ```

## Run

```
python build_knowledge_base.py
uvicorn main:app --reload
```

Open http://127.0.0.1:8000/docs and try `GET /ask`.

Example questions:
- `How do I fix VPN error 809?`
- `I got a weird email asking for my password. What should I do?`
- `What is the guest Wi-Fi password?` (not in the documents; the assistant should say it can't find it)

## Example response

```json
{
  "question": "How do I fix VPN error 809?",
  "answer": "Switch to a different network or your phone's hotspot, then reconnect...",
  "sources": ["vpn_troubleshooting.txt"],
  "context_used": ["VPN error 809 means the local network is blocking the VPN connection..."]
}
```

## Using your own documents

Add `.txt` files to `knowledge_base/` and re-run `python build_knowledge_base.py`. Separate topics with a blank line, and write each paragraph so it makes sense on its own, because each paragraph becomes one chunk. Re-running is safe: chunks are upserted, and chunks removed from a document are deleted.

The included documents are fictional samples for a made-up company.

## Known limitations

- `qwen2.5:0.5b` is very small and sometimes answers loosely. A 3B+ model (for example `qwen2.5:3b`) is a one-line change in `main.py`.
- Chunking splits on blank lines only, with no size limit or overlap.
- Retrieval always returns 2 chunks, even when neither is relevant.
- **No authentication or access control.** Anyone who can reach the server can query every document. Don't expose it beyond your own machine as-is.

## Roadmap

- [ ] API key authentication on `/ask`
- [ ] Department-level access control using ChromaDB metadata filters
- [ ] Prompt-injection defenses
- [ ] Docker container
