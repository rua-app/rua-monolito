from django.urls import path

from . import views

urlpatterns = [
    path("categorias/", views.Categorias.as_view()),
]
