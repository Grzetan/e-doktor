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


class DiseaseDB:
    def __init__(self, file: str = "./diseases.json"):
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
            definition: SymptomDef = SymptomDef(name=symptom_name)
            for property_name, property_def in symptom_def["properties"].items():
                property: PropertyDef = property_definition_types[property_def["type"]](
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
                symptom: Symptom = Symptom(
                    name=symptom_name, weight=symptom_def["weight"]
                )
                for property_name, property in symptom_def["properties"].items():
                    property_def: PropertyDef = self.__definitions[
                        symptom_name
                    ].properties[property_name]
                    property_object: Property = property_types[property_def.type](
                        **property, **property_def.model_dump()
                    )
                    symptom.properties[property_name] = property_object
                disease.symptoms[symptom_name] = symptom
            output[disease_name] = disease

        return output
