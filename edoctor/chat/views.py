from rest_framework.response import Response
from django.http import HttpRequest
from .models import *
from rest_framework.views import APIView
from interactions.models import Interaction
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
        interaction.symptoms = "{}"
        interaction.save()
        return Response({"hash": interaction.hash})

    def post(self, request: HttpRequest):
        serializer: MessageInputSerializer = MessageInputSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        return Response("OKOK")
