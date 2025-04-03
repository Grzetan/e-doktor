from django.contrib.admin.views.decorators import staff_member_required
from django.template.response import TemplateResponse
from django.db import transaction
from django.contrib import admin
import json
from database.models import (
    Symptom,
    Disease,
    Property,
    SymptomRelationship,
    PropertyRelationship,
)


@staff_member_required
def import_db_page(request):
    context = dict(
        admin.site.each_context(request),
    )
    return TemplateResponse(request, "import_db.html", context)


@transaction.atomic
@staff_member_required
def import_db_view(request):
    if request.method == "POST":
        uploaded_file = request.FILES.get("json_file")
        if uploaded_file:
            try:
                file_content = uploaded_file.read().decode("utf-8")
                data = json.loads(file_content)

                # Create symptoms & properties
                for k, v in data["symptoms"].items():
                    symptom, created = Symptom.objects.get_or_create(
                        name=k, question=v["question"]
                    )
                    for property_k, property_v in v["properties"].items():
                        property, created_property = Property.objects.get_or_create(
                            name=property_k,
                            question=property_v["question"],
                            type=property_v["type"],
                            symptom=symptom,
                        )
                        if "options" in property_v:
                            property.options = property_v["options"]
                            property.save()

                # Create diseases
                for k, v in data["diseases"].items():
                    disease, created = Disease.objects.get_or_create(name=k)
                    for symptom_k, symptom_v in v["symptoms"].items():
                        symptom = Symptom.objects.get(name=symptom_k)
                        symptom_relationship, symptom_created = (
                            SymptomRelationship.objects.get_or_create(
                                disease=disease,
                                symptom=symptom,
                                weight=symptom_v["weight"],
                                properties_weight_impact=symptom_v[
                                    "properties_weights_impact"
                                ],
                            )
                        )
                        for property_k, property_v in symptom_v["properties"].items():
                            property = Property.objects.get(
                                name=property_k, symptom=symptom
                            )
                            property_relationship, property_created = (
                                PropertyRelationship.objects.get_or_create(
                                    symptom=symptom_relationship,
                                    property=property,
                                    weight=property_v["weight"],
                                    reference_value=property_v["reference_value"],
                                )
                            )
            except Exception as e:
                return TemplateResponse(
                    request,
                    "import_db.html",
                    {
                        "message": f"Error importing file: {str(e)}",
                        **admin.site.each_context(request),
                    },
                )

        return TemplateResponse(
            request,
            "import_db.html",
            {
                "message": "File imported successfully.",
                **admin.site.each_context(request),
            },
        )
