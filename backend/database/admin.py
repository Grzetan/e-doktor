from django.contrib import admin
from django.utils.html import mark_safe
from django.urls import reverse
from .models import (
    Property,
    Symptom,
    PropertyRelationship,
    SymptomRelationship,
    Disease,
)


class PropertyInline(admin.TabularInline):
    model = Property
    extra = 0


class PropertyRelationshipInline(admin.TabularInline):
    model = PropertyRelationship
    extra = 0
    fk_name = "symptom"


class SymptomRelationshipInline(admin.TabularInline):
    model = SymptomRelationship
    extra = 0
    readonly_fields = ("edit_link",)

    def edit_link(self, obj):
        if obj and obj.pk:
            url = reverse(
                f"admin:{obj._meta.app_label}_{obj._meta.model_name}_change",
                args=[obj.pk],
            )
            return mark_safe(f'<a href="{url}">Edit</a>')
        return "Save to edit"


@admin.register(Property)
class PropertyAdmin(admin.ModelAdmin):
    list_display = ("name", "question", "type", "symptom")
    list_filter = ("type", "symptom")
    search_fields = ("name", "question")
    fieldsets = (
        (None, {"fields": ("name", "question", "type")}),
        (
            "Advanced options",
            {"fields": ("options", "symptom"), "classes": ("collapse",)},
        ),
    )

    def has_module_permission(self, request):
        return False


@admin.register(Symptom)
class SymptomAdmin(admin.ModelAdmin):
    list_display = ("name", "question")
    search_fields = ("name", "question")
    inlines = [PropertyInline]


@admin.register(PropertyRelationship)
class PropertyRelationshipAdmin(admin.ModelAdmin):
    list_display = ("symptom", "property", "weight")
    list_filter = ("symptom", "property")
    search_fields = ("symptom__symptom__name", "property__name")

    def has_module_permission(self, request):
        return False


@admin.register(SymptomRelationship)
class SymptomRelationshipAdmin(admin.ModelAdmin):
    list_display = ("disease", "symptom", "weight", "properties_weight_impact")
    list_filter = ("disease", "symptom")
    search_fields = ("disease__name", "symptom__name")
    inlines = [PropertyRelationshipInline]

    def has_module_permission(self, request):
        return False


@admin.register(Disease)
class DiseaseAdmin(admin.ModelAdmin):
    list_display = ("name",)
    search_fields = ("name",)
    inlines = [SymptomRelationshipInline]
    change_list_template = "disease_change_list.html"

    def changelist_view(self, request, extra_context=None):
        return super().changelist_view(request, extra_context=extra_context)
