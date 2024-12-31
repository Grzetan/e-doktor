from rest_framework.response import Response
from django.http import HttpRequest
from .models import *
from rest_framework.views import APIView
from interactions.models import Interaction, Message
from edoctor.utils import get_object_or_throw
from .serializers import MessageSerializer
from engine.engine import Engine
from engine.definitions import SymptomExtracted, DiseaseRankingItem, EngineOutput
import json


class MessagesView(APIView):
    def get(self, request: HttpRequest, hash: str):
        interaction: Interaction = get_object_or_throw(
            Interaction, "Invalid interaction hash", hash=hash
        )
        messages: list[Message] = (
            Message.objects.filter(interaction=interaction).all().order_by("time")
        )

        obj = json.loads(interaction.session)
        engine_output: EngineOutput = EngineOutput(ranking=None, is_final=False)
        if "symptoms" in obj:
            symptoms = {
                k: SymptomExtracted.from_json(**v) for k, v in obj["symptoms"].items()
            }

            engine: Engine = Engine()
            ranking: list[DiseaseRankingItem] = engine.update_disease_probability(
                symptoms
            )
            finished: bool = engine.finished(symptoms, ranking)
            engine_output: EngineOutput = EngineOutput(
                ranking=ranking, is_final=finished, symptoms=symptoms
            )

        return Response(
            {
                "messages": MessageSerializer(messages, many=True).data,
                "engine_output": engine_output.get_model(),
            }
        )
