"""Cenário fictício comum aos testes de integração da API."""

import os
from io import StringIO
from unittest.mock import patch

from django.core.management import call_command
from django.test import override_settings
from rest_framework.test import APITestCase

from .models import Usuario

SENHA = "Nuvem!41_pedra"
HASH_DE_TESTE = ["django.contrib.auth.hashers.MD5PasswordHasher"]


def carregar():
    with override_settings(DEBUG=True), patch.dict(os.environ, RUA_SENHA_DEMONSTRACAO=SENHA):
        call_command("carregar_demonstracao", stdout=StringIO())


@override_settings(PASSWORD_HASHERS=HASH_DE_TESTE)
class CenarioMunicipal(APITestCase):
    @classmethod
    def setUpTestData(cls):
        carregar()
        for usuario in Usuario.objects.all():
            setattr(cls, usuario.email.split("@")[0], usuario)

    def conectar(self, usuario):
        """Usa JWT real para recarregar os vínculos a cada requisição."""
        from .autenticacao import emitir

        self.client.credentials(HTTP_AUTHORIZATION="Bearer " + emitir(usuario)["acesso"])
