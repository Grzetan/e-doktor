from .definitions import (
    SymptomDef,
    PropertyDef,
    SymptomReference,
    PropertyReference,
    Disease,
    property_reference_types,
    property_def_types,
)
import json
from django.core.cache import cache


def get_db():
    cache_key = "db"
    instance = cache.get(cache_key)

    if not instance:
        instance = DiseaseDB()
        cache.set(cache_key, instance, timeout=None)

    return instance


class DiseaseDB:
    def __init__(self, file: str = "./database/small_db.json"):
        with open(file, "r") as f:
            content = json.loads(f.read())

            self.__definitions: dict[str, SymptomDef] = self.parse_symptoms_definitions(
                content["symptoms"]
            )
            self.__diseases: dict[str, Disease] = self.parse_diseases(
                content["diseases"]
            )

    @property
    def definitions(self):
        return self.__definitions

    @property
    def diseases(self):
        return self.__diseases

    def parse_symptoms_definitions(
        self, symptoms: dict[str, dict]
    ) -> dict[str, SymptomDef]:
        output: dict[str, SymptomDef] = {}
        for symptom_name, symptom_def in symptoms.items():
            definition: SymptomDef = SymptomDef(
                name=symptom_name, question=symptom_def["question"]
            )
            for property_name, property_def in symptom_def["properties"].items():
                property: PropertyDef = property_def_types[property_def["type"]](
                    **property_def, name=property_name
                )
                definition.properties[property_name] = property
            output[symptom_name] = definition

        return output

    def parse_diseases(self, diseases: dict[str, dict]) -> dict[str, Disease]:
        output: dict[str, Disease] = {}
        for disease_name, disease_def in diseases.items():
            disease: Disease = Disease(name=disease_name)
            for symptom_name, symptom_def in disease_def["symptoms"].items():
                symptom: SymptomReference = SymptomReference(
                    name=symptom_name,
                    weight=symptom_def["weight"],
                    properties_weights_impact=symptom_def["properties_weights_impact"],
                )
                for property_name, property in symptom_def["properties"].items():
                    property_def: PropertyDef = self.__definitions[
                        symptom_name
                    ].properties[property_name]
                    property_object: PropertyReference = property_reference_types[
                        property_def.type
                    ](**property, **property_def.model_dump())
                    symptom.properties[property_name] = property_object
                disease.symptoms[symptom_name] = symptom
            output[disease_name] = disease

        return output
