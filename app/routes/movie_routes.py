from fastapi import APIRouter
from pydantic import BaseModel, Field
from app.rag.rag_pipeline import ask_movie_question
router = APIRouter()
class QuestionRequest(BaseModel):
    question: str = Field(min_length=1)
@router.post("/ask")
def ask_movie(request: QuestionRequest):

    answer = ask_movie_question(request.question)

    return {
        "question": request.question,
        "answer": answer
    }
