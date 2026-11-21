import os
import numpy as np
import psycopg2
from google import genai
from google.genai import types
from pgvector.psycopg2 import register_vector

client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
conn = psycopg2.connect(os.environ.get(
    "DATABASE_URL"
))
register_vector(conn)  # lets psycopg2 send numpy arrays as pgvector values

EMBED_DIM = 1536  # match your existing vector(1536) column

def embed(text: str, task_type: str = "RETRIEVAL_DOCUMENT") -> np.ndarray:
    response = client.models.embed_content(
        model="gemini-embedding-001",
        contents=text,
        config=types.EmbedContentConfig(
            task_type=task_type,
            output_dimensionality=EMBED_DIM,
        ),
    )
    vec = np.array(response.embeddings[0].values)
    return vec / np.linalg.norm(vec)  # normalize, needed when dims < 3072

def store_document(content: str):
    embedding = embed(content, "RETRIEVAL_DOCUMENT")
    with conn.cursor() as cur:
        cur.execute(
            "INSERT INTO documents (content, embedding) VALUES (%s, %s)",
            (content, embedding),
        )
    conn.commit()

def search(query: str, k: int = 3):
    q = embed(query, "RETRIEVAL_QUERY")
    with conn.cursor() as cur:
        cur.execute(
            "SELECT content FROM documents ORDER BY embedding <=> %s LIMIT %s",
            (q, k),
        )
        return [row[0] for row in cur.fetchall()]

store_document("How to reset your password: Go to Settings > Security > Reset Password")
store_document("Changing your email: Navigate to Profile > Edit > Email Address")
store_document("Billing FAQ: We accept Visa, Mastercard, and PayPal")

print(search("I forgot my password"))