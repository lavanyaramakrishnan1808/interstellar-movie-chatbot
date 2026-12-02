# IMDb Movie RAG API

A beginner-friendly Retrieval-Augmented Generation (RAG) project that
answers questions about the movie **Interstellar** using scraped movie
information, ChromaDB, Gemini, and FastAPI.

> **Current scope:** The knowledge base contains information about
> Interstellar only. Questions about other movies may receive the
> fallback response if the answer is not available in the stored
> Interstellar data.

## Features

-   Scrapes movie information from the Interstellar Wikipedia page.
-   Cleans the scraped text and splits it into smaller chunks.
-   Converts chunks into vector embeddings using Sentence Transformers.
-   Stores the chunks and embeddings in a persistent ChromaDB
    collection.
-   Retrieves relevant chunks when a user asks a question.
-   Uses Gemini to generate an answer based on the retrieved context.
-   Exposes the question-answering pipeline through a FastAPI endpoint.
-   Provides interactive API documentation through Swagger UI.

## Technologies Used

  -----------------------------------------------------------------------
  Technology                          Purpose
  ----------------------------------- -----------------------------------
  Python                              Main programming language

  Requests                            Fetches the webpage

  Beautiful Soup                      Extracts webpage content

  Regular Expressions (`re`)          Cleans extracted text

  LangChain Text Splitters            Splits text into chunks

  Sentence Transformers               Converts text into embeddings

  `all-MiniLM-L6-v2`                  Embedding model

  ChromaDB                            Stores and retrieves chunks and
                                      embeddings

  Gemini (`gemini-2.5-flash`)         Generates answers from retrieved
                                      context

  FastAPI                             Builds the API

  Uvicorn                             Runs the API server

  Pydantic                            Validates incoming request data

  python-dotenv                       Loads the API key from the `.env`
                                      file
  -----------------------------------------------------------------------

## Project Structure

``` text
movie_rag_project/
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── ingest_movie.py
│   ├── rag/
│   │   ├── __init__.py
│   │   └── rag_pipeline.py
│   ├── routes/
│   │   ├── __init__.py
│   │   └── movie_routes.py
│   └── scraper/
│       └── movie_scraper.py
├── chroma_db/
├── .env
├── .gitignore
└── README.md
```

`movie_scraper.py` is the earlier all-in-one reference script. The
current separated workflow uses `ingest_movie.py`, `rag_pipeline.py`,
`movie_routes.py`, and `main.py`.

## Requirements

-   Python
-   A Gemini API key from Google AI Studio
-   A Python virtual environment

## Setup

### 1. Open the project folder

Run all commands from the `movie_rag_project` root folder.

### 2. Create and activate a virtual environment

Linux / Ubuntu / WSL:

``` bash
python3 -m venv venv
source venv/bin/activate
```

If you already have a virtual environment, activate that environment
instead of creating another one.

### 3. Install the required packages

``` bash
python -m pip install requests beautifulsoup4 langchain-text-splitters sentence-transformers chromadb google-genai python-dotenv fastapi "uvicorn[standard]"
```

### 4. Configure the Gemini API key

Create a file named `.env` in the project root and add:

``` text
GEMINI_API_KEY=your_gemini_api_key
```

Replace `your_gemini_api_key` with your own key. Do not share your key
or commit the `.env` file to GitHub.

Make sure `.env` is listed in `.gitignore`.

## Run the Project

### 1. Ingest the movie data

From the project root, run:

``` bash
python app/ingest_movie.py
```

This script scrapes and cleans the movie page, creates chunks, generates
embeddings, and stores the data in the persistent `chroma_db` directory.

The current ingestion run produced 106 chunks, with embedding vectors of
384 dimensions.

### 2. Start the FastAPI server

From the project root, run:

``` bash
uvicorn app.main:app --reload
```

Keep this terminal running while you use the API.

### 3. Open Swagger UI

Open this address in your browser:

``` text
http://127.0.0.1:8000/docs
```

Swagger UI lets you send requests to the API and inspect the responses.

## API Usage

### Ask a movie question

-   **Method:** `POST`
-   **Endpoint:** `/api/ask`

Example request body:

``` json
{
  "question": "Who composed the music for Interstellar?"
}
```

Example response:

``` json
{
  "question": "Who composed the music for Interstellar?",
  "answer": "Hans Zimmer composed the music for Interstellar."
}
```

### Home endpoint

-   **Method:** `GET`
-   **Endpoint:** `/`

This endpoint returns a message confirming that the API is running.

## How the RAG Workflow Works

1.  **Web scraping:** Fetches the Interstellar movie webpage.
2.  **Text cleaning:** Removes unwanted webpage elements and reference
    markers.
3.  **Chunking:** Divides the cleaned text into smaller text sections.
4.  **Embedding:** Converts each chunk into a numerical vector using
    `all-MiniLM-L6-v2`.
5.  **Storage:** Saves the chunks, vectors, and metadata in ChromaDB.
6.  **Question embedding:** Converts the user's question into a vector
    using the same embedding model.
7.  **Retrieval:** ChromaDB finds the three most relevant stored chunks.
8.  **Generation:** Gemini receives the retrieved context and the user's
    question to generate an answer.
9.  **API response:** FastAPI returns the question and answer as JSON.

## Testing Performed

The following two API tests were successful:

  -----------------------------------------------------------------------
  Test                    Question                Observed result
  ----------------------- ----------------------- -----------------------
  Known information       Who composed the music  Gemini answered that
                          for Interstellar?       Hans Zimmer composed
                                                  the music.

  Information outside the What is the budget of   The API returned the
  movie data              Avatar?                 fallback message that
                                                  the information was not
                                                  available in the movie
                                                  data.
  -----------------------------------------------------------------------

These tests demonstrate the expected behaviour for these examples. More
questions should be tested before treating the system as fully reliable.

## Important Notes

-   The current knowledge base is for Interstellar, not a collection of
    all IMDb movies.
-   Run ingestion and Uvicorn commands from the project root so the
    relative `./chroma_db` path points to the intended database.
-   The first run of the embedding model may need to download model
    files.
-   Keep your Gemini API key private.
-   Do not commit `.env`, virtual environment folders, or unnecessary
    database files to a public repository.

## Future Improvements

-   Add more movie sources and movie-specific collections.
-   Improve retrieval quality and evaluate answers with a larger test
    set.
-   Add better error handling and logging.
-   Add automated tests for the API and RAG pipeline.
-   Add a frontend if a graphical user interface is needed.

## Author

Created as a hands-on learning project to understand web scraping,
embeddings, vector databases, RAG, Gemini integration, and FastAPI.
