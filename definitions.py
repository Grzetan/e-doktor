from pydantic import BaseModel


class BaseProperty(BaseModel):
    """
    This class has fields which are present in all types of properties
    """

    name: str
    type: str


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
            "comment": "Pole value jest typu bool.",
        }


class NumberPropertyDef(PropertyDef, BaseNumberProperty):
    def get_structure(self):
        return {
            "name": self.name,
            "value": "",
            "comment": "Pole value jest typu number",
        }


class MultipleSelectPropertyDef(PropertyDef, BaseMultipleSelectProperty):
    def get_structure(self):
        return {
            "name": self.name,
            "options": self.options,
            "values": [],
            "comment": "Pole values jest typu array, każdy element musi sie zawierać w options",
        }


##############################################


class PropertyExtracted(BaseProperty):
    """
    PropertyExtracted is a structure used in session.
    Each extracted property must have a value which is filled with information from user
    """

    def extract(self, response: str) -> bool:
        raise NotImplementedError

    @classmethod
    def create_from_definition(self, definition: PropertyDef, output: dict):
        raise NotImplementedError


class BoolPropertyExtracted(PropertyExtracted, BaseBoolProperty):
    value: bool | None = None

    def extract(self, response: str) -> bool:
        self.value = response == "tak"
        return True

    @classmethod
    def create_from_definition(self, definition: BoolPropertyDef, output: dict):
        return BoolPropertyExtracted(
            name=definition.name, type=definition.type, value=output["value"]
        )


class NumberPropertyExtracted(PropertyExtracted, BaseNumberProperty):
    value: float | None = None

    def extract(self, response: str) -> bool:
        try:
            self.value = float(response)
            return True
        except:
            return False

    @classmethod
    def create_from_definition(self, definition: NumberPropertyDef, output: dict):
        return NumberPropertyExtracted(
            name=definition.name, type=definition.type, value=output["value"]
        )


class MultipleSelectPropertyExtracted(PropertyExtracted, BaseMultipleSelectProperty):
    values: list[str] | None = None

    def extract(self, response: str) -> bool:
        self.values = [
            val.strip() for val in response.split(",") if val.strip() in self.options
        ]
        return True

    @classmethod
    def create_from_definition(
        self, definition: MultipleSelectPropertyDef, output: dict
    ):
        return MultipleSelectPropertyExtracted(
            name=definition.name,
            type=definition.type,
            options=definition.options,
            values=output["values"],
        )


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

    def check_value(self, extracted: PropertyExtracted) -> bool:
        """
        true if value in extacted is valid, false if not
        """
        raise NotImplementedError


class BoolPropertyReference(PropertyReference, BaseBoolProperty):
    reference_value: bool

    def check_value(self, property: BoolPropertyExtracted) -> bool:
        if property.value is None:
            return False

        return self.reference_value == property.value


class NumberPropertyReference(PropertyReference, BaseNumberProperty):
    value_min: float = float("-inf")
    value_max: float = float("inf")

    def check_value(self, property: NumberPropertyExtracted) -> bool:
        if property.value is None:
            return False

        return property.value <= self.value_max and property.value >= self.value_min


class MultipleSelectPropertyReference(PropertyReference, BaseMultipleSelectProperty):
    reference_values: list[str]

    def check_value(self, property: MultipleSelectPropertyExtracted) -> bool:
        if property.values is None or len(property.values) == 0:
            return False

        return set(property.values).issubset(set(self.reference_values))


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
    properties: dict[str, PropertyReference] = {}


class SymptomExtracted(BaseSymptom):
    present: bool = True
    properties: dict[str, PropertyExtracted] = {}

    @staticmethod
    def add(response: str) -> bool:
        return response == "tak"


############################################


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
