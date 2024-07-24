from pydantic import BaseModel


class PropertyDef(BaseModel):
    name: str


class Property(PropertyDef):
    weight: int


class BoolPropertyDef(PropertyDef):
    pass


class BoolProperty(BoolPropertyDef, Property):
    value: bool


class NumberPropertyDef(PropertyDef):
    pass


class NumberProperty(NumberPropertyDef, Property):
    value_min: int
    value_max: int


class MultipleSelectPropertyDef(PropertyDef):
    options: list[str]


class MultipleSelectProperty(MultipleSelectPropertyDef, Property):
    values: list[str]


class SymptomDef(BaseModel):
    name: str
    properties_options: list[PropertyDef] = []


class Symptom(SymptomDef):
    weight: int
    properties: list[Property]


class Disease(BaseModel):
    name: str
    symptoms: list[Symptom] = []


property_types: dict[str, PropertyDef] = {
    "bool": BoolPropertyDef,
    "number": NumberPropertyDef,
    "multiple_select": MultipleSelectPropertyDef,
}
