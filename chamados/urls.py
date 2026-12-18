from django.urls import path

from . import views

urlpatterns = [
    path("chamados/", views.Chamados.as_view()),
    path("categorias/", views.Categorias.as_view()),
]
