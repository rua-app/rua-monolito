from unittest.mock import patch

from django.core.cache import cache
from django.test import override_settings
from google.auth.exceptions import GoogleAuthError

from auditoria.contexto import autoria
from auditoria.models import Auditoria

from .cenarios import CenarioMunicipal
from .models import Usuario


@override_settings(GOOGLE_CLIENT_IDS=["cliente"])
class TestesGoogle(CenarioMunicipal):
    def setUp(self):
        cache.clear()
        self.addCleanup(cache.clear)
        self.validar = self.enterContext(patch("contas.google.verify_oauth2_token"))
        self.dados = dict(sub="AbC", email="google@example.org", email_verified=True, aud="cliente")
        self.validar.return_value = self.dados

    def entrar(self, **extra):
        return self.client.post(
            "/api/v1/autenticacao/google/", {"token_identidade": "simulado"} | extra, format="json"
        )

    def test_primeira_entrada_e_repeticao(self):
        self.assertEqual(self.entrar().status_code, 400)
        self.assertFalse(Usuario.objects.filter(google_sub="AbC").exists())
        resposta = self.entrar(prefeitura_id=self.aparecida.pk)
        self.assertIn("acesso", resposta.data)
        self.assertEqual(self.validar.call_args.kwargs["audience"], ["cliente"])
        self.assertEqual(self.entrar(prefeitura_id=self.goiania.pk).status_code, 200)
        self.assertEqual(self.entrar().status_code, 200)
        usuario = Usuario.objects.get(google_sub="AbC")
        self.assertEqual(
            Auditoria.objects.filter(
                usuario=usuario, entidade_tipo="cidadao", entidade_id=str(usuario.pk)
            ).count(),
            1,
        )
        self.assertFalse(usuario.has_usable_password())
        self.assertEqual(usuario.cidadao.prefeitura_id, self.aparecida.pk)
        usuario.is_active = False
        with autoria(self.admin.pk):
            usuario.save()
        self.assertEqual(self.entrar().status_code, 401)

    def test_provedor_recusa(self):
        for erro in [
            ValueError("expirado"),
            ValueError("assinatura"),
            ValueError("audiência"),
            GoogleAuthError("emissor"),
        ]:
            self.validar.side_effect = erro
            self.assertEqual(self.entrar(prefeitura_id=self.aparecida.pk).status_code, 401)
        self.assertFalse(Usuario.objects.filter(google_sub="AbC").exists())

    def test_colisoes_e_email_nao_verificado(self):
        for dados in [
            {"email": self.ana.email},
            {"email": self.obras.email},
            {"email_verified": False},
            {"aud": "terceiro"},
        ]:
            self.validar.return_value = self.dados | dados
            self.assertEqual(self.entrar(prefeitura_id=self.aparecida.pk).status_code, 401)
        self.assertFalse(Usuario.objects.filter(google_sub="AbC").exists())
        self.assertEqual(self.entrar(sub="AbC").status_code, 400)
