from definitions import SymptomExtracted
from pydantic import BaseModel
from db import DiseaseDB


class DiseaseRankingItem(BaseModel):
    name: str
    probability: float


class Session:
    def __init__(self, db: DiseaseDB):
        self.symptoms: dict[str, SymptomExtracted] = {}
        self.disease_ranking: list[DiseaseRankingItem] = [
            DiseaseRankingItem(name=item, probability=0) for item in db.diseases.keys()
        ]
