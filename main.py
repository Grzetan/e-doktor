from db import DiseaseDB
from extractor import Extractor
from session import Session
from engine import Engine

db: DiseaseDB = DiseaseDB()
extractor: Extractor = Extractor(db)
engine: Engine = Engine(db)
session: Session = Session(db)

# extractor.extract(
#     "Boli mnie gardlo, pluje ropą i je czerwone, mam goraczke 38 stopni, wysypka grudkowana nie do zmiesienia",
#     None,
#     None,
#     session,
# )

while not engine.finished(session):
    q, symptom_in_q, property_in_q = engine.get_question(session)
    print("Question:", q)

    res: str = input()

    extractor.extract(res, symptom_in_q, property_in_q, q, session)
    print(session.symptoms)

    engine.update_disease_probability(session)

print("Your disease ranking:", session.disease_ranking)
