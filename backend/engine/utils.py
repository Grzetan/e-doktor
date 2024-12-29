from .db import DiseaseDB
from .extractor import Extractor
from .session import Session
from .engine import Engine
from .definitions import EngineOutput, DiseaseRankingItem


class EnginePack:
    def __init__(self):
        self.db: DiseaseDB = DiseaseDB()
        self.extractor: Extractor = Extractor(self.db)
        self.engine: Engine = Engine(self.db)

    def process(self, session: Session):
        if not self.extractor.extract(session.response, session):
            print("Couldnt extract")
            return EngineOutput(is_final=False)
        ranking: list[DiseaseRankingItem] = self.engine.update_disease_probability(
            session
        )
        if self.engine.finished(session, ranking):
            ranking.sort(key=lambda x: x.final_score, reverse=True)
            return EngineOutput(ranking=ranking, is_final=True)

        q, symptom_in_q, property_in_q = self.engine.get_question(session, ranking)
        session.last_question.question = q
        session.last_question.symptom = symptom_in_q
        session.last_question.property = property_in_q

        return EngineOutput(is_final=False)

    def get_first_message(self):
        return "Czesc, jakie masz objawy"
