from langchain.tools import BaseTool
from django.core.cache import cache
from pydantic import BaseModel, Field
from enum import StrEnum
from typing import Type, Any
import json
from engine.definitions import SymptomExtracted, PropertyExtracted

from engine.db import DiseaseDB

# from engine.extractor import Extractor
# from engine.session import Session
# from engine.engine import Engine
# from engine.definitions import EngineOutput, DiseaseRankingItem


# def get_diagnosis_tool():
#     cache_key = "tool"
#     instance = cache.get(cache_key)

#     if not instance:
#         instance = DiagnosisTool()
#         cache.set(cache_key, instance, timeout=None)

#     return instance


class Property(BaseModel):
    name: str = Field(description="Name of the property")
    value: Any = Field(description="Value of the property")


class Symptom(BaseModel):
    name: str = Field(description="Name of the symptom")
    properties: list[Property] = Field(description="List of properties of the symptom")
    present: bool = Field(description="Is the symptom present")


class ToolInput(BaseModel):
    filled_data: list[Symptom] = Field(
        description="Filled data with symptoms and their properties. Don't pass an empty array"
    )


class DiagnosisTool(BaseTool):
    name: str = "diagnosis_tool"
    description: str = "use to process the user's response"
    symptoms: dict[str, SymptomExtracted] = {}

    def __init__(self, symptoms: dict[str, SymptomExtracted]):
        super().__init__()
        self.symptoms.update(symptoms)

    def _run(self, filled_data: list[Symptom]) -> str:
        print(filled_data)
        current_symptoms: dict[str, SymptomExtracted] = {}
        for symptom in filled_data:
            current_symptoms[symptom["name"]] = SymptomExtracted(
                name=symptom["name"],
                properties={
                    prop["name"]: PropertyExtracted(
                        name=prop["name"], value=prop["value"]
                    )
                    for prop in symptom["properties"]
                    if prop["value"] is not None
                },
                present=symptom["present"],
            )

        self.symptoms.update(current_symptoms)
        # TODO: implement the logic of the diagnosis

        return "Spytaj sie o wysypke"


class Symptom(StrEnum):
    FEVER = "goraczka"
    RASH = "wysypka"
    SORE_THROAT = "bol gardla"


class ToolInput(BaseModel):
    symptoms: list[Symptom] = Field(description="List of symptoms that the user has")


class SymptomTool(BaseTool):
    name: str = "symptom_tool"
    description: str = "use to process the user's response"
    args_schema: Type[BaseModel] = ToolInput
    db: DiseaseDB = DiseaseDB()

    def _run(self, symptoms: list[Symptom] = []):
        details = []
        for symptom in symptoms:
            definition = self.db.definitions[symptom.value]
            symptom = {"name": symptom.value, "properties": [], "present": "bool"}
            for prop_name, prop in definition.properties.items():
                symptom["properties"].append(prop.get_structure())
            details.append(symptom)
        print(details)

        return f"""Wypełnij poniższego JSONa na podstawie dotychczasowych informacji. 
Zdaży się że nie bedzie informacji na temat jakiegos 'property', wtedy wpisz w pole 'value' null.
Przy polach typu multiple_select też wpisz null (a nie pustą tablice) jeśli nie ma informacji na ten temat
Nie zadawaj dodatkowych pytań użytkownikowi.
JSON:
{json.dumps(details)}

Wypełniony JSON MUSISZ przekazać do narzędzia 'diagnosis_tool' jako argument 'filled_data'"""
