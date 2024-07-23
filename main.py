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
{diseases}

Odpowiedź użytkownika:
{query}

Zwróc tylko i wyłącznie objawy w formie [pierwszy objaw, drugi objaw]
"""

prompt = PromptTemplate(
    template=template,
    input_variables=["query"],
    partial_variables={"diseases": ", ".join([item.value for item in Symptom])},
)

chain = prompt | llm

print("Czesc, jestem doktorem online. Podaj prosze swoje objawy a sprobuje ci pomoc")

while True:
    res: str = input()

    print(chain.invoke({"query": res}))
