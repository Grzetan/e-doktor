from db import DiseaseDB
from session import Session
from definitions import Symptom, Property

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

        # TODO for [0] disease in ranking, sort symptoms by weight and loop. If symptom not in session,
        # ask about it. If all symptoms in session, do the same with properties.
        return "TEST"

    def calculate_symptom_score(
        self, session: Session, symptom: Symptom
    ) -> tuple[float, float]:
        weights_sum: float = 0.0
        test_score_sum: float = 0.0
        final_score_sum: float = 0.0
        for p in symptom.properties:
            weights_sum += symptom.properties[p].weight

            user_property: dict[str, Property] = session.symptoms[
                symptom.name
            ].properties
            # If property not defined, classify it as positive to then ask about it
            if p in user_property:
                multiplier = (
                    1 if symptom.properties[p].check_value(user_property[p]) else 0
                )
                test_score_sum += multiplier * symptom.properties[p].weight
                final_score_sum += multiplier * symptom.properties[p].weight
            else:
                test_score_sum += symptom.properties[p].weight

        return (test_score_sum / weights_sum, final_score_sum / weights_sum)

    def update_disease_probability(self, session: Session):
        # TODO Each disease should have 2 scores, diagnose_score and final score. Everything is done
        # using diagnose score but we break out of the main loop only with final score and final ranking
        # is done using final score
        for d in session.disease_ranking:
            print("Calculating", d.name, "\n=================")
            weights_sum: float = 0.0
            test_score_sum: float = 0.0
            final_score_sum: float = 0.0
            for disease_symptom in self.db.diseases[d.name].symptoms.values():
                weights_sum += disease_symptom.weight
                # If user doesn't have this symptom, score of disease drops down
                if disease_symptom.name not in session.symptoms:
                    continue

                print("Calculating", disease_symptom.name)
                test_score_property, final_score_property = (
                    self.calculate_symptom_score(session, disease_symptom)
                )

                test_score_sum += test_score_property * disease_symptom.weight
                final_score_sum += final_score_property * disease_symptom.weight

            d.test_score = test_score_sum / weights_sum
            d.final_score = final_score_sum / weights_sum
            # print(test_score_property, final_score_property, weights_sum)
            print("\n\n\n")

        session.disease_ranking.sort(key=lambda x: x.test_score, reverse=True)
