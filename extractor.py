from langchain_openai import ChatOpenAI
from typing import List
from langchain_core.prompts import PromptTemplate
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv
import os
from db import DiseaseDB
from session import Session
from definitions import (
    SymptomExtracted,
    PropertyExtracted,
    PropertyDef,
    property_extraction_types,
)

load_dotenv()


class Extractor:
    def __init__(self, db: DiseaseDB):
        self.db: DiseaseDB = db
        llm: ChatOpenAI = ChatOpenAI(
            temperature=0,
            model="gpt-4o-mini",
            openai_api_key=os.environ.get("OPENAI_API_KEY"),
        )

        template = """
        Jesteś asystenem który spisuje objawy pacjęta do listy, wyciągnij objawy z odpowiedzi użytkownika.
        Objawy które zwrocisz musza zawierać sie w spisie objawów

        Spis objawów:
        {symptoms}

        Odpowiedź użytkownika:
        {query}

        Zwróc tylko i wyłącznie objawy w formie [pierwszy objaw, drugi objaw]
        """

        prompt = PromptTemplate(
            template=template,
            input_variables=["query"],
            partial_variables={
                "symptoms": ", ".join([item for item in self.db.definitions.keys()])
            },
        )

        self.chain = prompt | llm

    def extract_symptoms(self, response: str, session: Session):
        res: str = self.chain.invoke({"query": response}).content
        symptoms: list[str] = [
            item
            for item in res.replace("[", "")
            .replace("]", "")
            .replace(" ", "")
            .split(",")
            if item in self.db.definitions.keys()
        ]
        for s in symptoms:
            if s not in session.symptoms:
                session.symptoms[s] = SymptomExtracted(name=s)

    def extract(
        self,
        response: str,
        symptom_in_q: str | None,
        property_in_q: str | None,
        session: Session,
    ) -> None:
        if symptom_in_q is None:
            self.extract_symptoms(response, session)
            return

        if property_in_q is None:
            # Always add symptom to session, only the flag "present" is depandant on user's answear
            session.symptoms[symptom_in_q] = SymptomExtracted(
                name=symptom_in_q, present=SymptomExtracted.add(response)
            )
            return

        property_def: PropertyDef = self.db.definitions[symptom_in_q].properties[
            property_in_q
        ]
        property: PropertyExtracted = property_extraction_types[property_def.type](
            **property_def.model_dump()
        )
        session.symptoms[symptom_in_q].properties[property_in_q] = property

        if (
            not session.symptoms[symptom_in_q]
            .properties[property_in_q]
            .extract(response)
        ):
            print("Didnt understand sorry")
