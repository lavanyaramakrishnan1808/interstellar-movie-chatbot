import os
import re
import requests
import chromadb
from bs4 import BeautifulSoup
from dotenv import load_dotenv
from google import genai
from sentence_transformers import SentenceTransformer
from langchain_text_splitters import RecursiveCharacterTextSplitter
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    raise ValueError("Gemini API key not found!")
client = genai.Client(api_key=api_key)
print("Gemini client initialized successfully!")
url = "https://en.wikipedia.org/wiki/Interstellar_(film)"
headers = {
    "User-Agent": "MovieRAGProject/1.0 (educational project)"
}
response = requests.get(url, headers=headers, timeout=30)
response.raise_for_status()
soup = BeautifulSoup(response.text, "html.parser")
content = soup.select_one("#mw-content-text .mw-parser-output")
if content is None:
    raise ValueError("Movie content could not be found!")

for element in content.select(
    "style, script, .navbox, .vertical-navbox, .mw-editsection"
):
    element.decompose()
movie_text = content.get_text(separator="\n", strip=True)
movie_text = re.sub(r'\s+', ' ', movie_text).strip()
movie_text = re.sub(
    r'\[\s*(?:\d+|[a-z])\s*\]',
    '',
    movie_text
)
movie_text = re.sub(r'\s+', ' ', movie_text).strip()
print("Movie text cleaned successfully!")
print("Total characters:", len(movie_text))
text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=1000,
    chunk_overlap=200
)
chunks = text_splitter.split_text(movie_text)
print("Total chunks:", len(chunks))
embedding_model = SentenceTransformer("all-MiniLM-L6-v2")
all_embeddings = embedding_model.encode(chunks)
print("Embeddings generated successfully!")
print("Embedding shape:", all_embeddings.shape)
chroma_client = chromadb.PersistentClient(
    path="./chroma_db"
)
movie_collection = chroma_client.get_or_create_collection(
    name="interstellar_movies"
)
movie_collection.upsert(
    ids=[str(i) for i in range(len(chunks))],
    documents=chunks,
    embeddings=all_embeddings.tolist(),
    metadatas=[
        {
            "chunk_number": i,
            "movie": "Interstellar"
        }
        for i in range(len(chunks))
    ]
)
print("Movie chunks stored successfully!")
print("Total documents stored:", movie_collection.count())
user_question = input(
    "\nAsk me anything about Interstellar: "
)
question_embedding = embedding_model.encode(user_question)
print("Question embedding shape:", question_embedding.shape)
search_results = movie_collection.query(
    query_embeddings=[question_embedding.tolist()],
    n_results=3
)
retrieved_documents = search_results["documents"][0]
for i, document in enumerate(retrieved_documents):
    print(f"\nResult {i + 1}:")
    print(document)
context = "\n\n".join(retrieved_documents)
print("\nCombined Context:")
print(context)
prompt = f"""
You are an assistant that answers questions about the movie Interstellar.
Use only the information provided in the context below.
If the answer is not available in the context, say:
"I could not find this information in the available movie data."
Context:
{context}
Question:
{user_question}
Answer:
"""
response = client.models.generate_content(
    model="gemini-2.5-flash",
    contents=prompt
)
print("\nGemini Answer:")
print(response.text)
