import json
import re

from django.conf import settings
from django.test import SimpleTestCase, override_settings
from django.urls import URLResolver
from openapi_spec_validator import validate
from rest_framework.permissions import AllowAny

from .urls import urlpatterns


def operacoes(padroes, prefixo="/"):
    for rota in padroes:
        caminho = prefixo + re.sub(r"<int:(\w+)>", r"{\1}", str(rota.pattern))
        if isinstance(rota, URLResolver):
            yield from operacoes(rota.url_patterns, caminho)
        elif hasattr(rota.callback, "cls"):
            classe = rota.callback.cls
            for metodo in ("get", "post", "put", "patch", "delete"):
                if hasattr(classe, metodo):
                    yield (caminho, metodo), AllowAny in classe.permission_classes


class Contrato(SimpleTestCase):
    def test_esquema_e_permissoes(self):
        contrato = json.loads((settings.BASE_DIR / "docs/openapi.json").read_bytes())
        validate(contrato)
        documentadas = {
            (url, metodo): dados.get("security") == []
            for url, metodos in contrato["paths"].items()
            for metodo, dados in metodos.items()
        }
        self.assertEqual(documentadas, dict(operacoes(urlpatterns)))

    @override_settings(ROOT_URLCONF="configuracao.documentacao")
    def test_interface_local(self):
        for caminho in ("", "swagger-ui.css", "swagger-ui-bundle.js", "openapi.json"):
            resposta = self.client.get("/" + caminho)
            self.assertEqual(resposta.status_code, 200)
            if resposta.streaming:
                self.assertTrue(b"".join(resposta.streaming_content))
            else:
                self.assertContains(resposta, "SwaggerUIBundle")
