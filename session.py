from definitions import (
    SymptomExtracted,
    NumberPropertyExtracted,
    MultipleSelectPropertyExtracted,
)
from pydantic import BaseModel
from db import DiseaseDB


class DiseaseRankingItem(BaseModel):
    name: str
    final_score: float = 0.0
    test_score: float = 0.0


class Session:
    def __init__(self, db: DiseaseDB):
        self.symptoms: dict[str, SymptomExtracted] = {}
        self.disease_ranking: list[DiseaseRankingItem] = [
            DiseaseRankingItem(name=item) for item in db.diseases.keys()
        ]
