from rest_framework.response import Response
from django.http import HttpRequest
from .models import *
from django.db.models import Q, Prefetch
from django.shortcuts import get_object_or_404
from rest_framework.views import APIView
from rest_framework.exceptions import APIException


class ChatView(APIView):
    def get(self, request: HttpRequest):
        return Response("TEST")

    def post(self, request: HttpRequest):
        return Response("OKOK")
