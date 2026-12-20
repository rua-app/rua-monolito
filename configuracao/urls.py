from django.conf import settings
from django.urls import include, path

from .saude import Saude

urlpatterns = [
    path("saude/", Saude.as_view(), name="saude"),
    path("api/v1/", include("configuracao.urls_v1")),
]


if settings.DOCUMENTACAO_API:
    urlpatterns.append(path("docs/", include("configuracao.documentacao")))
