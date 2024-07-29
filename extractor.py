from langchain_openai import ChatOpenAI
from typing import List
from langchain_core.prompts import PromptTemplate
from langchain_openai import ChatOpenAI
from langchain_core.output_parsers import JsonOutputParser
from langchain_core.exceptions import OutputParserException
from dotenv import load_dotenv
import os
from db import DiseaseDB
from session import Session
from definitions import (
    SymptomExtracted,
    PropertyExtracted,
    PropertyDef,
    SymptomDef,
    property_extraction_types,
)
import json

load_dotenv()


class Extractor:
    def __init__(self, db: DiseaseDB):
        self.db: DiseaseDB = db
        llm: ChatOpenAI = ChatOpenAI(
            temperature=0,
            model="gpt-4o-mini",
            openai_api_key=os.environ.get("OPENAI_API_KEY"),
        )

        advanced_symptom_template = """
        Jesteś asystenem który spisuje objawy pacjenta oraz jego właściwości do bazy danych, wyciągnij objawy z odpowiedzi użytkownika.
        Każy objaw ma swoje właściwości, jeśli użytkownik wspomniał o którejs z nich, dodaj ją do pola "properties" danego objawu.

        Lista objawów wraz z ich właściwościami:
        {symptoms}

        Odpowiedź użytkownika:
        {query}

        Jeśli o jakimś objawie nie ma mowy w odpowiedzi, nie dodawaj go do swojej odpowiedzi
        Każda właściwość posiada pole "comment" które zawiera opis danej właściwosci.
        Jeśli którejś z właściwosci nie ma w odpowiedzi użytkownika, nie dodawaj jej do swojej odpowiedzi.
        Zwróc objawy i ich właściwosci w takim samym formacie JSON jak powyżej.
        W swojej odpowiedzi pomiń pola "comment" 
        """

        advanced_symptom_prompt = PromptTemplate(
            template=advanced_symptom_template,
            input_variables=["query"],
            partial_variables={
                "symptoms": "\n".join(
                    [f"{i}. {item}" for i, item in enumerate(db.definitions.keys())]
                )
            },
        )

        self.advanced_symptom_chain = advanced_symptom_prompt | llm | JsonOutputParser()

        general_symptom_template = """
        Jesteś asystenem który spisuje objawy pacjęta do listy, wyciągnij objawy z odpowiedzi użytkownika.
        Objawy które zwrocisz musza zawierać sie w spisie objawów

        Spis objawów:
        {symptoms}

        Odpowiedź użytkownika:
        {query}

        Zwróc tylko i wyłącznie objawy w formie [numer pierwszego objawu, numer drugiego objawu]
        """

        general_symptom_prompt = PromptTemplate(
            template=general_symptom_template,
            input_variables=["query"],
            partial_variables={
                "symptoms": "\n".join(
                    [f"{i}. {item}" for i, item in enumerate(db.definitions.keys())]
                )
            },
        )

        self.general_symptom_chain = general_symptom_prompt | llm

    def extract_symptom_with_properties(
        self, response: str, symptoms: list[str], session: Session
    ):
        structures = {}
        for symptom in symptoms:
            name, structure = self.db.definitions[symptom].get_structure()
            structures[name] = structure
            session.symptoms[name] = SymptomExtracted(name=name)

        structures_json = json.dumps(structures, ensure_ascii=False, indent=4)

        try:
            res: str = self.advanced_symptom_chain.invoke(
                {"query": response, "symptoms": structures_json}
            )
            print(res)
            for symptom in res:
                for property in res[symptom]["properties"]:
                    property_def: PropertyDef = self.db.definitions[symptom].properties[
                        property
                    ]
                    session.symptoms[symptom].properties[
                        property
                    ] = property_extraction_types[
                        property_def.type
                    ].create_from_definition(
                        property_def, res[symptom]["properties"][property]
                    )

            print(session.symptoms)
        except Exception as e:
            print(e)
            # TODO Reask or try again to validate

    def extract_symptoms(self, response: str, session: Session):
        res: str = self.general_symptom_chain.invoke({"query": response}).content
        symptoms: list[str] = []
        for item in res.replace("[", "").replace("]", "").split(","):
            try:
                item = int(item)
                keys = list(self.db.definitions.keys())
                if item >= len(keys):
                    print("Skipping due to LLM")
                    continue

                symptom_name = self.db.definitions[keys[item]].name
                if symptom_name in session.symptoms:
                    continue

                symptoms.append(symptom_name)
            except ValueError:
                print("Invalid response from general extractor LLM")
                continue

        self.extract_symptom_with_properties(response, symptoms, session)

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
