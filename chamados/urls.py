from django.urls import path

from . import catalogo, comentarios, indicadores, mapa, views

urlpatterns = [
    path("chamados/mapa/", mapa.Mapa.as_view()),
    path("chamados/<int:pk>/acompanhamento/", views.Seguir.as_view()),
    path("indicadores/plataforma/", indicadores.Plataforma.as_view()),
    path("indicadores/municipios/<int:pk>/", indicadores.PorMunicipio.as_view()),
    path("chamados/<int:pk>/comentarios/", comentarios.Comentarios.as_view()),
    path("indicadores/municipio/", indicadores.Municipais.as_view()),
    path("categorias/<int:pk>/", catalogo.EdicaoCategoria.as_view()),
    path(
        "prefeituras/<int:cidade>/categorias/<int:categoria>/responsavel/",
        catalogo.Responsavel.as_view(),
    ),
    path("chamados/", views.Chamados.as_view()),
    path("chamados/<int:pk>/", views.Detalhe.as_view()),
    path("chamados/<int:pk>/etapas/", views.Etapas.as_view()),
    path("chamados/<int:pk>/status/", views.Status.as_view()),
    path("etapas/<int:pk>/", views.DetalheEtapa.as_view()),
    path("categorias/", views.Categorias.as_view()),
]
