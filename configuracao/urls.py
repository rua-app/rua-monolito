from django.urls import include, path

from .saude import Saude

urlpatterns = [
    path("saude/", Saude.as_view(), name="saude"),
    path("api/v1/", include("configuracao.urls_v1")),
]
