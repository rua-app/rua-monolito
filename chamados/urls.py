from django.urls import path

from . import views

urlpatterns = [
    path("chamados/", views.Chamados.as_view()),
    path("chamados/<int:pk>/", views.Detalhe.as_view()),
    path("chamados/<int:pk>/etapas/", views.Etapas.as_view()),
    path("chamados/<int:pk>/status/", views.Status.as_view()),
    path("etapas/<int:pk>/", views.DetalheEtapa.as_view()),
    path("categorias/", views.Categorias.as_view()),
]
