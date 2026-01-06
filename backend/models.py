from typing import List, Optional
from pydantic import BaseModel


class Question(BaseModel):
    question: str
    options: List[str]
    correct_answer: str
    category: Optional[str] = None


class QuizSet(BaseModel):
    filename: str
    name: str
    questions: List[Question]


