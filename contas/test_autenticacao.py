from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

import jwt
from django.conf import settings
from django.core.cache import cache
from django.db import connection
from django.test import TransactionTestCase, override_settings
from rest_framework.exceptions import AuthenticationFailed

from auditoria.contexto import autoria

from .autenticacao import consumir, emitir
from .cenarios import HASH_DE_TESTE, SENHA, CenarioMunicipal
from .models import Administrador, Renovacao, Usuario
from .servicos import criar_conta

ENTRAR = "/api/v1/autenticacao/entrar/"
RENOVAR = "/api/v1/autenticacao/renovar/"
SAIR = "/api/v1/autenticacao/sair/"
EU = "/api/v1/contas/eu/"


class TestesAutenticacao(CenarioMunicipal):
    def setUp(self):
        cache.clear()
        self.addCleanup(cache.clear)

    def entrar(self, email="  ANA@Example.ORG  ", senha=SENHA):
        return self.client.post(ENTRAR, {"email": email, "senha": senha}, format="json")

    def perfil(self, token):
        return self.client.get(EU, HTTP_AUTHORIZATION=f"Bearer {token}")

    def test_quatro_perfis_e_municipios_sem_segredos(self):
        for login, perfil, cidade in [
            ("ana", "cidadao", self.aparecida),
            ("admin", "administrador", None),
            ("goiania", "prefeitura", self.goiania),
            ("obras", "secretaria", self.aparecida),
        ]:
            resposta = self.entrar(f" {login.upper()}@Example.Org ")
            self.assertEqual(resposta.status_code, 200)
            self.assertEqual(set(resposta.data), {"acesso", "renovacao"})
            self.assertIn("no-store", resposta["Cache-Control"])
            resultado = self.perfil(resposta.data["acesso"])
            self.assertEqual(resultado.status_code, 200)
            self.assertEqual(set(resultado.data), {"id", "email", "perfil", "nome", "prefeitura"})
            self.assertEqual(resultado.data["perfil"], perfil)
            if cidade:
                self.assertEqual(resultado.data["prefeitura"]["id"], cidade.pk)
            else:
                self.assertIsNone(resultado.data["prefeitura"])
            self.assertNotIn(SENHA, str(resultado.data))
            self.assertNotIn("google_sub", str(resultado.data))

    def test_mensagem_generica_sem_perfil_e_desativado(self):
        Usuario.objects.create_superuser("tecnico@example.org", "Técnico", SENHA)
        falha = self.entrar(senha="incorreta")
        self.assertEqual(falha.status_code, 401)
        self.ana.is_active = False
        with autoria(self.admin.pk):
            self.ana.save()
        for email in ("ninguem@example.org", "tecnico@example.org", self.ana.email):
            resposta = self.entrar(email)
            self.assertEqual(resposta.status_code, 401)
            self.assertEqual(resposta.data, falha.data)
        self.assertFalse(Renovacao.objects.exists())

    def test_sessao_revista_no_banco(self):
        tokens = self.entrar().data
        with autoria(self.admin.pk):
            Usuario.objects.filter(pk=self.ana.pk).update(is_active=False)
        self.assertEqual(self.perfil(tokens["acesso"]).status_code, 401)
        self.assertEqual(
            self.client.post(RENOVAR, {"renovacao": tokens["renovacao"]}).status_code, 401
        )

    def test_sem_credencial_troca_de_finalidade_adulteracao_e_expiracao(self):
        tokens = self.entrar().data
        self.assertEqual(self.client.get(EU).status_code, 401)
        for token in (tokens["renovacao"], "invalido", tokens["acesso"] + "a"):
            self.assertEqual(self.perfil(token).status_code, 401)
        self.assertEqual(
            self.client.post(RENOVAR, {"renovacao": tokens["acesso"]}).status_code, 401
        )
        with override_settings(ACESSO_MINUTOS=-1, RENOVACAO_DIAS=-1):
            vencidos = emitir(self.ana)
        self.assertEqual(self.perfil(vencidos["acesso"]).status_code, 401)
        self.assertEqual(
            self.client.post(RENOVAR, {"renovacao": vencidos["renovacao"]}).status_code, 401
        )

    def test_rota_renovacao_saida_e_validade_do_acesso_emitido(self):
        par = self.entrar().data
        antiga = {"renovacao": par["renovacao"]}
        resposta = self.client.post(RENOVAR, antiga)
        self.assertEqual(resposta.status_code, 200)
        self.assertNotEqual(par, resposta.data)
        self.assertEqual(self.client.post(RENOVAR, antiga).status_code, 401)
        nova = {"renovacao": resposta.data["renovacao"]}
        self.assertEqual(self.client.post(SAIR, nova).status_code, 204)
        self.assertEqual(self.client.post(RENOVAR, nova).status_code, 401)
        self.assertEqual(self.perfil(resposta.data["acesso"]).status_code, 200)
        self.assertFalse(Renovacao.objects.exists())

    def test_limite_mesmo_com_cabecalho_de_proxy_forjado(self):
        for _ in range(10):
            self.assertEqual(self.entrar(senha="incorreta").status_code, 401)
        bloqueio = self.client.post(ENTRAR, {}, HTTP_X_FORWARDED_FOR="192.0.2.1")
        self.assertEqual(bloqueio.status_code, 429)
        self.assertIn("erro", bloqueio.data)

    @override_settings(ACESSO_MINUTOS=3)
    def test_conteudo_minimo_e_validade_configurada(self):
        token = self.entrar().data["acesso"]
        dados = jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"], audience="rua-api")
        self.assertEqual(dados["exp"] - dados["iat"], 180)
        self.assertEqual(set(dados), {"sub", "aud", "iss", "exp", "iat", "tipo", "jti"})


@override_settings(PASSWORD_HASHERS=HASH_DE_TESTE)
class ConcorrenciaRenovacao(TransactionTestCase):
    def test_apenas_uma_rotacao_simultanea(self):
        usuario = criar_conta(
            Administrador, nome="Teste", email="teste@example.org", senha=SENHA
        ).usuario
        token = emitir(usuario)["renovacao"]
        barreira = Barrier(2, timeout=10)

        def renovar():
            try:
                barreira.wait()
                consumir(token)
                return True
            except AuthenticationFailed:
                return False
            finally:
                connection.close()

        with ThreadPoolExecutor(max_workers=2) as executor:
            resultados = [executor.submit(renovar) for _ in range(2)]
            self.assertCountEqual([r.result() for r in resultados], [True, False])
        self.assertEqual(Renovacao.objects.count(), 1)
