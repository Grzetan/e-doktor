from langchain_openai import ChatOpenAI
from typing import List
from langchain.output_parsers import PydanticOutputParser
from langchain_core.prompts import PromptTemplate
from langchain_core.pydantic_v1 import BaseModel, Field, validator
from enum import Enum
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv
import os
from db import DiseaseDB
from extractor import Extractor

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

db: DiseaseDB = DiseaseDB()
extractor: Extractor = Extractor(db)

print("Czesc, jestem doktorem online. Podaj prosze swoje objawy a sprobuje ci pomoc")

while True:
    res: str = input()

    new_symptoms: list[str] = extractor.extract_symptoms(res)
    print(new_symptoms)
