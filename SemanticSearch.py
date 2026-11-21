def semantic_search(query: str, limit: int = 5) -> list[dict]:
    # Generate embedding for the query
    query_embedding = embed(query, "RETRIEVAL_QUERY")

    # Find similar documents
    with conn.cursor() as cur:
        cur.execute("""
            SELECT content, 1 - (embedding <=> %s::vector) AS similarity
            FROM documents
            ORDER BY embedding <=> %s::vector
            LIMIT %s
        """, (query_embedding, query_embedding, limit))

        results = []
        for row in cur.fetchall():
            results.append({
                "content": row[0],
                "similarity": round(row[1], 3)
            })
        return results

# Search!
results = semantic_search("I forgot my login credentials")
for r in results:
    print(f"{r['similarity']}: {r['content'][:50]}...")

# Output (scores will differ slightly with Gemini embeddings):
# 0.89: How to reset your password: Go to Settings > Sec...
# 0.75: Changing your email: Navigate to Profile > Edit...
# 0.42: Billing FAQ: We accept Visa, Mastercard, and Pay...