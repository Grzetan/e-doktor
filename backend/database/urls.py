from django.urls import path
from . import views

urlpatterns = [
    path("import-db", views.import_db_view),
]
