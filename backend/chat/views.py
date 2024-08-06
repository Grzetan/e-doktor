from rest_framework.response import Response
from django.http import HttpRequest
from .models import *
from rest_framework.views import APIView
from interactions.models import Interaction, Message
from edoctor.utils import get_engine, get_object_or_throw
from engine.utils import EnginePack, EngineOutput
from engine.session import Session
from .serializers import *
import string
import random
import datetime


def generate_random_string(length):
    letters = string.ascii_letters
    random_string = "".join(random.choice(letters) for i in range(length))
    return random_string


class ChatView(APIView):
    def get(self, request: HttpRequest):
        """
        Endpoint used for creating new interactions.
        Return unique interaction hash
        """
        interaction: Interaction = Interaction()
        interaction.hash = generate_random_string(64)
        interaction.start_time = datetime.datetime.now()
        interaction.session = "{}"
        interaction.save()

        engine: EnginePack = get_engine()
        return Response(
            {"hash": interaction.hash, "question": engine.get_first_message()}
        )

    def post(self, request: HttpRequest):
        serializer: MessageInputSerializer = MessageInputSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        interaction: Interaction = get_object_or_throw(
            Interaction, "Invalid interaction hash", hash=serializer.data["hash"]
        )

        engine: EnginePack = get_engine()
        session: Session = Session()
        if interaction.session != "{}":
            session.load_json(interaction.session)
        session.response = serializer.data["message"]

        output: EngineOutput = engine.process(session)

        interaction.session = session.to_json()
        interaction.save()

        # Save new message
        self.save_message(serializer.data["message"], "USER", interaction)
        self.save_message(session.last_question.question, "AI", interaction)

        response: dict = output.model_dump()
        response["question"] = session.last_question.question
        return Response(response)

    def save_message(self, text: str, author: str, interaction: Interaction):
        msg: Message = Message()
        msg.message = text
        msg.interaction = interaction
        msg.author = author
        msg.save()
