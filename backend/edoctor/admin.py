from django.urls import path
from database.views import import_db_page
from django.contrib import admin


class CustomAdminSite(admin.AdminSite):
    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path("import-db/", self.admin_view(import_db_page), name="import-db")
        ]
        return custom_urls + urls
