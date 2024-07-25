from db import DiseaseDB
from session import Session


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

    def update_disease_probability(self, session: Session):
        print(session)
