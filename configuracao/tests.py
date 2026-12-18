import os
from runpy import run_path
from unittest.mock import patch

from django.conf import settings
from django.core.exceptions import ImproperlyConfigured
from django.test import SimpleTestCase
from rest_framework.response import Response
from rest_framework.test import APIRequestFactory, APITestCase, force_authenticate
from rest_framework.views import APIView

from contas.models import Usuario


class Protegida(APIView):
    def get(self, request):
        return Response({"nome": request.user.nome})


class TestesAPI(APITestCase):
    def test_saude_em_json_sem_sql(self):
        for aceite in ("application/json", "text/html,application/xhtml+xml,*/*;q=0.8"):
            with self.subTest(aceite=aceite), self.assertNumQueries(0):
                resposta = self.client.get(
                    "/saude/", HTTP_ACCEPT=aceite, HTTP_AUTHORIZATION="Basic invalida"
                )
                self.assertEqual(resposta.status_code, 200)
                self.assertEqual(resposta["Content-Type"], "application/json")
                self.assertEqual(resposta.content, b'{"estado":"ok"}')

    def test_saude_permite_head_e_options_mas_recusa_escrita(self):
        for metodo in ("head", "options", "post", "put", "patch", "delete"):
            with self.subTest(metodo=metodo), self.assertNumQueries(0):
                resposta = getattr(self.client, metodo)("/saude/")
                self.assertEqual(
                    resposta.status_code, 200 if metodo in ("head", "options") else 405
                )

    def test_autenticacao_obrigatoria_por_padrao(self):
        requisicao = APIRequestFactory().get("/api/v1/teste/")
        protegida = Protegida.as_view()
        self.assertIn(protegida(requisicao).status_code, (401, 403))
        force_authenticate(requisicao, user=Usuario(nome="Bia"))
        resposta = protegida(requisicao)
        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(resposta.data, {"nome": "Bia"})


class TestesConfiguracao(SimpleTestCase):
    arquivo = str(settings.BASE_DIR / "configuracao" / "settings.py")

    @patch.dict(os.environ)
    def test_depuracao_desativada_por_padrao_e_com_false(self):
        os.environ.pop("DEBUG", None)
        self.assertIs(run_path(self.arquivo)["DEBUG"], False)
        os.environ["DEBUG"] = "False"
        self.assertIs(run_path(self.arquivo)["DEBUG"], False)

    @patch.dict(os.environ)
    def test_falta_de_segredo_impede_inicializacao(self):
        os.environ.pop("SECRET_KEY", None)
        with self.assertRaisesRegex(ImproperlyConfigured, "SECRET_KEY"):
            run_path(self.arquivo)
