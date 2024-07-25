from pydantic import BaseModel


class PropertyDef(BaseModel):
    name: str
    type: str


class Property(BaseModel):
    weight: int = 0

    def check_value(self, property) -> bool:
        raise NotImplementedError


class BoolPropertyDef(PropertyDef):
    pass


class BoolProperty(BoolPropertyDef, Property):
    value: bool

    def check_value(self, property) -> bool:
        return self.value == property.value


class NumberPropertyDef(PropertyDef):
    pass


class NumberProperty(NumberPropertyDef, Property):
    value_min: float = -1e6
    value_max: float = 1e6
    value: float = None

    def check_value(self, property) -> bool:
        return property.value < self.value_max and property.value > self.value_min


class MultipleSelectPropertyDef(PropertyDef):
    options: list[str]


class MultipleSelectProperty(MultipleSelectPropertyDef, Property):
    values: list[str]

    def check_value(self, property) -> bool:
        return set(property.values).issubset(set(self.values))


class SymptomDef(BaseModel):
    name: str
    properties: dict[str, PropertyDef] = {}


class Symptom(SymptomDef):
    weight: int
    properties: dict[str, Property] = {}


class SymptomExtracted(SymptomDef):
    properties: dict[str, Property] = {}


class Disease(BaseModel):
    name: str
    symptoms: dict[str, Symptom] = {}


property_definition_types: dict[str, PropertyDef] = {
    "bool": BoolPropertyDef,
    "number": NumberPropertyDef,
    "multiple_select": MultipleSelectPropertyDef,
}

property_types: dict[str, Property] = {
    "bool": BoolProperty,
    "number": NumberProperty,
    "multiple_select": MultipleSelectProperty,
}
