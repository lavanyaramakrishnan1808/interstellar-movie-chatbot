import os
import chromadb
from dotenv import load_dotenv
from google import genai
from sentence_transformers import SentenceTransformer
#  LOAD GEMINI API KEY
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    raise ValueError("Gemini API key not found!")
client = genai.Client(api_key=api_key)
# LOAD EMBEDDING MODEL
embedding_model = SentenceTransformer("all-MiniLM-L6-v2")
#  CONNECT TO CHROMADB
chroma_client = chromadb.PersistentClient(
    path="./chroma_db"
)
movie_collection = chroma_client.get_collection(
    name="interstellar_movies"
)
#  CREATE RAG FUNCTION
def ask_movie_question(user_question):

    # Convert user question into an embedding
    question_embedding = embedding_model.encode(user_question)

    # Retrieve the 3 most relevant chunks
    search_results = movie_collection.query(
        query_embeddings=[question_embedding.tolist()],
        n_results=3
    )

    # Get retrieved documents
    retrieved_documents = search_results["documents"][0]

    if not retrieved_documents:
        return "I could not find relevant information in the movie database."

    # Combine retrieved documents into context
    context = "\n\n".join(retrieved_documents)

    # Prepare prompt for Gemini
    prompt = f"""
    You are an assistant that answers questions about Interstellar.

    Use only the information provided in the context below.

    If the answer is not available in the context, say:
    "I could not find this information in the available movie data."

    Context:
    {context}

    Question:
    {user_question}

    Answer:
    """

    # Send question and context to Gemini
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt
    )

    return response.text
#  TEST THE RAG PIPELINE
if __name__ == "__main__":

    question = input("Ask me anything about Interstellar: ")

    answer = ask_movie_question(question)

    print("\nGemini Answer:")
    print(answer)
