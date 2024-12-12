from django.contrib import admin
from django.utils.html import format_html
from .models import Interaction, Message


@admin.register(Interaction)
class InteractionAdmin(admin.ModelAdmin):
    list_display = ("id", "start_time", "end_time", "hash")
    list_filter = ("start_time", "end_time")
    search_fields = ("hash",)
    change_form_template = "change_form.html"

    def has_add_permission(self, request):
        # Disabling add functionality if required
        return False

    def has_delete_permission(self, request, obj=None):
        # Disabling delete functionality if required
        return False

    # Customize the detail view to include a list of related messages
    def change_view(self, request, object_id, form_url="", extra_context=None):
        interaction = Interaction.objects.get(pk=object_id)
        messages = interaction.messages.all()

        # Pass the messages to the context
        extra_context = extra_context or {}
        extra_context["messages"] = messages

        return super().change_view(
            request, object_id, form_url, extra_context=extra_context
        )
