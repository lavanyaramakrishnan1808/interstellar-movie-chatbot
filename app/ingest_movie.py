import requests
import re
import chromadb
from bs4 import BeautifulSoup
from langchain_text_splitters import RecursiveCharacterTextSplitter
from sentence_transformers import SentenceTransformer
#  WEB SCRAPING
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
#  TEXT CLEANING
movie_text = re.sub(r'\s+', ' ', movie_text).strip()
movie_text = re.sub(
    r'\[\s*(?:\d+|[a-z])\s*\]',
    '',
    movie_text
)
movie_text = re.sub(r'\s+', ' ', movie_text).strip()
print("Movie text cleaned successfully!")
print("Total characters:", len(movie_text))
#  TEXT CHUNKING
text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=1000,
    chunk_overlap=200
)
chunks = text_splitter.split_text(movie_text)
print("Total chunks:", len(chunks))
#  GENERATE EMBEDDINGS
embedding_model = SentenceTransformer("all-MiniLM-L6-v2")
all_embeddings = embedding_model.encode(chunks)
print("Embeddings generated successfully!")
print("Embedding shape:", all_embeddings.shape)
# STORE DATA IN CHROMADB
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
