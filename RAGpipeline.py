import os

import psycopg2
from google import genai
from google.genai import types

# pip install google-genai psycopg2-binary
client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
conn = psycopg2.connect(
    host="localhost",
    port=5432,
    dbname="AIengineer",
    user="postgres",
    password= os.environ["PASSWORD"]
)

EMBED_MODEL = "gemini-embedding-001"
EMBED_DIM = 1536  # keeps the table schema identical (default output is 3072)
GEN_MODEL = "gemini-2.5-flash"

SYSTEM_PROMPT = """Answer questions based on the provided context.
If the context doesn't contain the answer, say "I don't have information about that."
Be concise and cite which document the info came from."""


class RAGPipeline:
    def __init__(self):
        self._ensure_table()

    def _ensure_table(self):
        with conn.cursor() as cur:
            cur.execute("CREATE EXTENSION IF NOT EXISTS vector")
            cur.execute(f"""
                CREATE TABLE IF NOT EXISTS chunks (
                    id SERIAL PRIMARY KEY,
                    content TEXT,
                    source TEXT,
                    embedding vector({EMBED_DIM})
                )
            """)
        conn.commit()

    def ingest_document(self, content: str, source: str):
        """Chunk and store a document."""
        chunks = self._chunk_text(content)
        for chunk in chunks:
            embedding = self._get_embedding(chunk, task_type="RETRIEVAL_DOCUMENT")
            with conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO chunks (content, source, embedding) VALUES (%s, %s, %s)",
                    (chunk, source, embedding),
                )
        conn.commit()
        print(f"Ingested {len(chunks)} chunks from {source}")

    def query(self, question: str, top_k: int = 3) -> str:
        """RAG query: retrieve context, then generate answer."""

        # 1. Retrieve relevant chunks
        context_chunks = self._retrieve(question, top_k)

        if not context_chunks:
            return "I don't have information about that."

        # 2. Build prompt with context
        context = "\n\n".join([c["content"] for c in context_chunks])
        sources = list(set([c["source"] for c in context_chunks]))

        # 3. Generate answer
        response = client.models.generate_content(
            model=GEN_MODEL,
            contents=f"""Context:
{context}

Question: {question}""",
            config=types.GenerateContentConfig(system_instruction=SYSTEM_PROMPT),
        )

        answer = response.text
        return f"{answer}\n\nSources: {', '.join(sources)}"

    def _retrieve(self, query: str, top_k: int) -> list[dict]:
        """Find most relevant chunks."""
        query_embedding = self._get_embedding(query, task_type="RETRIEVAL_QUERY")
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT content, source, 1 - (embedding <=> %s::vector) AS similarity
                FROM chunks
                WHERE 1 - (embedding <=> %s::vector) > 0.7
                ORDER BY embedding <=> %s::vector
                LIMIT %s
                """,
                (query_embedding, query_embedding, query_embedding, top_k),
            )
            return [
                {"content": r[0], "source": r[1], "similarity": r[2]}
                for r in cur.fetchall()
            ]

    def _chunk_text(self, text: str, size: int = 300, overlap: int = 30) -> list[str]:
        words = text.split()
        chunks = []
        start = 0
        while start < len(words):
            chunk = " ".join(words[start : start + size])
            chunks.append(chunk)
            start += size - overlap
        return chunks

    def _get_embedding(self, text: str, task_type: str) -> list[float]:
        response = client.models.embed_content(
            model=EMBED_MODEL,
            contents=text,
            config=types.EmbedContentConfig(
                task_type=task_type,
                output_dimensionality=EMBED_DIM,
            ),
        )
        return response.embeddings[0].values