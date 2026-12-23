from io import StringIO
from unittest.mock import patch

from django.core.management import call_command
from django.test import TestCase, override_settings

from auditoria.contexto import autoria
from auditoria.models import Auditoria
from chamados.cenarios import CenarioChamados

from .cenarios import HASH_DE_TESTE, SENHA
from .models import Administrador, Usuario


@override_settings(PASSWORD_HASHERS=HASH_DE_TESTE)
class PrimeiroAdministrador(TestCase):
    def test_provisionamento_unico(self):
        saida = StringIO()
        with (
            patch("builtins.input", side_effect=["Gestão", "gestao@example.org"]),
            patch("contas.management.commands.criar_administrador.getpass", return_value=SENHA),
        ):
            call_command("criar_administrador", stdout=saida)
            anterior = Usuario.objects.get().password
            call_command("criar_administrador", stdout=saida)
        self.assertNotIn(SENHA, saida.getvalue())
        self.assertEqual(Auditoria.objects.filter(usuario=Usuario.objects.get()).count(), 2)
        self.assertEqual(Administrador.objects.get().usuario.password, anterior)
        self.assertFalse(Usuario.objects.get().is_staff)


class GestaoMunicipal(CenarioChamados):
    rota = "/api/v1/prefeituras/"

    def test_criacao_e_edicao(self):
        self.conectar(self.admin)
        for nome in ["Sul", "Norte"]:
            dados = dict(
                nome=nome, email=f"{nome}@example.org", municipio=nome, uf="GO", senha=SENHA
            )
            resposta = self.client.post(self.rota, dados, format="json")
            self.assertEqual(resposta.status_code, 201, resposta.data)
            self.assertNotIn("senha", resposta.data)
        dados["email"] = "novo@example.org"
        self.assertEqual(self.client.post(self.rota, dados, format="json").status_code, 400)
        self.assertFalse(Usuario.objects.filter(email=dados["email"]).exists())
        rota = self.rota + str(resposta.data["id"]) + "/"
        self.assertEqual(self.client.patch(rota, {"uf": "SP"}, format="json").status_code, 400)
        self.assertEqual(
            self.client.patch(rota, {"nome": "Cidade"}, format="json").data["nome"], "Cidade"
        )
        self.assertEqual(self.client.delete(rota).status_code, 405)

    def test_desativacao_e_historico(self):
        chamado = self.abrir()
        rota = self.rota + str(self.aparecida.pk) + "/"
        from .autenticacao import emitir

        token = emitir(self.obras)["acesso"]
        for ativo in [False, True]:
            self.conectar(self.admin)
            self.assertEqual(
                self.client.patch(rota, {"ativo": ativo}, format="json").data["ativo"], ativo
            )
            self.client.credentials(HTTP_AUTHORIZATION="Bearer " + token)
            self.assertEqual(
                self.client.get("/api/v1/contas/eu/").status_code, 200 if ativo else 401
            )
            self.conectar(self.goiania)
            self.assertEqual(self.client.get("/api/v1/contas/eu/").status_code, 200)
            self.conectar(self.ana)
            self.assertEqual(self.client.get(f"/api/v1/chamados/{chamado.pk}/").status_code, 200)
            self.assertEqual(
                self.client.post(
                    "/api/v1/chamados/", self.dados_abertura(), format="json"
                ).status_code,
                201 if ativo else 400,
            )

    def test_restricao_de_perfil(self):
        for usuario in [self.ana, self.obras, self.aparecida]:
            self.conectar(usuario)
            self.assertEqual(self.client.get(self.rota).status_code, 403)
        with autoria(self.admin.pk):
            Usuario.objects.filter(pk=self.admin.pk).update(is_staff=True)
        self.conectar(self.admin)
        self.assertEqual(self.client.get(self.rota).status_code, 401)

    def test_formulario_sem_ativo_preserva_prefeitura_e_secretaria(self):
        self.conectar(self.admin)
        for recurso, conta in [("secretarias", self.obras), ("prefeituras", self.aparecida)]:
            with self.subTest(recurso=recurso):
                rota = f"/api/v1/{recurso}/{conta.pk}/"
                resposta = self.client.patch(rota, {"nome": "Novo nome"}, format="multipart")
                self.assertEqual(resposta.status_code, 200)
                self.assertTrue(resposta.data["ativo"])
                self.assertEqual(self.client.patch(rota, {}, format="multipart").status_code, 400)
                self.assertTrue(self.client.get(rota).data["ativo"])

    def test_email_institucional_respeita_limite_apos_normalizacao(self):
        self.conectar(self.admin)
        rota = f"{self.rota}{self.aparecida.pk}/"
        dominio = ".".join(["a" * 60] * 3) + ".info"
        email = "b" * 64 + "@İ." + dominio
        self.assertEqual(len(email), 254)
        resposta = self.client.patch(rota, {"email": email}, format="json")
        self.assertEqual(resposta.status_code, 400)
        self.assertIn("email", resposta.data["campos"])
        self.assertEqual(self.client.get(rota).data["email"], self.aparecida.email)
        valido = email[1:]
        resposta = self.client.patch(rota, {"email": valido}, format="json")
        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(resposta.data["email"], valido.lower())
