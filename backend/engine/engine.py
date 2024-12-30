from .db import DiseaseDB, get_db
from .definitions import (
    SymptomReference,
    SymptomExtracted,
    PropertyExtracted,
    Disease,
    DiseaseRankingItem,
)
from pydantic import BaseModel


class RankedQuestion(BaseModel):
    symptom: str | None
    property: str | None = None
    normalized_weight: float


class Engine:
    PROBABILITY_THRESHOLD: float = 0.8
    N_FINAL_RANKING_ITEMS: int = 5

    def __init__(self):
        self.db: DiseaseDB = get_db()

    def everything_confirmed(
        self, disease: Disease, symptoms: dict[str, SymptomExtracted]
    ) -> bool:
        for symptom in disease.symptoms:
            if symptom not in symptoms:
                return False

            # If symptom has confirmed absence, dont check properties
            if not symptoms[symptom].present:
                continue

            for property in disease.symptoms[symptom].properties:
                if property not in symptoms[symptom].properties:
                    return False

        return True

    def finished(
        self, symptoms: dict[str, SymptomExtracted], ranking: list[DiseaseRankingItem]
    ) -> bool:
        """
        Return False if any on the top `N_FINAL` diseases have something to yet be confirmed by user
        Return True if some disease reached final_score > PROBABILITY_THRESHOLD
        Return True if no disease reached threshold and there is nothing more to confirm in the top `N_FINAL` diseases
        """

        for i, d in enumerate(ranking[0 : self.N_FINAL_RANKING_ITEMS]):
            if d.final_score > self.PROBABILITY_THRESHOLD:
                return True

            if not self.everything_confirmed(self.db.diseases[d.name], symptoms):
                return False

        return True

    def compare_questions(self, current: RankedQuestion, best: RankedQuestion | None):
        if best is None or best.normalized_weight < current.normalized_weight:
            return current
        else:
            return best

    def get_most_influential_question(
        self,
        current_symptoms: dict[str, SymptomExtracted],
        symptoms: list[SymptomReference],
    ) -> RankedQuestion | None:
        output: RankedQuestion | None = None
        for s in symptoms:
            # If symptom is not is session
            if s.name in current_symptoms:
                # If symptom has confirmed absence, dont include it and it's properties
                if not current_symptoms[s.name].present:
                    continue

                properties_sum_weights: int = sum(
                    [item.weight for item in s.properties.values()]
                )
                for p in s.properties.values():
                    # Skip if property already in session
                    if p.name in current_symptoms[s.name].properties:
                        continue

                    # Calculate how much impact this property has
                    normalized_weight: float = s.properties_weights_impact * (
                        p.weight / float(properties_sum_weights)
                    )
                    current: RankedQuestion = RankedQuestion(
                        symptom=s.name,
                        property=p.name,
                        normalized_weight=normalized_weight,
                    )
                    output = self.compare_questions(current, output)
            else:
                current: RankedQuestion = RankedQuestion(
                    symptom=s.name, normalized_weight=s.weight
                )
                output = self.compare_questions(current, output)

        return output

    def get_question(
        self,
        current_symptoms: dict[str, SymptomExtracted],
        ranking: list[DiseaseRankingItem],
    ) -> tuple[str, str | None, str | None]:
        """
        This method calculates the most weighted and not confirmed symptom/property of the most probable
        diseases in ranking and return a question about it
        Tuple of (1,2,3) is retured where
        1 - question
        2 - symptom name that the question referes to
        3 - property name that the question refers to
        """

        if ranking[0].test_score == 0:
            return "Czesc, podaj swoje objawy", None, None

        for most_probable_disease in ranking:
            symptoms = list(
                self.db.diseases[most_probable_disease.name].symptoms.values()
            )
            most_influential_question: RankedQuestion | None = (
                self.get_most_influential_question(current_symptoms, symptoms)
            )
            if most_influential_question is None:
                continue

            if most_influential_question.property is None:
                return (
                    self.db.definitions[most_influential_question.symptom].question,
                    most_influential_question.symptom,
                    None,
                )

            return (
                self.db.definitions[most_influential_question.symptom]
                .properties[most_influential_question.property]
                .question,
                most_influential_question.symptom,
                most_influential_question.property,
            )

        # Function "finished" should prevent this step to be ever taken
        return "Twojej choroby nie ma w naszej bazie danych, przepraszamy", None, None

    def calculate_symptom_score(
        self, current_symptoms: dict[str, SymptomExtracted], symptom: SymptomReference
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

            user_property: dict[str, PropertyExtracted] = current_symptoms[
                symptom.name
            ].properties

            if p in user_property:
                multiplier = symptom.properties[p].calculate_multiplier(
                    user_property[p]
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

    def ranking_function(self, item: DiseaseRankingItem) -> float:
        """
        Calculate overal score based on test and final scores of given item
        """
        score: float = (item.test_score + item.final_score) / 2.0
        return score

    def update_disease_probability(
        self, symptoms: dict[str, SymptomExtracted]
    ) -> list[DiseaseRankingItem]:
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
        ranking: list[DiseaseRankingItem] = []

        for disease in self.db.diseases.values():
            weights_sum: float = 0.0
            test_score_sum: float = 0.0
            final_score_sum: float = 0.0
            for disease_symptom in disease.symptoms.values():
                weights_sum += disease_symptom.weight
                # If symptom not in session or it has confirmed absence, score goes down
                if (
                    disease_symptom.name not in symptoms
                    or not symptoms[disease_symptom.name].present
                ):
                    continue

                test_score_property, final_score_property = (
                    self.calculate_symptom_score(symptoms, disease_symptom)
                )

                test_score_sum += test_score_property * disease_symptom.weight
                final_score_sum += final_score_property * disease_symptom.weight

            test_score: float = test_score_sum / weights_sum
            final_score: float = final_score_sum / weights_sum
            ranking.append(
                DiseaseRankingItem(
                    name=disease.name, test_score=test_score, final_score=final_score
                )
            )

        ranking.sort(key=self.ranking_function, reverse=True)
        return ranking
