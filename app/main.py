from fastapi import FastAPI
from app.routes.movie_routes import router as movie_router
app = FastAPI(
    title="IMDb Movie RAG API",
    description="A movie question-answering API using RAG",
    version="1.0.0"
)
app.include_router(movie_router, prefix="/api", tags=["Movie RAG"])
@app.get("/")
def home():
    return {"message": "IMDb Movie RAG API is running"}
