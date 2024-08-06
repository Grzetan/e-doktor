from rest_framework.response import Response
from django.http import HttpRequest
from .models import *
from rest_framework.views import APIView
from interactions.models import Interaction, Message
from edoctor.utils import get_object_or_throw
from .serializers import MessageSerializer


class MessagesView(APIView):
    def get(self, request: HttpRequest, hash: str):
        interaction: Interaction = get_object_or_throw(
            Interaction, "Invalid interaction hash", hash=hash
        )
        messages: list[Message] = (
            Message.objects.filter(interaction=interaction).all().order_by("time")
        )
        return Response(MessageSerializer(messages, many=True).data)
