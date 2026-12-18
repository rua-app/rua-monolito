from django.urls import include, path

urlpatterns = [
    path("", include("contas.urls")),
    path("", include("chamados.urls")),
]
