from importlib.resources import files

from django.conf import settings
from django.http import FileResponse, HttpResponse
from django.urls import path
from django.views.decorators.http import require_safe


@require_safe
def esquema(request):
    arquivo = settings.BASE_DIR / "docs" / "openapi.json"
    return FileResponse(arquivo.open("rb"), content_type="application/json")


@require_safe
def interface(request):
    return HttpResponse("""<!doctype html><html lang="pt-BR"><meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>RUA · API v1</title><link rel="stylesheet" href="swagger-ui.css">
    <div id="api"></div><script src="swagger-ui-bundle.js"></script>
    <script>SwaggerUIBundle({url:"openapi.json",dom_id:"#api",validatorUrl:null,
    persistAuthorization:false,queryConfigEnabled:false})</script></html>""")


@require_safe
def recurso(request, nome):
    pasta = files("drf_spectacular_sidecar") / "static/drf_spectacular_sidecar/swagger-ui-dist"
    tipo = "text/css" if nome.endswith(".css") else "application/javascript"
    return FileResponse((pasta / nome).open("rb"), content_type=tipo)


urlpatterns = [
    path("", interface),
    path("openapi.json", esquema),
    path("swagger-ui.css", recurso, {"nome": "swagger-ui.css"}),
    path("swagger-ui-bundle.js", recurso, {"nome": "swagger-ui-bundle.js"}),
]
