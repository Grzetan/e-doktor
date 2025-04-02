from django.contrib import admin
from .models import Interaction


@admin.register(Interaction)
class InteractionAdmin(admin.ModelAdmin):
    list_display = ("id", "start_time", "end_time", "hash")
    list_filter = ("start_time", "end_time")
    search_fields = ("hash",)
    change_form_template = "change_form.html"

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    def change_view(self, request, object_id, form_url="", extra_context=None):
        interaction = Interaction.objects.get(pk=object_id)
        messages = interaction.messages.all()

        extra_context = extra_context or {}
        extra_context["messages"] = messages

        return super().change_view(
            request, object_id, form_url, extra_context=extra_context
        )
