# Personal RAG API (FastAPI + Ollama + ChromaDB)

A local Retrieval-Augmented Generation API that answers questions about you from a `profile.txt` file. Runs entirely on your machine: no cloud costs, no API keys.

Companion code for [Build a RAG API with FastAPI](https://medium.com/@jlouis26/build-a-rag-api-with-fastapi-d77f49767cb5).

## Setup

1. Install [Ollama](https://ollama.com/download) and pull the models:
   ```
   ollama pull nomic-embed-text
   ollama pull qwen2.5:0.5b
   ```
2. Create a virtual environment and install dependencies:

   **Windows (PowerShell)**
   ```
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```
   **macOS / Linux**
   ```
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```
3. Write a `profile.txt` about yourself. Separate topics with a blank line; each paragraph becomes one chunk.

## Run

```
python build_knowledge_base.py   # safe to re-run after editing profile.txt
uvicorn main:app --reload
```

Open http://127.0.0.1:8000/docs and try `GET /ask`.

## Response

```json
{
  "question": "What certifications do I have?",
  "answer": "...",
  "context_used": [
    {"text": "...", "distance": 0.21}
  ]
}
```

`distance` is cosine distance: lower means a closer match.

## Known limitations

- `qwen2.5:0.5b` is tiny. Answers improve a lot with a 3B+ model (change `CHAT_MODEL` in `main.py`).
- Chunking splits on blank lines only: no size limit or overlap.
- Always returns the top 2 chunks, even when neither is relevant.
- No authentication, rate limiting, or prompt-injection defenses. Don't expose this to the internet as is. (Covered in part 2.)
