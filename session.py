from definitions import SymptomExtracted, NumberProperty
from pydantic import BaseModel
from db import DiseaseDB


class DiseaseRankingItem(BaseModel):
    name: str
    final_score: float = 0.0
    test_score: float = 0.0


class Session:
    def __init__(self, db: DiseaseDB):
        self.symptoms: dict[str, SymptomExtracted] = {
            "goraczka": SymptomExtracted(
                name="goraczka",
                properties={
                    "wysokosc": NumberProperty(
                        type="number", name="wysokosc", value=40
                    ),
                },
            ),
            # "wysypka": SymptomExtracted(name="wysypka"),
            # "bol gardla": SymptomExtracted(name="bol gardla"),
        }
        self.disease_ranking: list[DiseaseRankingItem] = [
            DiseaseRankingItem(name=item) for item in db.diseases.keys()
        ]
