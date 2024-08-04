from django.db import models
from django.utils.timezone import now


class Interaction(models.Model):
    id = models.AutoField(primary_key=True)
    start_time = models.DateTimeField(null=False)
    end_time = models.DateTimeField(null=True)
    hash = models.CharField(max_length=64, null=False)
    symptoms = models.TextField(null=False)

    class Meta:
        db_table = "interactions"


class Message(models.Model):
    id = models.AutoField(primary_key=True)
    message = models.TextField(null=False)
    interaction = models.ForeignKey(
        Interaction,
        on_delete=models.RESTRICT,
        null=False,
        db_column="interaction_id",
        related_name="messages",
    )
    author = models.CharField(max_length=5, null=False)
    time = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "messages"
