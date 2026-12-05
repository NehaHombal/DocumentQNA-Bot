from openai import OpenAI
import os
from dotenv import load_dotenv
from scraper import fetch_website_contents
from IPython.display import Markdown, display

system_prompt = """
You are a snarky assistant that analyzes the contents of a website,
and provides a short, snarky, humorous summary, ignoring text that might be navigation related.
Respond in markdown. Do not wrap the markdown in a code block - respond just with the markdown.
"""

user_prompt_prefix = """
Here are the contents of a website.
Provide a short summary of this website.
If it includes news or announcements, then summarize these too.

"""
def messages_for(website):
    return [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt_prefix + website}
    ]

GEMINI_BASE_URL = "https://generativelanguage.googleapis.com/v1beta/openai/"

google_api_key = os.getenv("GEMINI_API_KEY")


gemini = OpenAI(base_url=GEMINI_BASE_URL, api_key=google_api_key)

def summarize(url):
    website = fetch_website_contents(url)
    response = gemini.chat.completions.create(
            model="gemini-3.1-flash-lite",
            messages = messages_for(website)
        )
    return response.choices[0].message.content

summarize("https://edwarddonner.com")

def display_summary(url):
    summary = summarize(url)
    display(Markdown(summary))

print(display_summary("https://edwarddonner.com"))