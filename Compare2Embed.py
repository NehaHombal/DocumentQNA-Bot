import os
import numpy as np
from google import genai
from google.genai import types
from dotenv import load_dotenv

load_dotenv()
client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY"),
    http_options=types.HttpOptions(timeout=30000),
)

# 1. Define the functions FIRST
def get_embedding(text: str) -> list[float]:
    response = client.models.embed_content(
        model="gemini-embedding-001",
        contents=text,
        config=types.EmbedContentConfig(output_dimensionality=1536),
    )
    return response.embeddings[0].values

def cosine_similarity(a, b):
    a, b = np.array(a), np.array(b)
    return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))

# 2. THEN call them
e1 = get_embedding("How do I reset my password?")
e2 = get_embedding("I forgot my login password")
e3 = get_embedding("What is the weather today?")

print(f"Dimensions: {len(e1)}")
print(f"First 5 values: {e1[:5]}")
print("Similar meaning:", cosine_similarity(e1, e2))
print("Different meaning:", cosine_similarity(e1, e3))