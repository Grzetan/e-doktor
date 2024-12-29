from pydantic import BaseModel
from langchain_core.prompts import PromptTemplate
from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.runnables import RunnableSequence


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

    def extract(self, response: str, question: str, llm: BaseChatModel):
        raise NotImplementedError

    @classmethod
    def create_from_definition(
        self, definition: PropertyDef, output: dict
    ) -> BaseProperty | None:
        raise NotImplementedError

    def is_emergency(self):
        raise NotImplementedError


class BoolPropertyExtracted(PropertyExtracted, BaseBoolProperty):
    value: bool | None = None

    def extract(self, response: str, question: str, llm: BaseChatModel):
        prompt: str = """
        Jesteś asystentem który spisuje informacje o objawach użytkownika.
                
        Pytanie:
        {question}

        Odpowiedz:
        {answear}

        Jeśli użytkownik ma to o czym jest pytanie zwróc "YES", jeśli nie ma zwróc "NO".
        Jeśli użytkownik wogóle nie odniósł się do pytania, zwróć "ERROR".
        """
        prompt = PromptTemplate.from_template(prompt)
        chain: RunnableSequence = prompt | llm
        llm_res: str = chain.invoke({"question": question, "answear": response}).content

        if llm_res == "YES":
            self.value = True
        elif llm_res == "NO":
            self.value = False
        else:
            raise ValueError("Invalid response returned by LLM")

    @classmethod
    def create_from_definition(self, definition: BoolPropertyDef, output: dict):
        try:
            value = bool(output["value"])
            return BoolPropertyExtracted(
                name=definition.name,
                type=definition.type,
                value=value,
                emergency_value=definition.emergency_value,
            )
        except:
            return None

    def is_emergency(self):
        if self.emergency_value is None:
            return False

        return self.emergency_value == self.value


class NumberPropertyExtracted(PropertyExtracted, BaseNumberProperty):
    value: float | None = None

    def extract(self, response: str, question: str, llm: BaseChatModel):
        prompt: str = """
        Jesteś asystentem który spisuje informacje o objawach użytkownika.
        
        Pytanie:
        {question}

        Odpowiedz:
        {answear}

        Twoim zadaniem jest zwrócenie TYLKO liczby reprezentującej odpowiedź użytkownika
        Ważne: Twoją odpowiedzą musi byc JEDNA liczba, jeśli użytkowniik poda przedział, wyciągnij średnią
        Jeśli użytkownik wogóle nie odniósł się do pytania, zwróć "ERROR".
        """
        prompt = PromptTemplate.from_template(prompt)
        chain: RunnableSequence = prompt | llm
        llm_res: str = chain.invoke({"question": question, "answear": response}).content
        self.value = float(llm_res)

    @classmethod
    def create_from_definition(self, definition: NumberPropertyDef, output: dict):
        try:
            value = float(output["value"])
            return NumberPropertyExtracted(
                name=definition.name,
                type=definition.type,
                value=value,
                emergency_value=definition.emergency_value,
            )
        except:
            return None

    def is_emergency(self):
        if self.emergency_value is None:
            return False

        return (
            self.emergency_value["min"] >= self.value
            or self.emergency_value["max"] <= self.value
        )


class MultipleSelectPropertyExtracted(PropertyExtracted, BaseMultipleSelectProperty):
    values: list[str] | None = None

    def extract(self, response: str, question: str, llm: BaseChatModel):
        prompt: str = """
        Jesteś asystentem który spisuje informacje o objawach użytkownika.
        
        Pytanie:
        {question}

        Odpowiedz:
        {answear}

        Lista opcji:
        {options}

        Twoim zadaniem jest zwrócenie indeksów TYLKO tych opcji które zgadzają sie z odpowiedzą użytkownika
        oraz sa obecne w liście opcji.
        Wybrane opcje zwróc w takim formacie:
        indeks_opcji_1, indeks_opcji_2

        Jeśli użytkownik wogóle nie odniósł się do pytania, zwróć "ERROR".
        """
        prompt = PromptTemplate.from_template(prompt)
        chain: RunnableSequence = prompt | llm
        options_str = "\n".join([f"{i}. {item}" for i, item in enumerate(self.options)])
        llm_res: str = chain.invoke(
            {"question": question, "answear": response, "options": options_str}
        ).content

        try:
            self.values = []
            for i in llm_res.split(","):
                index = int(i)
                self.values.append(self.options[index])
        except:
            self.values = None
            raise ValueError("Error when parsing LLM output")

    @classmethod
    def create_from_definition(
        self, definition: MultipleSelectPropertyDef, output: dict
    ):
        try:
            values = list(output["values"])
            if len(values) == 0:
                raise ValueError()

            return MultipleSelectPropertyExtracted(
                name=definition.name,
                type=definition.type,
                options=definition.options,
                values=values,
                emergency_value=definition.emergency_value,
            )
        except:
            return None

    def is_emergency(self):
        if self.emergency_value is None:
            return False

        return self.emergency_value in self.values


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

    def calculate_multiplier(self, property: BoolPropertyExtracted) -> float:
        if property.value is None:
            return 0.0

        return float(self.reference_value == property.value)


class NumberPropertyReference(PropertyReference, BaseNumberProperty):
    reference_value: float
    limit_value: float
    min_weight: float = 0.0

    def calculate_multiplier(self, property: NumberPropertyExtracted) -> float:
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

    def calculate_multiplier(self, property: MultipleSelectPropertyExtracted) -> float:
        # TODO implement better way of doimng this
        if property.values is None or len(property.values) == 0:
            return False

        return float(set(property.values).issubset(set(self.reference_values)))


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
            k: property_extraction_types[v["type"]](**v) for k, v in properties.items()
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
    is_final: bool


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

if __name__ == "__main__":
    ref = NumberPropertyReference(
        name="wysokosc",
        type="number",
        weight=1,
        reference_value=38,
        limit_value=36,
        min_weight=0.5,
    )
    ext = NumberPropertyExtracted(name="wysokosc", type="number", value=37)

    print(ref.calculate_multiplier(ext))
