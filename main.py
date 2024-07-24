from langchain_openai import ChatOpenAI
from typing import List
from langchain.output_parsers import PydanticOutputParser
from langchain_core.prompts import PromptTemplate
from langchain_core.pydantic_v1 import BaseModel, Field, validator
from enum import Enum
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv
import os

load_dotenv()


class Symptom(str, Enum):
    FEVER = "goraczka"
    SORE_THROAT = "bol gardla"
    RASH = "wysypka"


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

diseases = {
    "angina": [Symptom.FEVER, Symptom.SORE_THROAT],
    "mononukleoza": [Symptom.FEVER, Symptom.RASH, Symptom.SORE_THROAT],
}

prompt = PromptTemplate(
    template=template,
    input_variables=["query"],
    partial_variables={"symptoms": ", ".join([item.value for item in Symptom])},
)

chain = prompt | llm

print("Czesc, jestem doktorem online. Podaj prosze swoje objawy a sprobuje ci pomoc")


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


def extract_symptoms(response: str):
    res: str = chain.invoke({"query": response}).content
    print("LLM response: ", res)
    symptoms: list[str] = [
        item
        for item in res.replace("[", "").replace("]", "").replace(" ", "").split(",")
        if item in Symptom._value2member_map_
    ]
    print(symptoms, len(symptoms))


while True:
    res: str = input()

    extract_symptoms(res)
