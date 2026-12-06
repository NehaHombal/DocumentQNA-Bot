# Document Q&A Bot (RAG)

<img width="1918" height="1078" alt="image" src="https://github.com/user-attachments/assets/f5943224-8576-4d2e-89ff-f7e0f8065e47" />


A chatbot that answers questions from documents you upload. Instead of relying on a model's general knowledge, it finds the most relevant passages in your files and uses them to write the answer, then shows which documents the answer came from.

This technique is called **Retrieval-Augmented Generation (RAG)**.

## Features

- Upload `.txt`, `.md` and `.pdf` files
- Documents are processed in the background, with live status: `processing`, `ready` or `failed`
- Semantic search over document chunks using vector embeddings
- Answers grounded in your documents, with source references
- Follow-up questions using recent chat history
- Simple web UI served by the same FastAPI app
- Automatic retry when the Gemini API returns a rate-limit (429) error

## Tech Stack

| Area | Tools |
|---|---|
| Backend | Python, FastAPI, Uvicorn, Pydantic |
| Database | PostgreSQL with the pgvector extension, psycopg2 |
| AI | Google Gemini API (`gemini-embedding-001` for embeddings, `gemini-3.5-flash-lite` for answers) |
| Documents | pypdf for PDF text extraction |
| Frontend | HTML, CSS, vanilla JavaScript |

## How It Works

**When you upload a file**

1. The text is extracted from the file (PDFs are read with `pypdf`).
2. The text is split into chunks.
3. Each chunk is turned into an embedding (a list of numbers that represents its meaning) using Gemini.
4. Chunks and embeddings are stored in PostgreSQL using pgvector.

**When you ask a question**

1. The question is turned into an embedding.
2. pgvector finds the chunks closest in meaning (cosine distance), above a similarity threshold.
3. The best chunks are sent to Gemini together with your question, with instructions to answer only from that context.
4. The answer is returned with the names of the source documents.

## Project Structure

```text
doc-qa-bot/
├── app/
│   ├── __init__.py
│   ├── main.py           # FastAPI app and API endpoints
│   ├── models.py         # Pydantic models
│   ├── database.py       # Postgres connection and table setup
│   ├── embeddings.py     # Gemini embedding client (with batching and retry)
│   ├── chunker.py        # Document chunking
│   ├── rag.py            # Retrieval and answer generation
│   └── static/
│       └── index.html    # Web UI
├── requirements.txt
└── .env                  # Your API key (not committed)
```

## Setup

### Prerequisites

- Python 3.10 or newer
- PostgreSQL with the [pgvector](https://github.com/pgvector/pgvector) extension available
- A Gemini API key from [Google AI Studio](https://aistudio.google.com/)

### 1. Install dependencies

```bash
python -m pip install fastapi uvicorn python-multipart psycopg2-binary google-genai python-dotenv pypdf
```

Or, if you keep them in `requirements.txt`:

```bash
python -m pip install -r requirements.txt
```

### 2. Create the database

Create an empty PostgreSQL database, then update the connection string in `app/database.py` to match it. The tables (`documents` and `chunks`) and the `vector` extension are created automatically when the app starts.

### 3. Add your API key

Create a `.env` file in the project root:

```
GEMINI_API_KEY=your-key-here
```

Do not wrap the key in quotes, and do not commit this file.

### 4. Run the app

```bash
python -m uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000/ for the web UI, or http://127.0.0.1:8000/docs for the interactive API docs.

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Web UI |
| POST | `/upload` | Upload a document (form field: `file`) |
| GET | `/documents` | List documents and their processing status |
| POST | `/ask` | Ask a question about the uploaded documents |

**Example request to `/ask`:**

```json
{
  "question": "How many days of paid leave do employees get?",
  "chat_history": [
    { "role": "user", "content": "Previous question" },
    { "role": "assistant", "content": "Previous answer" }
  ]
}
```

**Example response:**

```json
{
  "answer": "Employees get 24 days of paid leave per year.",
  "sources": ["sample_handbook.txt"]
}
```

`chat_history` is optional. Send an empty list for the first question. Only the most recent messages are used.

## Configuration Notes

- **Similarity threshold:** `retrieve_context()` in `app/rag.py` ignores chunks below a similarity score. If the bot often says it found nothing relevant, lower the threshold. If it returns unrelated passages, raise it.
- **Embedding size:** embeddings are set to 1536 dimensions, so the `embedding` column is `vector(1536)`. If you change the size, recreate the `chunks` table.
- **Switching models:** the embedding model is set in `app/embeddings.py` and the answer model is set by `GEN_MODEL` in `app/rag.py`. Embeddings from different models are not compatible, so re-upload your documents after changing the embedding model.
- **Free tier limits:** the Gemini free tier has per-minute token limits. Large uploads may take longer because the app waits and retries when it is rate-limited.

## Limitations

- PDFs must contain real text. Scanned (image-only) PDFs are rejected because there is no OCR.
- Chat history is kept in the browser, so refreshing the page starts a new conversation.
- There is no user authentication, so all uploaded documents are visible to everyone using the app.

## Possible Improvements

- Delete documents from the UI
- OCR for scanned PDFs
- Per-user accounts and private document collections
- Streaming answers as they are generated
- Showing the matched passages next to each answer
