from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

from django.db import connection
from django.test import TransactionTestCase, override_settings
from rest_framework.test import APIClient

from auditoria.models import Auditoria
from contas.autenticacao import emitir
from contas.cenarios import HASH_DE_TESTE, carregar
from contas.models import Usuario

from .abertura import abrir_chamado
from .cenarios import CenarioChamados
from .models import Acompanhamento, Categoria


class TestesAcompanhamento(CenarioChamados):
    def test_escopo_e_autoria(self):
        publico = self.abrir()
        privado = self.abrir(publico=False)
        rota = f"/api/v1/chamados/{publico.pk}/acompanhamento/"
        lista = "/api/v1/chamados/?acompanhados=true"
        self.assertEqual(
            self.client.put(f"/api/v1/chamados/{privado.pk}/acompanhamento/").status_code, 404
        )
        for conta, codigo in [(self.obras, 403), (self.caio, 404), (self.bia, 204)]:
            self.conectar(conta)
            self.assertEqual(self.client.put(rota).status_code, codigo)
        self.assertEqual(self.client.get(lista).data["count"], 1)
        self.assertEqual(self.client.get("/api/v1/chamados/?meus=true").data["count"], 0)
        self.client.patch("/api/v1/contas/eu/", {"prefeitura_id": self.goiania.pk}, format="json")
        self.assertEqual(self.client.get(lista).data["count"], 0)
        self.assertTrue(Acompanhamento.objects.get().ativo)


@override_settings(PASSWORD_HASHERS=HASH_DE_TESTE)
class DisputaAcompanhamento(TransactionTestCase):
    def test_put_simultaneo(self):
        carregar()
        ana = Usuario.objects.get(email="ana@example.org")
        chamado = abrir_chamado(
            ana,
            titulo="Buraco",
            descricao="Faixa",
            categoria_id=Categoria.objects.get(nome="Pavimentação").pk,
            publico=True,
            localizacao={"endereco": "Rua A"},
        )
        rota = f"/api/v1/chamados/{chamado.pk}/acompanhamento/"
        acesso = emitir(ana)["acesso"]
        barreira = Barrier(2, timeout=10)

        def cliente():
            api = APIClient()
            api.credentials(HTTP_AUTHORIZATION=f"Bearer {acesso}")
            return api

        def seguir():
            try:
                barreira.wait()
                return cliente().put(rota).status_code
            finally:
                connection.close()

        with ThreadPoolExecutor(max_workers=2) as executor:
            respostas = [executor.submit(seguir) for _ in range(2)]
            self.assertEqual([r.result() for r in respostas], [204, 204])
        for _ in range(2):
            self.assertEqual(cliente().delete(rota).status_code, 204)
            self.assertFalse(Acompanhamento.objects.get().ativo)
        self.assertEqual(cliente().put(rota).status_code, 204)
        self.assertTrue(Acompanhamento.objects.get().ativo)
        eventos = Auditoria.objects.filter(entidade_tipo="acompanhamento").order_by("pk")
        self.assertEqual(
            list(eventos.values_list("acao", flat=True)), ["INSERT", "UPDATE", "UPDATE"]
        )
        self.assertEqual(
            eventos.filter(usuario=ana, entidade_id=f"{ana.pk}:{chamado.pk}").count(), 3
        )
