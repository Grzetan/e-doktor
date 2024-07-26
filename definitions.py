from pydantic import BaseModel


class PropertyDef(BaseModel):
    """
    PropertyDef stands for Property definition.
    It's a structure used to parse symptoms and their's properties from db
    """

    name: str
    type: str


class BoolPropertyDef(PropertyDef):
    pass


class NumberPropertyDef(PropertyDef):
    pass


class MultipleSelectPropertyDef(PropertyDef):
    options: list[str]


##############################################


class PropertyExtracted(PropertyDef):
    """
    PropertyExtracted is a structure used in session.
    Each extracted property must have a value which is filled with information from user
    """

    pass


class BoolPropertyExtracted(PropertyExtracted):
    value: bool


class NumberPropertyExtracted(PropertyExtracted):
    value: float


class MultipleSelectPropertyExtracted(PropertyExtracted):
    values: list[str]


#################################################################


class PropertyReference(PropertyDef):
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

    def check_value(self, extracted: PropertyExtracted) -> bool:
        """
        true if value in extacted is valid, false if not
        """
        raise NotImplementedError


class BoolPropertyReference(BoolPropertyDef, PropertyReference):
    reference_value: bool

    def check_value(self, property: BoolPropertyExtracted) -> bool:
        return self.reference_value == property.value


class NumberPropertyReference(NumberPropertyDef, PropertyReference):
    value_min: float = float("-inf")
    value_max: float = float("inf")

    def check_value(self, property: NumberPropertyExtracted) -> bool:
        return property.value < self.value_max and property.value > self.value_min


class MultipleSelectPropertyReference(MultipleSelectPropertyDef, PropertyReference):
    reference_values: list[str]

    def check_value(self, property: MultipleSelectPropertyExtracted) -> bool:
        return set(property.values).issubset(set(self.reference_values))


###################################################


class BaseSymptom(BaseModel):
    name: str


class SymptomDef(BaseSymptom):
    properties: dict[str, PropertyDef] = {}
    question: str


class SymptomReference(BaseSymptom):
    weight: int
    properties: dict[str, PropertyReference] = {}


class SymptomExtracted(BaseSymptom):
    properties: dict[str, PropertyExtracted] = {}


class Disease(BaseModel):
    name: str
    symptoms: dict[str, SymptomReference] = {}


property_def_types: dict[str, PropertyDef] = {
    "bool": BoolPropertyDef,
    "number": NumberPropertyDef,
    "multiple_select": MultipleSelectPropertyDef,
}

property_extraction_types: dict[str, PropertyExtracted] = {
    "bool": BoolPropertyExtracted,
    "number": NumberPropertyExtracted,
    "multiple_select": MultipleSelectPropertyExtracted,
}

property_reference_types: dict[str, PropertyReference] = {
    "bool": BoolPropertyReference,
    "number": NumberPropertyReference,
    "multiple_select": MultipleSelectPropertyReference,
}
