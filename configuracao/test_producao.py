import logging
import os
import runpy
from unittest.mock import patch

from django.core.exceptions import ImproperlyConfigured
from django.test import SimpleTestCase

from . import settings


class TestesProducao(SimpleTestCase):
    def perfil(self):
        with (
            patch.dict(
                os.environ, POSTGRES_CA="/ca.pem", RUA_MIDIA="/srv/privado", CODESPACE_NAME=""
            ),
            patch.object(settings, "DEBUG", False),
            patch.object(settings, "DOCUMENTACAO_API", False),
            patch.object(settings, "NOTIFICAR_EMAIL", False),
            patch.object(settings, "ALLOWED_HOSTS", ["api.example.org"]),
            patch.object(settings, "SECRET_KEY", "chave-teste-" * 6),
        ):
            return runpy.run_module("configuracao.producao")

    def test_recusa_configuracoes_inseguras(self):
        validar = self.perfil()["validar"]
        padrao = [["api.example.org"], "chave-teste-" * 6, "senha de teste", False, False]
        for i, valor in enumerate((["*"], "curta", "senha-ficticia-substitua", True, True)):
            dados = padrao.copy()
            dados[i] = valor
            with self.subTest(indice=i), self.assertRaises(ImproperlyConfigured):
                validar(*dados)

    def test_log_e_transporte(self):
        perfil = self.perfil()
        self.assertTrue(perfil["SECURE_SSL_REDIRECT"])
        self.assertEqual(perfil["DATABASES"]["default"]["OPTIONS"]["sslmode"], "verify-full")
        registro = logging.makeLogRecord({"msg": "dado privado", "status_code": 500})
        mensagem = perfil["FormatoSeguro"]().format(registro)
        self.assertNotIn("privado", mensagem)
        self.assertIn("500", mensagem)
