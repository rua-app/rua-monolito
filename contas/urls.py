from django.urls import path

from . import gestao, google, secretarias, views

urlpatterns = [
    path("autenticacao/google/", google.Google.as_view()),
    path("secretarias/", secretarias.Secretarias.as_view()),
    path("secretarias/<int:pk>/", secretarias.DetalheSecretaria.as_view()),
    path("prefeituras/", gestao.Prefeituras.as_view()),
    path("prefeituras/<int:pk>/", gestao.DetalhePrefeitura.as_view()),
    path("municipios/", views.Municipios.as_view()),
    path("cidadaos/", views.Cidadaos.as_view()),
    path("autenticacao/entrar/", views.Entrar.as_view()),
    path("autenticacao/renovar/", views.Renovar.as_view()),
    path("autenticacao/sair/", views.Sair.as_view()),
    path("contas/eu/", views.MinhaConta.as_view()),
]
