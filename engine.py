from db import DiseaseDB
from session import Session
from definitions import Symptom

"""
Algo for calculating most propable disease

session = current symptoms with properties
extract first symptoms from user into session

while threshold not reached with any disease:

    for every disease
        for every symptom
            symptom_score = 0 if symptom not in session
                            else weighted avg of all properties where properties not in session = 1, only properties that are wrong = 0
            symptom_score into weighted_avg for disease

    for disease in sorted diseases by scores:
        for symptom in sorted symptoms by weight:
            if symptom not in session:
                ask for symptom and continue on while
            else:
                ask for most weightes property that is not in session.
                if there are non or all are in session:
                    continue on sorted symptoms

create a disease ranking based on session
"""


class Engine:
    PROBABILITY_THRESHOLD: float = 0.8

    def __init__(self, db: DiseaseDB):
        self.db: DiseaseDB = db

    def finished(self, session: Session) -> bool:
        return session.disease_ranking[0].probability > self.PROBABILITY_THRESHOLD

    def get_question(self, session: Session) -> str:
        if session.disease_ranking[0].probability == 0:
            return "Czesc, podaj swoje objawy"

        return "TEST"

    def calculate_symptom_score(self, session: Session, symptom: Symptom):
        pass

    def update_disease_probability(self, session: Session):
        for d in session.disease_ranking:
            weights_sum: float = 0.0
            symptoms_sum: float = 0.0
            for disease_symptom in self.db.diseases[d.name].symptoms.values():
                weights_sum += disease_symptom.weight
                # If user doesn't have this symptom, score of disease drops down
                if disease_symptom.name not in session.symptoms:
                    continue

                symptom_score: float = self.calculate_symptom_score(
                    session, disease_symptom
                )
                symptoms_sum += symptom_score * disease_symptom.weight

            d.probability = symptoms_sum / weights_sum
            print(d)
