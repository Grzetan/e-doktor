from pydantic import BaseModel
from langchain_core.prompts import PromptTemplate
from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.runnables import RunnableSequence
from typing import Any

N_FINAL_RANKING_ITEMS: int = 5


class BaseProperty(BaseModel):
    """
    This class has fields which are present in all types of properties
    """

    name: str
    type: str
    emergency_value: dict | bool | str | None = None


class BaseBoolProperty(BaseProperty):
    pass


class BaseNumberProperty(BaseProperty):
    pass


class BaseMultipleSelectProperty(BaseProperty):
    options: list[str]


########################################################


class PropertyDef(BaseProperty):
    """
    PropertyDef stands for Property definition.
    It's a structure used to parse symptoms and their's properties from db
    """

    question: str

    def get_structure(self):
        """
        Structure that is passed to LLM as it know in what format to return extracted property
        """
        raise NotImplementedError


class BoolPropertyDef(PropertyDef, BaseBoolProperty):
    def get_structure(self):
        return {
            "name": self.name,
            "value": "true / false",
        }


class NumberPropertyDef(PropertyDef, BaseNumberProperty):
    def get_structure(self):
        return {
            "name": self.name,
            "value": "type: number",
        }


class MultipleSelectPropertyDef(PropertyDef, BaseMultipleSelectProperty):
    def get_structure(self):
        return {
            "name": self.name,
            "options": self.options,
            "value": "type: array with elements from options",
        }


##############################################


class PropertyExtracted(BaseModel):
    """
    PropertyExtracted is a structure used in session.
    Each extracted property must have a value which is filled with information from user
    """

    name: str
    value: Any


#################################################################


class PropertyReference(BaseProperty):
    """
    PropertyReference is used when parsing symptoms of a given disease
    Each PropertyReference must have a reference value or range of values
    which is observed for a particualar property of symptom.

    Each PropertyReference must also have a weight which is used when calculating
    scores for disease

    Each PropertyReference must also implement check_value method which checks if
    PropertyExtracted is valid for reference values.
    """

    weight: int = 0

    def calculate_multiplier(self, extracted: PropertyExtracted) -> float:
        """
        Calculated mutiplier based on extracted value
        """
        raise NotImplementedError


class BoolPropertyReference(PropertyReference, BaseBoolProperty):
    reference_value: bool

    def calculate_multiplier(self, property: PropertyExtracted) -> float:
        if property.value is None:
            return 0.0

        return float(self.reference_value == property.value)


class NumberPropertyReference(PropertyReference, BaseNumberProperty):
    reference_value: float
    limit_value: float
    min_weight: float = 0.0

    def calculate_multiplier(self, property: PropertyExtracted) -> float:
        """
        flip checks in which way the graph is directed and flips the < or > sign to avoid double ifs
        """
        if property.value is None:
            return 0.0

        flip: float = 1.0 if self.reference_value > self.limit_value else -1.0
        flipped_value: float = property.value * flip
        flipped_reference_value: float = self.reference_value * flip
        flipped_limit_value: float = self.limit_value * flip

        # If value is on the flat part of the graph, return max weight
        if flipped_value >= flipped_reference_value:
            return 1.0

        # If value doesnt qualify, return min weight
        if flipped_value < flipped_limit_value:
            return 0.0

        # Calculate the ratio between value and reference & limit value and adjust it to min weight
        return (flipped_value - flipped_limit_value) / (
            flipped_reference_value - flipped_limit_value
        ) * (1 - self.min_weight) + self.min_weight


class MultipleSelectPropertyReference(PropertyReference, BaseMultipleSelectProperty):
    reference_values: list[str]

    def calculate_multiplier(self, property: PropertyExtracted) -> float:
        # TODO implement better way of doimng this
        if property.value is None or len(property.value) == 0:
            return 0.0

        val = property.value
        if type(val) == str:  # Sometimes LLMs return single value
            val = [val]

        return float(set(val).issubset(set(self.reference_values)))


###################################################


class BaseSymptom(BaseModel):
    name: str


class SymptomDef(BaseSymptom):
    properties: dict[str, PropertyDef] = {}
    question: str

    def get_structure(self) -> tuple[str, dict]:
        return (
            self.name,
            {
                "name": self.name,
                "properties": {
                    item.get_structure()["name"]: item.get_structure()
                    for item in self.properties.values()
                },
            },
        )


class SymptomReference(BaseSymptom):
    weight: int
    properties_weights_impact: float
    properties: dict[str, PropertyReference] = {}


class SymptomExtracted(BaseSymptom):
    present: bool = True
    properties: dict[str, PropertyExtracted] = {}

    @staticmethod
    def add(response: str) -> bool:
        return response == "tak"

    def to_json(self):
        return {
            "name": self.name,
            "present": self.present,
            "properties": {k: v.model_dump() for k, v in self.properties.items()},
        }

    @classmethod
    def from_json(self, present: bool, properties: dict, name: str):
        instance: SymptomExtracted = SymptomExtracted(name=name, present=present)
        instance.properties = {
            k: PropertyExtracted(name=v["name"], value=v["value"])
            for k, v in properties.items()
        }
        return instance


############################################


class Disease(BaseModel):
    name: str
    symptoms: dict[str, SymptomReference] = {}


class DiseaseRankingItem(BaseModel):
    name: str
    final_score: float = 0.0
    test_score: float = 0.0


#######################################333


class EngineOutput(BaseModel):
    ranking: list[DiseaseRankingItem] | None = None
    symptoms: dict[str, SymptomExtracted] = {}
    is_final: bool

    def get_model(self):
        output = self.model_dump()
        if output["ranking"] is not None:
            output["ranking"].sort(key=lambda x: x["final_score"], reverse=True)
            output["ranking"] = output["ranking"][:N_FINAL_RANKING_ITEMS]

        output["symptoms"] = [
            {
                "name": k,
                "properties": [
                    {"name": prop["name"], "value": prop["value"]}
                    for prop in v["properties"].values()
                ],
            }
            for k, v in output["symptoms"].items()
            if v["present"]
        ]

        return output


property_def_types: dict[str, PropertyDef] = {
    "bool": BoolPropertyDef,
    "number": NumberPropertyDef,
    "multiple_select": MultipleSelectPropertyDef,
}

property_reference_types: dict[str, PropertyReference] = {
    "bool": BoolPropertyReference,
    "number": NumberPropertyReference,
    "multiple_select": MultipleSelectPropertyReference,
}
