from app.database import get_connection

conn = get_connection()
with conn.cursor() as cur:
    cur.execute("DROP TABLE IF EXISTS chunks")
    cur.execute("DROP TABLE IF EXISTS documents")
conn.commit()
conn.close()
print("Dropped old tables")