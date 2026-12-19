from datetime import timedelta

from django.db import connection
from django.test.utils import CaptureQueriesContext
from django.utils import timezone

from auditoria.contexto import autoria

from .cenarios import CenarioChamados
from .consultas import visiveis_para
from .models import Chamado

ROTA = "/api/v1/chamados/"


class TestesConsulta(CenarioChamados):
    def setUp(self):
        self.publico = self.abrir()
        self.privado = self.abrir(publico=False)

    def detalhe(self, objeto):
        return self.client.get(f"{ROTA}{objeto.pk}/")

    def test_matriz_de_acesso_a_lista_total_e_detalhe(self):
        for conta, total in [
            (self.ana, 2),
            (self.bia, 1),
            (self.caio, 0),
            (self.aparecida, 2),
            (self.goiania, 0),
            (self.obras, 2),
            (self.limpeza, 0),
            (self.vias, 0),
            (self.admin, 0),
        ]:
            with self.subTest(conta=conta.pk):
                self.conectar(conta)
                dados = self.client.get(ROTA).data
                self.assertEqual(dados["count"], total)
                self.assertEqual(len(dados["results"]), total)
                self.assertEqual(self.detalhe(self.publico).status_code, 200 if total else 404)
                self.assertEqual(self.detalhe(self.privado).status_code, 200 if total == 2 else 404)
        self.client.credentials()
        self.assertEqual(self.client.get(ROTA).status_code, 401)
        self.assertEqual(self.detalhe(self.publico).status_code, 401)

    def test_atualiza_residencia_ate_para_autor_e_consulta_ja_construida(self):
        self.conectar(self.ana)
        consulta = visiveis_para(self.ana)
        self.assertEqual(consulta.count(), 2)
        mudanca = self.client.patch(
            "/api/v1/contas/eu/", {"prefeitura_id": self.goiania.pk}, format="json"
        )
        self.assertEqual(mudanca.status_code, 200)
        self.assertEqual(consulta.count(), 0)
        self.assertEqual(self.client.get(ROTA, {"meus": "true"}).data["count"], 0)
        self.assertEqual(self.detalhe(self.publico).status_code, 404)
        self.assertEqual(self.detalhe(self.privado).status_code, 404)
        self.conectar(self.aparecida)
        self.assertEqual(self.client.get(ROTA).data["count"], 2)

    def test_filtros_e_paginacao_so_restringem(self):
        self.abrir(self.caio)
        da_bia = self.abrir(self.bia, categoria_id=self.residuos.pk)
        for filtros, total in [
            ({"categoria": self.pavimentacao.pk}, 1),
            ({"secretaria": self.obras.pk}, 1),
            ({"secretaria": self.vias.pk}, 0),
            ({"status": "EM_ANALISE", "meus": "true"}, 1),
            ({"inicio": timezone.localdate() + timedelta(days=1)}, 0),
            ({"fim": timezone.localdate() - timedelta(days=1)}, 0),
        ]:
            self.assertEqual(self.client.get(ROTA, filtros).data["count"], total)
        dados = self.client.get(ROTA, {"tamanho": 1}).data
        self.assertEqual(dados["count"], 2)
        self.assertEqual(dados["results"][0]["id"], da_bia.pk)
        self.assertNotIn("localizacao", dados["results"][0])
        self.assertNotIn("descricao", dados["results"][0])
        self.assertEqual(self.client.get(ROTA, {"page": 3, "tamanho": 1}).status_code, 404)
        for filtro in (
            {"prefeitura_id": self.goiania.pk},
            {"meus": "talvez"},
            {"status": "INVALIDO"},
            {"inicio": "2026-01-02", "fim": "2026-01-01"},
        ):
            self.assertEqual(self.client.get(ROTA, filtro).status_code, 400)

    def test_detalhe_enxuto_sem_dados_do_autor(self):
        self.conectar(self.bia)
        dados = self.detalhe(self.publico).data
        self.assertEqual(dados["localizacao"]["endereco"], "Rua A, 120")
        self.assertEqual(dados["descricao"], self.publico.descricao)
        self.assertFalse({"autor", "cidadao_id", "email", "nome", "google_sub"} & dados.keys())
        self.assertEqual(self.detalhe(self.privado).data, self.client.get(ROTA + "999999/").data)

    def test_ordem_estavel_e_quantidade_de_consultas_constante(self):
        with CaptureQueriesContext(connection) as poucas:
            self.client.get(ROTA)
        for _ in range(4):
            self.abrir()
        with autoria(self.admin.pk):
            Chamado.objects.update(criado_em=self.publico.criado_em)
        with CaptureQueriesContext(connection) as varias:
            dados = self.client.get(ROTA).data
        self.assertEqual(len(poucas), len(varias))
        ids = [item["id"] for item in dados["results"]]
        self.assertEqual(ids, sorted(ids, reverse=True))
