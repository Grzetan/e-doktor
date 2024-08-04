from definitions import (
    SymptomExtracted,
    NumberPropertyExtracted,
    MultipleSelectPropertyExtracted,
)
from pydantic import BaseModel
from db import DiseaseDB


class Session:
    def __init__(self):
        self.symptoms: dict[str, SymptomExtracted] = {}
