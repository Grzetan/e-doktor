from django.urls import path

from . import views

urlpatterns = [
    path("interaction/<str:hash>/messages", views.MessagesView.as_view()),
]
