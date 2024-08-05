from .definitions import (
    SymptomExtracted,
)
from pydantic import BaseModel
import json


class Question(BaseModel):
    question: str = ""
    symptom: str | None = None
    property: str | None = None


class Session:
    def __init__(self):
        self.symptoms: dict[str, SymptomExtracted] = {}
        self.last_question: Question = Question()
        self.response: str = ""

    def to_json(self):
        return json.dumps(
            {
                "symptoms": {k: v.to_json() for k, v in self.symptoms.items()},
                "last_question": self.last_question.model_dump(),
            }
        )

    def load_json(self, data: str):
        obj = json.loads(data)
        self.symptoms = {
            k: SymptomExtracted.from_json(**v) for k, v in obj["symptoms"].items()
        }
        self.last_question = Question(**obj["last_question"])
