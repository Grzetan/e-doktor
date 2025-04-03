from django.db import models
from django.utils.translation import gettext_lazy as _
from interactions.models import Interaction


class Type(models.TextChoices):
    BOOL = "bool", _("true/false")
    MULTIPLE_SELECT = "multiple_select", _("select")
    NUMBER = "number", _("number")


class Property(models.Model):
    id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=100)
    question = models.CharField(max_length=255)
    type = models.CharField(choices=Type.choices, max_length=60, null=False)
    options = models.JSONField(
        default=list,
        blank=True,
        help_text=_("Available options for multiple select type"),
    )
    symptom = models.ForeignKey(
        "Symptom",
        on_delete=models.CASCADE,
        null=True,
        related_name="properties",
        help_text=_("Symptom to which the property belongs"),
    )

    class Meta:
        db_table = "properties"

    def __str__(self):
        return self.name


class Symptom(models.Model):
    id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=100)
    question = models.CharField(max_length=255)

    class Meta:
        db_table = "symptoms"

    def __str__(self):
        return self.name


class PropertyRelationship(models.Model):
    id = models.AutoField(primary_key=True)
    symptom = models.ForeignKey(
        "SymptomRelationship",
        on_delete=models.CASCADE,
        related_name="properties",
        help_text=_("Property associated with the symptom"),
    )
    property = models.ForeignKey(
        Property,
        on_delete=models.CASCADE,
        related_name="relations",
        help_text=_("Symptom associated with the property"),
    )
    weight = models.FloatField(
        default=0.0,
        help_text=_("Weight of the property in relation to the symptom"),
    )
    reference_value = models.JSONField(default=dict, blank=True)

    class Meta:
        db_table = "properties_relationship"


class SymptomRelationship(models.Model):
    id = models.AutoField(primary_key=True)
    disease = models.ForeignKey(
        "Disease",
        on_delete=models.CASCADE,
        related_name="disease_symptoms",
        help_text=_("Disease to which the symptom belongs"),
    )
    symptom = models.ForeignKey(
        "Symptom",
        on_delete=models.CASCADE,
        related_name="disease_symptoms",
        help_text=_("Symptom associated with the disease"),
    )
    weight = models.FloatField(
        default=0.0,
        help_text=_("Weight of the symptom in relation to the disease"),
    )
    properties_weight_impact = models.FloatField(
        default=0.0,
        help_text=_("Impact of properties weight on the disease"),
    )

    class Meta:
        db_table = "symptom_relationship"


class Disease(models.Model):
    id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=100)
    symptoms = models.ManyToManyField(
        Symptom,
        through=SymptomRelationship,
        related_name="diseases",
        help_text=_("Symptoms associated with the disease"),
    )

    class Meta:
        db_table = "diseases"

    def __str__(self):
        return self.name


class SymptomExtracted(models.Model):
    id = models.AutoField(primary_key=True)
    symptom = models.ForeignKey(
        Symptom,
        on_delete=models.CASCADE,
        related_name="extracted_symptoms",
        help_text=_("Symptom associated with the extracted symptom"),
    )
    interaction = models.ForeignKey(
        Interaction,
        on_delete=models.CASCADE,
        related_name="extracted_symptoms",
        help_text=_("Interaction associated with the extracted symptom"),
    )
    present = models.BooleanField(
        default=False,
        help_text=_("Indicates if the symptom is present in the interaction"),
    )

    class Meta:
        db_table = "symptoms_extracted"

    def __str__(self):
        return f"{self.symptom.name}: {self.present}"


class PropertyExtracted(models.Model):
    id = models.AutoField(primary_key=True)
    property = models.ForeignKey(
        Property,
        on_delete=models.CASCADE,
        related_name="extracted_properties",
        help_text=_("Property associated with the extracted property"),
    )
    symptom = models.ForeignKey(
        SymptomExtracted,
        on_delete=models.CASCADE,
        related_name="extracted_properties",
        help_text=_("Symptom associated with the extracted property"),
    )
    interaction = models.ForeignKey(
        Interaction,
        on_delete=models.CASCADE,
        related_name="extracted_properties",
        help_text=_("Interaction associated with the extracted property"),
    )
    value = models.JSONField(
        default=dict,
        blank=True,
        help_text=_("Value of the extracted property"),
    )

    class Meta:
        db_table = "properties_extracted"

    def __str__(self):
        return f"{self.property.name}: {self.value}"
