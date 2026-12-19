from django.urls import path

from .views import Detalhe, Lista

urlpatterns = [
    path("notificacoes/", Lista.as_view()),
    path("notificacoes/<int:pk>/", Detalhe.as_view()),
]
