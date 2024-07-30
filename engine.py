from db import DiseaseDB
from session import Session
from definitions import SymptomReference, PropertyReference, PropertyExtracted, Disease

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
    N_FINAL_RANKING_ITEMS: int = 5

    def __init__(self, db: DiseaseDB):
        self.db: DiseaseDB = db

    def everything_confirmed(self, disease: Disease, session: Session) -> bool:
        for symptom in disease.symptoms:
            if symptom not in session.symptoms:
                return False

            # If symptom has confirmed absence, dont check properties
            if not session.symptoms[symptom].present:
                continue

            for property in disease.symptoms[symptom].properties:
                if property not in session.symptoms[symptom].properties:
                    return False

        return True

    def finished(self, session: Session) -> bool:
        """
        Return False if any on the top `N_FINAL` diseases have something to yet be confirmed by user
        Return True if some disease reached final_score > PROBABILITY_THRESHOLD
        Return True if no disease reached threshold and there is nothing more to confirm in the top `N_FINAL` diseases
        """

        for i, d in enumerate(session.disease_ranking[0 : self.N_FINAL_RANKING_ITEMS]):
            if d.final_score > self.PROBABILITY_THRESHOLD:
                return True

            if not self.everything_confirmed(self.db.diseases[d.name], session):
                return False

        return True

    def get_question(self, session: Session) -> tuple[str, str | None, str | None]:
        """
        This method calculates the most weighted and not confirmed symptom/property of the first disease in ranking and return a question about it
        Tuple of (1,2,3) is retured where
        1 - question
        2 - symptom name that the question referes to
        3 - property name that the question refers to

        TODO Questions should be asked by LLM, for know we use hardcoded questions
        """

        if session.disease_ranking[0].test_score == 0:
            return "Czesc, podaj swoje objawy", None, None

        for most_probable_disease in session.disease_ranking:
            symptoms = list(
                self.db.diseases[most_probable_disease.name].symptoms.values()
            )
            symptoms.sort(key=lambda x: x.weight, reverse=True)
            for symptom in symptoms:
                # If symptom is not is session, ask about it
                if symptom.name not in session.symptoms:
                    return (
                        self.db.definitions[symptom.name].question,
                        symptom.name,
                        None,
                    )

                # If symptom has confirmed absence, skip to the next
                if not session.symptoms[symptom.name].present:
                    continue

                # Get the most valuable property and ask about it
                properties = [
                    val
                    for val in self.db.diseases[most_probable_disease.name]
                    .symptoms[symptom.name]
                    .properties.values()
                    if val.name not in session.symptoms[symptom.name].properties
                ]
                properties.sort(key=lambda x: x.weight, reverse=True)
                if len(properties) == 0:
                    continue

                picked_property_name: str = properties[0].name
                return (
                    self.db.definitions[symptom.name]
                    .properties[picked_property_name]
                    .question,
                    symptom.name,
                    picked_property_name,
                )

        # Function "finished" should prevent this step to be ever taken
        return "Twojej choroby nie ma w naszej bazie danych, przepraszamy", None, None

    def calculate_symptom_score(
        self, session: Session, symptom: SymptomReference
    ) -> tuple[float, float]:
        """
        This method calculates final_score and test_score for given symptom based on session.
        Details described in "update_disease_probability" comment
        """

        weights_sum: float = 0.0
        test_score_sum: float = 0.0
        final_score_sum: float = 0.0
        for p in symptom.properties:
            weights_sum += symptom.properties[p].weight

            user_property: dict[str, PropertyExtracted] = session.symptoms[
                symptom.name
            ].properties

            if p in user_property:
                multiplier = (
                    1 if symptom.properties[p].check_value(user_property[p]) else 0
                )
                test_score_sum += multiplier * symptom.properties[p].weight
                final_score_sum += multiplier * symptom.properties[p].weight
            else:
                test_score_sum += symptom.properties[p].weight

        # If symptom has no properties, scores will be 1
        if weights_sum == 0:
            return (1, 1)

        # Calculate test and final scores including properties_weights_impact which decides
        # how much of symptom weight is controlled by properties
        test_score_after_impact = (
            1 - symptom.properties_weights_impact
        ) + symptom.properties_weights_impact * (test_score_sum / weights_sum)

        final_score_after_impact = (
            1 - symptom.properties_weights_impact
        ) + symptom.properties_weights_impact * (final_score_sum / weights_sum)

        return test_score_after_impact, final_score_after_impact

    def update_disease_probability(self, session: Session):
        """
        This method calculates the probability of every disease based on extracted symptoms and their's properties

        Each disease has two scores: test_score and final_score.
            - test_score is used for ranking diseases and choosing the next question to user.
              It's different from final_score by treating missing properties in session positivly.

            - final_score is used for final score ranking and for deciding if any disease is probable enough to and the process.
              It's treating missing properties in session nagativly so it will never be higher the test_score

        There is the difference between those scores becouse when interviewing user we have to assume that a symptom has given properties
        in real life, they were just not extracted from user yet.

        For every disease we calculate weighted average by multiplying multiplyer with symptom weight.
        Multiplier = 0 if symptom not in session
        Multiplier = weighted average of symptom's properties
        """
        for d in session.disease_ranking:
            weights_sum: float = 0.0
            test_score_sum: float = 0.0
            final_score_sum: float = 0.0
            for disease_symptom in self.db.diseases[d.name].symptoms.values():
                weights_sum += disease_symptom.weight
                # If symptom not in session or it has confirmed absence, score goes down
                if (
                    disease_symptom.name not in session.symptoms
                    or not session.symptoms[disease_symptom.name].present
                ):
                    continue

                test_score_property, final_score_property = (
                    self.calculate_symptom_score(session, disease_symptom)
                )

                test_score_sum += test_score_property * disease_symptom.weight
                final_score_sum += final_score_property * disease_symptom.weight

            d.test_score = test_score_sum / weights_sum
            d.final_score = final_score_sum / weights_sum

        session.disease_ranking.sort(key=lambda x: x.test_score, reverse=True)
        print(session.disease_ranking)
