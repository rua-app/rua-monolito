from unittest.mock import patch

from django.core import mail
from django.db import transaction
from django.test import override_settings

from auditoria.models import Auditoria
from chamados.cenarios import CenarioChamados

from .models import Notificacao


@override_settings(
    NOTIFICAR_EMAIL=True,
    URL_PUBLICA="https://rua.example.org",
    EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend",
)
class TestesAvisos(CenarioChamados):
    lista = "/api/v1/notificacoes/"

    def setUp(self):
        self.chamado = self.abrir()
        self.base = f"/api/v1/chamados/{self.chamado.pk}/"
        self.seguir = self.base + "acompanhamento/"

    def etapa(self):
        self.conectar(self.obras)
        resposta = self.client.post(self.base + "etapas/", {"descricao": "Vistoria"}, format="json")
        self.assertEqual(resposta.status_code, 201, resposta.data)

    def mudar(self, conta):
        self.conectar(conta)
        resposta = self.client.patch(
            "/api/v1/contas/eu/", {"prefeitura_id": self.goiania.pk}, format="json"
        )
        self.assertEqual(resposta.status_code, 200)

    def test_destinatarios_e_leitura(self):
        for conta in (self.ana, self.bia):
            self.conectar(conta)
            self.assertEqual(self.client.put(self.seguir).status_code, 204)
        with self.captureOnCommitCallbacks(execute=True):
            self.etapa()
        self.assertCountEqual([m.to[0] for m in mail.outbox], [self.ana.email, self.bia.email])
        self.assertIn(self.base, mail.outbox[0].body)
        self.assertNotIn("Vistoria", mail.outbox[0].body)
        self.assertEqual(self.client.get(self.lista).status_code, 403)
        self.conectar(self.bia)
        self.client.delete(self.seguir)
        self.conectar(self.obras)
        self.assertEqual(
            self.client.patch(
                self.base + "status/", {"status": "ABERTO"}, format="json"
            ).status_code,
            200,
        )
        self.assertEqual(Notificacao.objects.count(), 3)
        self.conectar(self.ana)
        avisos = self.client.get(self.lista).data["results"]
        self.assertEqual(len(avisos), 2)
        self.assertFalse(avisos[0]["lida"])
        self.assertIn("status", avisos[0]["mensagem"])
        chave = avisos[0]["id"]
        url = f"{self.lista}{chave}/"
        for dados in [
            {"lida": False},
            {"lida": 1},
            {"lida": True, "mensagem": "outra"},
            {"lida": True, "destinatario_id": self.bia.pk},
        ]:
            self.assertEqual(self.client.patch(url, dados, format="json").status_code, 400)
        for _ in range(2):
            self.assertTrue(self.client.patch(url, {"lida": True}, format="json").data["lida"])
        eventos = Auditoria.objects.filter(
            entidade_tipo="notificacao", entidade_id=str(chave)
        ).order_by("pk")
        self.assertEqual(
            list(eventos.values_list("acao", "usuario_id")),
            [("INSERT", self.obras.pk), ("UPDATE", self.ana.pk)],
        )
        self.conectar(self.bia)
        self.assertEqual(self.client.get(url).status_code, 404)
        self.assertEqual(self.client.patch(url, {"lida": True}, format="json").status_code, 404)

    def test_mudanca_e_cancelamento_antes_do_envio(self):
        self.conectar(self.bia)
        self.client.put(self.seguir)
        with self.captureOnCommitCallbacks(execute=True):
            self.etapa()
            self.conectar(self.bia)
            self.client.delete(self.seguir)
            self.mudar(self.ana)
        self.assertEqual(mail.outbox, [])
        self.assertEqual(self.client.get(self.lista).data["count"], 0)
        aviso = Notificacao.objects.get(destinatario_id=self.ana.pk)
        url = f"{self.lista}{aviso.pk}/"
        self.assertEqual(self.client.get(url).status_code, 404)
        self.assertEqual(self.client.patch(url, {"lida": True}, format="json").status_code, 404)
        self.etapa()
        self.assertEqual(Notificacao.objects.count(), 2)

    def test_rollback_e_falha_do_canal(self):
        with self.captureOnCommitCallbacks(execute=True), transaction.atomic():
            self.etapa()
            self.assertTrue(Notificacao.objects.exists())
            transaction.set_rollback(True)
        self.assertFalse(Notificacao.objects.exists())
        self.assertEqual(mail.outbox, [])
        with (
            patch("notificacoes.servicos.send_mail", side_effect=OSError("privado")),
            self.assertLogs("notificacoes.servicos") as logs,
            self.captureOnCommitCallbacks(execute=True),
        ):
            self.etapa()
        self.assertNotIn("privado", str(logs.output))
        self.assertEqual(Notificacao.objects.count(), 1)

    @override_settings(NOTIFICAR_EMAIL=False)
    def test_privado_apenas_autor_sem_email(self):
        privado = self.abrir(publico=False)
        self.base = f"/api/v1/chamados/{privado.pk}/"
        with self.captureOnCommitCallbacks(execute=True) as callbacks:
            self.etapa()
        self.assertEqual(callbacks, [])
        self.assertEqual(Notificacao.objects.get().destinatario_id, self.ana.pk)
