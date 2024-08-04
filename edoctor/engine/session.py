from .definitions import (
    SymptomExtracted,
)
from pydantic import BaseModel


class Question(BaseModel):
    question: str = ""
    symptom: str | None = None
    property: str | None = None


class Session:
    def __init__(self):
        self.symptoms: dict[str, SymptomExtracted] = {}
        self.last_question: Question = Question()
        self.response: str = ""
