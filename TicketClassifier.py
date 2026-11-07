import os
import json
import time
from typing import Literal
from pydantic import BaseModel
from google import genai
from google.genai import types
from google.genai.errors import ServerError
from dotenv import load_dotenv

load_dotenv()
client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY"),
    http_options=types.HttpOptions(timeout=30000),
)

class Ticket(BaseModel):
    category: Literal["billing", "technical", "account", "general"]
    priority: Literal["low", "medium", "high", "urgent"]
    summary: str

MODELS = ["gemini-3.5-flash", "gemini-flash-latest"]  # tried in order

def classify_ticket(ticket_text: str) -> dict:
    last_error = None
    for model in MODELS:
        for attempt in range(3):
            try:
                response = client.models.generate_content(
                    model=model,
                    contents=ticket_text,
                    config=types.GenerateContentConfig(
                        system_instruction="Classify support tickets by category, priority, and a short summary.",
                        temperature=0,
                        response_mime_type="application/json",
                        response_schema=Ticket,
                    ),
                )
                return json.loads(response.text)
            except ServerError as e:  # 503 / overloaded
                last_error = e
                time.sleep(2 ** attempt)  # wait 1s, 2s, 4s
    raise last_error

ticket = "My amount in bank always fluctuating"
print(classify_ticket(ticket))