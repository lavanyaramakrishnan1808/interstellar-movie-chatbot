import os
from dotenv import load_dotenv
from google import genai
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    raise ValueError("Gemini API key not found!")
client = genai.Client(api_key=api_key)
print("Gemini client initialized successfully!")
response = client.models.generate_content(
    model="gemini-2.5-flash",
    contents="What is Retrieval Augmented Generation (RAG)? Explain in one sentence."
)
print("Gemini Response:")
print(response.text)