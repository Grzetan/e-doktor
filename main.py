from langchain_openai import ChatOpenAI
from typing import List
from langchain.output_parsers import PydanticOutputParser
from langchain_core.prompts import PromptTemplate
from langchain_core.pydantic_v1 import BaseModel, Field, validator
from enum import Enum
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv
import os
from definitions import (
    SymptomDef,
    PropertyDef,
    Symptom,
    Property,
    Disease,
    property_types,
    property_definition_types,
)
import json


def parse_symptoms_definitions(symptoms: dict[str, dict]) -> dict[str, SymptomDef]:
    output: dict[str, SymptomDef] = {}
    for symptom_name, symptom_def in symptoms.items():
        definition: SymptomDef = SymptomDef(name=symptom_name)
        for property_name, property_def in symptom_def["properties"].items():
            property: PropertyDef = property_definition_types[property_def["type"]](
                **property_def, name=property_name
            )
            definition.properties[property_name] = property
        output[symptom_name] = definition

    return output


def parse_diseases(
    diseases: dict[str, dict], definitions: dict[str, SymptomDef]
) -> dict[str, Disease]:
    output: dict[str, Disease] = {}
    for disease_name, disease_def in diseases.items():
        disease: Disease = Disease(name=disease_name)
        for symptom_name, symptom_def in disease_def["symptoms"].items():
            symptom: Symptom = Symptom(name=symptom_name, weight=symptom_def["weight"])
            for property_name, property in symptom_def["properties"].items():
                property_def: PropertyDef = definitions[symptom_name].properties[
                    property_name
                ]
                property_object: Property = property_types[property_def.type](
                    **property, **property_def.model_dump()
                )
                symptom.properties[property_name] = property_object
            disease.symptoms[symptom_name] = symptom
        output[disease_name] = disease

    return output


def parse_db(file: str) -> tuple[dict[str, Disease], dict[str, SymptomDef]]:
    with open(file, "r") as f:
        content = json.loads(f.read())

        parsed_symptoms_definitions: dict[str, SymptomDef] = parse_symptoms_definitions(
            content["symptoms"]
        )
        parsed_diseases: dict[str, Disease] = parse_diseases(
            content["diseases"], parsed_symptoms_definitions
        )

        print(parsed_symptoms_definitions)
        print(parsed_diseases)

        return parsed_diseases, parsed_symptoms_definitions


parse_db("./diseases.json")

# load_dotenv()


# llm: ChatOpenAI = ChatOpenAI(
#     temperature=0,
#     model="gpt-4o-mini",
#     openai_api_key=os.environ.get("OPENAI_API_KEY"),
# )

# template = """
# Jesteś asystenem który spisuje objawy pacjęta do listy, wyciągnij objawy z odpowiedzi użytkownika.
# Objawy które zwrocisz musza zawierać sie w spisie objawów

# Spis objawów:
# {symptoms}

# Odpowiedź użytkownika:
# {query}

# Zwróc tylko i wyłącznie objawy w formie [pierwszy objaw, drugi objaw]
# """

# diseases = {
#     "angina": [Symptom.FEVER, Symptom.SORE_THROAT],
#     "mononukleoza": [Symptom.FEVER, Symptom.RASH, Symptom.SORE_THROAT],
# }

# prompt = PromptTemplate(
#     template=template,
#     input_variables=["query"],
#     partial_variables={"symptoms": ", ".join([item.value for item in Symptom])},
# )

# chain = prompt | llm

# print("Czesc, jestem doktorem online. Podaj prosze swoje objawy a sprobuje ci pomoc")


# """
# Algo for calculating most propable disease

# session = current symptoms with properties
# extract first symptoms from user into session

# while threshold not reached with any disease:

#     for every disease
#         for every symptom
#             symptom_score = 0 if symptom not in session
#                             else weighted avg of all properties where properties not in session = 1, only properties that are wrong = 0
#             symptom_score into weighted_avg for disease

#     for disease in sorted diseases by scores:
#         for symptom in sorted symptoms by weight:
#             if symptom not in session:
#                 ask for symptom and continue on while
#             else:
#                 ask for most weightes property that is not in session.
#                 if there are non or all are in session:
#                     continue on sorted symptoms

# create a disease ranking based on session
# """


# def extract_symptoms(response: str):
#     res: str = chain.invoke({"query": response}).content
#     print("LLM response: ", res)
#     symptoms: list[str] = [
#         item
#         for item in res.replace("[", "").replace("]", "").replace(" ", "").split(",")
#         if item in Symptom._value2member_map_
#     ]
#     print(symptoms, len(symptoms))


# while True:
#     res: str = input()

#     extract_symptoms(res)
