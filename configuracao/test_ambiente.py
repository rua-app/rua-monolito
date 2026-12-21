import os
from unittest.mock import patch

from django.core.exceptions import ImproperlyConfigured
from django.test import SimpleTestCase

from .settings import inteiro_positivo


class TestesAmbiente(SimpleTestCase):
    def test_limites_de_sessao(self):
        for valor in ("", "0", "-1", "1.5", "inválido"):
            with self.subTest(valor=valor), patch.dict(os.environ, ACESSO_MINUTOS=valor):
                with self.assertRaises(ImproperlyConfigured):
                    inteiro_positivo("ACESSO_MINUTOS", 15)

    def test_servidores_carregam_aplicacao(self):
        from . import asgi, wsgi

        for servidor in (asgi, wsgi):
            self.assertTrue(callable(servidor.application))
