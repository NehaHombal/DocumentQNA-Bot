import os
import numpy as np
import psycopg2
from google import genai
from google.genai import types

client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
conn = psycopg2.connect(
    host="localhost",
    port=5432,
    dbname="AIengineer",
    user="postgres",
    password= os.environ["PASSWORD"]
)

EMBED_DIM = 1536  # matches the vector(1536) column

class FAQSearch:
    def __init__(self):
        self._ensure_table()

    def _ensure_table(self):
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS faqs (
                    id SERIAL PRIMARY KEY,
                    question TEXT,
                    answer TEXT,
                    embedding vector(1536)
                )
            """)
        conn.commit()

    def add_faq(self, question: str, answer: str):
        embedding = self._get_embedding(question, "RETRIEVAL_DOCUMENT")
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO faqs (question, answer, embedding) VALUES (%s, %s, %s)",
                (question, answer, embedding)
            )
        conn.commit()

    def search(self, query: str, threshold: float = 0.7) -> dict | None:
        query_embedding = self._get_embedding(query, "RETRIEVAL_QUERY")
        with conn.cursor() as cur:
            cur.execute("""
                SELECT question, answer, 1 - (embedding <=> %s::vector) AS similarity
                FROM faqs
                WHERE 1 - (embedding <=> %s::vector) > %s
                ORDER BY embedding <=> %s::vector
                LIMIT 1
            """, (query_embedding, query_embedding, threshold, query_embedding))
            row = cur.fetchone()
            if row:
                return {"question": row[0], "answer": row[1], "similarity": row[2]}
        return None

    def _get_embedding(self, text: str, task_type: str = "RETRIEVAL_DOCUMENT") -> list[float]:
        response = client.models.embed_content(
            model="gemini-embedding-001",
            contents=text,
            config=types.EmbedContentConfig(
                task_type=task_type,
                output_dimensionality=EMBED_DIM,
            ),
        )
        vec = np.array(response.embeddings[0].values)
        vec = vec / np.linalg.norm(vec)  # normalize, needed when dims < 3072
        return vec.tolist()

# Usage
faq = FAQSearch()
faq.add_faq("How do I cancel my subscription?", "Go to Settings > Billing > Cancel")
faq.add_faq("What payment methods do you accept?", "We accept Visa, Mastercard, PayPal")

result = faq.search("I want to stop paying")
if result:
    print(f"Q: {result['question']}")
    print(f"A: {result['answer']}")
    print(f"Confidence: {result['similarity']:.0%}")