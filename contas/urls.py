from django.urls import path

from . import views

urlpatterns = [
    path("autenticacao/entrar/", views.Entrar.as_view()),
    path("autenticacao/renovar/", views.Renovar.as_view()),
    path("autenticacao/sair/", views.Sair.as_view()),
    path("contas/eu/", views.MinhaConta.as_view()),
]
