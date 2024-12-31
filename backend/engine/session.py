from .definitions import (
    SymptomExtracted,
)
from pydantic import BaseModel
import json
from edoctor.agent import Agent, Author
from interactions.models import Interaction, Message


class Question(BaseModel):
    question: str = ""
    symptom: str | None = None
    property: str | None = None


class Session:
    def __init__(self, interaction: Interaction):
        self.symptoms: dict[str, SymptomExtracted] = {}
        self.last_question: Question = Question()
        self.output = ""
        self.load_json(interaction.session)
        self.agent = Agent(self.symptoms)
        self.interaction = interaction

    def to_json(self):
        return json.dumps(
            {
                "symptoms": {k: v.to_json() for k, v in self.symptoms.items()},
                "last_question": self.last_question.model_dump(),
            }
        )

    def load_json(self, data: str):
        obj = json.loads(data)
        if obj == {}:
            return

        self.symptoms = {
            k: SymptomExtracted.from_json(**v) for k, v in obj["symptoms"].items()
        }
        self.last_question = Question(**obj["last_question"])

    def process(self, user_message: str):
        print("Session inittialized with", self.symptoms)
        self.save_message(user_message, Author.USER, self.interaction)
        self.agent.load_memory(
            Message.objects.filter(interaction=self.interaction).all().order_by("time")
        )
        self.output: str = self.agent.call()
        # Agent overwriten the current symptoms so we need to update them
        self.symptoms = self.agent.symptoms
        print("===========")
        print(self.symptoms)
        if self.output != "":
            self.save_message(self.output, Author.CHATBOT, self.interaction)
        self.interaction.session = self.to_json()
        self.interaction.save()

    def get_response(self):
        return {
            "output": self.output,
            "engine_output": self.agent.engine_output.model_dump(),
        }

    def save_message(self, text: str, author: str, interaction: Interaction):
        msg: Message = Message()
        msg.message = text
        msg.interaction = interaction
        msg.author = author
        msg.save()
