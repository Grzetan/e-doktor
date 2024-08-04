from db import DiseaseDB
from extractor import Extractor
from session import Session
from engine import Engine
from definitions import DiseaseRankingItem

db: DiseaseDB = DiseaseDB()
extractor: Extractor = Extractor(db)
engine: Engine = Engine(db)
session: Session = Session()

while True:
    ranking: list[DiseaseRankingItem] = engine.update_disease_probability(session)
    print("\n\nCurrent disease ranking: ", ranking)

    if engine.finished(session, ranking):
        break

    q, symptom_in_q, property_in_q = engine.get_question(session, ranking)
    print("Question:", q)

    res: str = input()

    extractor.extract(res, symptom_in_q, property_in_q, q, session)
    print("\nCurrent symptoms:", session.symptoms)


print("\n\nYour final disease ranking:", ranking)
