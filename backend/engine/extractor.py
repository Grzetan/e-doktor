from langchain_openai import ChatOpenAI
from typing import List
from langchain_core.prompts import PromptTemplate
from langchain_openai import ChatOpenAI
from langchain_core.output_parsers import JsonOutputParser
from langchain_core.exceptions import OutputParserException
from langchain_core.runnables import RunnableLambda
from langchain_core.messages import AIMessage
from dotenv import load_dotenv
import os
from .db import DiseaseDB
from .session import Session
from .definitions import (
    SymptomExtracted,
    PropertyExtracted,
    PropertyDef,
    SymptomDef,
    property_extraction_types,
)
import json
import re
import traceback
from enum import StrEnum

load_dotenv()


class Output(StrEnum):
    EMERGENCY = "Natyczmiast zadzwoń na karetkę!"
    ERROR = "Nie zrozumiałem, czy mógłbyś powtórzyć?"


class Extractor:
    def __init__(self, db: DiseaseDB):
        self.db: DiseaseDB = db

        advanced_symptom_template = """
        Jesteś asystenem który spisuje objawy pacjenta oraz jego właściwości do bazy danych, wyciągnij objawy z odpowiedzi użytkownika.
        Każy objaw ma swoje właściwości, jeśli użytkownik wspomniał o którejs z nich, dodaj ją do pola "properties" danego objawu.

        Lista objawów wraz z ich właściwościami:
        {symptoms}

        Pytanie:
        {question}

        Odpowiedź użytkownika:
        {query}

        Jeśli o jakimś objawie nie ma mowy w odpowiedzi, NIE MOZESZ dodac go do swojej odpowiedzi.
        Każda właściwość posiada pole "comment" które zawiera opis danej właściwosci.
        Jeśli którejś z właściwosci nie ma w odpowiedzi użytkownika, NIE MOZESZ dodac jej do swojej odpowiedzi.
        Zwróc objawy i ich właściwosci w takim samym formacie JSON jak powyżej.
        W swojej odpowiedzi pomiń pola "comment"
        Jeśli odpowiedz użytkownika mowi ze nie ma objawu o którym jest pytanie, odpowiedz JSONem "null"
        """

        self.advanced_symptom_prompt = PromptTemplate(
            template=advanced_symptom_template,
            input_variables=["query"],
            partial_variables={
                "symptoms": "\n".join(
                    [f"{i}. {item}" for i, item in enumerate(db.definitions.keys())]
                )
            },
        )

        general_symptom_template = """
        Jesteś asystenem który spisuje objawy pacjęta do listy, wyciągnij objawy z odpowiedzi użytkownika.
        Objawy które zwrocisz musza zawierać sie w spisie objawów

        Spis objawów:
        {symptoms}

        Odpowiedź użytkownika:
        {query}

        Zwróc tylko i wyłącznie objawy w formie [numer pierwszego objawu, numer drugiego objawu]
        """

        self.general_symptom_prompt = PromptTemplate(
            template=general_symptom_template,
            input_variables=["query"],
            partial_variables={
                "symptoms": "\n".join(
                    [f"{i}. {item}" for i, item in enumerate(db.definitions.keys())]
                )
            },
        )

        self.create_chains()

    def create_chains(self):
        self.llm: ChatOpenAI = ChatOpenAI(
            temperature=0,
            model="gpt-4o-mini",
            openai_api_key=os.environ.get("OPENAI_API_KEY"),
        )
        self.general_symptom_chain = self.general_symptom_prompt | self.llm
        self.advanced_symptom_chain = (
            self.advanced_symptom_prompt
            | self.llm
            | RunnableLambda(self.remove_trailing_commas_from_json)
            | JsonOutputParser()
        )

    def __getstate__(self):
        """
        Delete langhchain objects from being pickled
        """
        d = dict(self.__dict__)
        del d["advanced_symptom_chain"]
        del d["general_symptom_chain"]
        del d["llm"]
        return d

    def __setstate__(self, d: dict):
        """
        Create langhchain objects when loading pickle
        """
        self.__dict__.update(d)
        self.create_chains()

    def remove_trailing_commas_from_json(self, msg: AIMessage):
        new_content: str = re.sub(r",\s*}", "}", msg.content)
        return AIMessage(content=new_content)

    def set_question(self, message: Output, session: Session):
        session.last_question.question = message.value

    def extract_symptom_with_properties(
        self, response: str, symptoms: list[str], question: str, session: Session
    ) -> bool:
        structures = {}
        for symptom in symptoms:
            name, structure = self.db.definitions[symptom].get_structure()
            structures[name] = structure
            session.symptoms[name] = SymptomExtracted(name=name)

        structures_json = json.dumps(structures, ensure_ascii=False, indent=4)

        try:
            res: dict | None = self.advanced_symptom_chain.invoke(
                {"query": response, "symptoms": structures_json, "question": question}
            )

            # Always add symptom to session, only the flag "present" is depandant on user's answea
            for s in symptoms:
                session.symptoms[s] = SymptomExtracted(
                    name=s, present=False if res is None else True
                )

            # If llm failed, return
            if res is None:
                print("LLM failed")
                self.set_question(Output.ERROR, session)
                return False

            for symptom in res:
                for property in res[symptom]["properties"]:
                    property_def: PropertyDef = self.db.definitions[symptom].properties[
                        property
                    ]
                    new_property: PropertyExtracted | None = property_extraction_types[
                        property_def.type
                    ].create_from_definition(
                        property_def, res[symptom]["properties"][property]
                    )

                    if new_property.is_emergency():
                        print(new_property, "emergency")
                        self.set_question(Output.EMERGENCY, session)
                        return False

                    if new_property is None:
                        print(
                            "Invalid structure for",
                            res[symptom]["properties"][property],
                        )
                        continue

                    session.symptoms[symptom].properties[property] = new_property

            return True
        except Exception as e:
            print("Error while extracting symptoms with properties: ")
            print(traceback.format_exc())
            # TODO Reask or try again to validate

    def extract_symptoms(self, response: str, question: str, session: Session):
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

        return self.extract_symptom_with_properties(
            response, symptoms, question, session
        )

    def extract(
        self,
        response: str,
        session: Session,
    ) -> bool:
        # If its the first message
        if session.last_question.symptom is None:
            return self.extract_symptoms(
                response, session.last_question.question, session
            )

        # If the last question was about a symptom, not property
        if session.last_question.property is None:
            return self.extract_symptom_with_properties(
                response,
                [session.last_question.symptom],
                session.last_question.question,
                session,
            )

        # If the last question was about the property
        property_def: PropertyDef = self.db.definitions[
            session.last_question.symptom
        ].properties[session.last_question.property]
        property: PropertyExtracted = property_extraction_types[property_def.type](
            **property_def.model_dump()
        )
        session.symptoms[session.last_question.symptom].properties[
            session.last_question.property
        ] = property

        try:
            session.symptoms[session.last_question.symptom].properties[
                session.last_question.property
            ].extract(
                response,
                self.db.definitions[session.last_question.symptom]
                .properties[session.last_question.property]
                .question,
                self.llm,
            )
            prop = session.symptoms[session.last_question.symptom].properties[
                session.last_question.property
            ]

            if prop.is_emergency():
                print(prop, "emergency")
                self.set_question(Output.EMERGENCY, session)
                return False
            return True
        except Exception as e:
            print("Error while extracting single property")
            print(traceback.format_exc())
