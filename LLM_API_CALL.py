import os
from google import genai
from dotenv import load_dotenv

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

response = client.models.generate_content(
    model="gemini-3.5-flash",
#     messages = [
#     {
#         "role": "system",
#         "content": "You are a senior Python developer. Be concise."
#     },
#     {
#         "role": "user",
#         "content": "How do I read a JSON file?"
#     }
# ]
contents="Say hi",
)
print(response.text)