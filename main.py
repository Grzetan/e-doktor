from db import DiseaseDB
from extractor import Extractor
from session import Session
from engine import Engine

db: DiseaseDB = DiseaseDB()
extractor: Extractor = Extractor(db)
engine: Engine = Engine(db)


session: Session = Session(db)

engine.update_disease_probability(session)


print(session.disease_ranking)

q = engine.get_question(session)
print(q)
# while not engine.finished(session):
#     print(engine.get_question(session))

#     res: str = input()

#     extractor.extract_symptoms(res, session)
#     engine.update_disease_probability(session)
