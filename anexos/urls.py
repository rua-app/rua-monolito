from django.urls import path

from .views import Envio, Foto

urlpatterns = [
    path("chamados/<int:pk>/imagens/", Envio.as_view()),
    path("etapas/<int:pk>/imagens/", Envio.as_view(etapa=True)),
    path("imagens/<int:pk>/", Foto.as_view()),
]
