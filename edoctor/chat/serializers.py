from rest_framework import serializers
from .models import *


class MessageInputSerializer(serializers.Serializer):
    hash = serializers.CharField(min_length=64, max_length=64)
    message = serializers.CharField()
