from langchain.tools import BaseTool
from pydantic import BaseModel, Field
from enum import StrEnum
from typing import Type
import json

from engine.definitions import (
    SymptomExtracted,
    PropertyExtracted,
    DiseaseRankingItem,
    EngineOutput,
)
from engine.db import DiseaseDB
from engine.engine import Engine
from typing import List, Union


class Property(BaseModel):
    name: str = Field(description="Name of the property")
    value: str | bool | float | None = Field(
        default=None, description="Value of the property"
    )


class Status(StrEnum):
    PRESENT = "present"
    ABSENT = "absent"
    UNKNOWN = "unknown"


class Symptom(BaseModel):
    name: str = Field(description="Name of the symptom")
    properties: list[Property] = Field(description="List of properties of the symptom")
    status: Status = Field(description="Status of the symptom")


class DiagnosisToolInput(BaseModel):
    filled_data: list[Symptom] = Field(
        description="Filled data with symptoms and their properties. Don't pass an empty array"
    )


class DiagnosisTool(BaseTool):
    name: str = "diagnosis_tool"
    description: str = "use when prompted to do so"
    symptoms: dict[str, SymptomExtracted] = {}
    engine: Engine = Engine()
    output: EngineOutput = EngineOutput(is_final=False)
    return_direct: bool = True
    args_schema: Type[BaseModel] = DiagnosisToolInput

    def __init__(self, symptoms: dict[str, SymptomExtracted]):
        super().__init__()
        self.symptoms.update(symptoms)

    def _to_args_and_kwargs(self, tool_input, tool_call_id):
        for symptom in tool_input["filled_data"]:
            for prop in symptom["properties"]:
                if isinstance(prop["value"], list):
                    prop["value"] = ", ".join(prop["value"])
        return super()._to_args_and_kwargs(tool_input, tool_call_id)

    def _run(self, filled_data: list[Symptom]) -> str:
        current_symptoms: dict[str, SymptomExtracted] = {}
        for symptom in filled_data:
            current_symptoms[symptom.name] = SymptomExtracted(
                name=symptom.name,
                properties={
                    prop.name: PropertyExtracted(name=prop.name, value=prop.value)
                    for prop in symptom.properties
                    if prop.value is not None
                },
                present=symptom.status == Status.PRESENT,
            )

        self.symptoms.update(current_symptoms)

        print("symptoms: ", self.symptoms)
        ranking: list[DiseaseRankingItem] = self.engine.update_disease_probability(
            self.symptoms
        )
        if self.engine.finished(self.symptoms, ranking):
            self.output = EngineOutput(
                ranking=ranking, is_final=True, symptoms=self.symptoms
            )
            return ""

        self.output = EngineOutput(
            ranking=ranking, is_final=False, symptoms=self.symptoms
        )
        q = self.engine.get_question(self.symptoms, ranking)
        return f"{q}"


class Symptom(StrEnum):
    FEVER = "goraczka"
    RASH = "wysypka"
    SORE_THROAT = "bol gardla"
    FATIGUE = "zmeczenie"
    LOSS_OF_TASTE = "utrata smaku"
    LOSS_OF_SMELL = "utrata wechu"
    SHORTNESS_OF_BREATH = "dusznosc"
    COUGH = "kaszel"
    WHEEZING = "sapanie"
    CHEST_TIGHTNESS = "uczucie sciskania w klatce piersiowej"
    HEADACHE = "bol glowy"
    CHILLS = "dreszcze"
    CHEST_PAIN = "bol w klatce piersiowej"
    CONJUNCTIVITIS = "zapalenie spojowek"
    RUNNY_NOSE = "katar"
    KOPLIK_SPOTS = "plamki Koplika"
    OTHER = "inne"


class ToolInput(BaseModel):
    symptoms: list[Symptom] = Field(description="List of symptoms that the user has")


class SymptomTool(BaseTool):
    name: str = "symptom_tool"
    description: str = "use to process the user's response"
    args_schema: Type[BaseModel] = ToolInput
    db: DiseaseDB = DiseaseDB()

    def _to_args_and_kwargs(self, tool_input, tool_call_id):
        print("INPUT", tool_input)
        return super()._to_args_and_kwargs(tool_input, tool_call_id)

    def _run(self, symptoms: list[Symptom] = []):
        print(symptoms)
        details = []
        for symptom in symptoms:
            if symptom == Symptom.OTHER:
                print("Skipping OTHER")
                continue
            definition = self.db.definitions[symptom.value]
            symptom = {
                "name": symptom.value,
                "properties": [],
                "present": "'present' | 'absent' | 'unknown'",
            }
            for prop_name, prop in definition.properties.items():
                symptom["properties"].append(prop.get_structure())
            details.append(symptom)
        print(details)

        return f"""Wypełnij poniższego JSONa na podstawie dotychczasowych informacji. 
Zdaży się że nie bedzie informacji na temat jakiegos 'property', wtedy wpisz w pole 'value' null.
Przy polach typu multiple_select też wpisz null (a nie pustą tablice) jeśli nie ma informacji na ten temat

JSON:
{json.dumps(details)}

Wypełniony JSON MUSISZ przekazać do narzędzia 'diagnosis_tool' jako argument 'filled_data'
WAŻNE: Nie zadawaj dodatkowych pytań użytkownikowi, wypełnij JSON na podstawie dotychczasowych informacji
Każde property ma klucz 'value' który zawsze musisz wypełnić, nawet jeśli nie ma informacji na ten temat"""
