# app/rag.py
import os

from google import genai
from google.genai import types

from app.database import get_connection
from app.embeddings import get_embedding

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

GEN_MODEL = "gemini-3.5-flash-lite"

SYSTEM_PROMPT = """You are a helpful assistant that answers questions based on the provided documents.

RULES:
- Only answer based on the provided context
- If the context doesn't contain the answer, say so
- Be concise but complete
- Mention which document(s) the information came from
- If asked a follow-up question, use the conversation history for context"""


def retrieve_context(query: str, top_k: int = 5, threshold: float = 0.4) -> list[dict]:
    """Find relevant chunks for a query."""
    query_embedding = get_embedding(query, task_type="RETRIEVAL_QUERY")
    conn = get_connection()

    with conn.cursor() as cur:
        cur.execute("""
            SELECT
                c.content,
                d.filename,
                1 - (c.embedding <=> %s::vector) AS similarity
            FROM chunks c
            JOIN documents d ON c.document_id = d.id
            WHERE d.status = 'ready'
              AND 1 - (c.embedding <=> %s::vector) > %s
            ORDER BY c.embedding <=> %s::vector
            LIMIT %s
        """, (query_embedding, query_embedding, threshold, query_embedding, top_k))

        results = [
            {"content": row["content"], "source": row["filename"], "similarity": row["similarity"]}
            for row in cur.fetchall()
        ]

    conn.close()
    return results


def _to_gemini_history(chat_history: list) -> list[types.Content]:
    """Convert OpenAI-style history ({'role': 'assistant', 'content': ...})
    to Gemini Content objects (role 'user' / 'model')."""
    contents = []
    for msg in chat_history:
        role = "model" if msg["role"] == "assistant" else "user"
        contents.append(
            types.Content(role=role, parts=[types.Part.from_text(text=msg["content"])])
        )
    return contents


def generate_answer(query: str, context_chunks: list[dict], chat_history: list = None) -> str:
    """Generate answer using retrieved context."""

    if not context_chunks:
        return "I couldn't find relevant information in the uploaded documents to answer your question."

    # Build context string
    context = "\n\n---\n\n".join([
        f"[Source: {c['source']}]\n{c['content']}"
        for c in context_chunks
    ])

    # Build messages
    contents = []

    # Add chat history for follow-ups
    if chat_history:
        contents.extend(_to_gemini_history(chat_history[-4:]))  # Last 2 exchanges

    # Add current query with context
    contents.append(
        types.Content(
            role="user",
            parts=[types.Part.from_text(text=f"""Based on these documents:

{context}

---

Question: {query}""")],
        )
    )

    response = client.models.generate_content(
        model=GEN_MODEL,
        contents=contents,
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            temperature=0.3,  # Lower = more focused
            max_output_tokens=500
            # 2.5 models "think" by default and thinking tokens count toward
            # max_output_tokens, which can leave an empty/truncated answer.
           
        ),
    )

    return response.text


def ask(query: str, chat_history: list = None) -> dict:
    """Main RAG function: retrieve and generate."""
    # Retrieve
    chunks = retrieve_context(query)

    # Generate
    answer = generate_answer(query, chunks, chat_history)

    # Return with metadata
    return {
        "answer": answer,
        "sources": list(set([c["source"] for c in chunks])),
        "chunks_used": len(chunks)
    }