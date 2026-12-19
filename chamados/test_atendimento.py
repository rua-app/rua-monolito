from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

from django.db import connection
from django.test import TransactionTestCase, override_settings
from rest_framework.test import APIClient

from auditoria.contexto import autoria
from contas.autenticacao import emitir
from contas.cenarios import HASH_DE_TESTE, carregar
from contas.models import Usuario

from .abertura import abrir_chamado
from .atendimento import ConflitoDeStatus, alterar_status
from .cenarios import CenarioChamados
from .models import Categoria, Chamado, Etapa


class TestesAtendimento(CenarioChamados):
    def setUp(self):
        self.chamado = self.abrir()
        self.detalhe = f"/api/v1/chamados/{self.chamado.pk}/"
        self.etapas = self.detalhe + "etapas/"
        self.status = self.detalhe + "status/"

    def mudar(self, status):
        return self.client.patch(self.status, {"status": status}, format="json")

    def registrar(self, descricao=" Vistoria realizada "):
        return self.client.post(self.etapas, {"descricao": descricao}, format="json")

    def test_fluxo_completo_em_duas_cidades_e_mudanca_do_autor(self):
        self.conectar(self.caio)
        self.assertEqual(self.client.get(self.detalhe).status_code, 404)
        self.conectar(self.obras)
        self.assertEqual(self.mudar("ABERTO").data["status"], "ABERTO")
        visita = self.registrar()
        self.assertEqual(visita.status_code, 201)
        self.assertEqual(visita.data["descricao"], "Vistoria realizada")
        self.assertEqual(Etapa.objects.get().autor_id, self.obras.pk)
        link = f"/api/v1/etapas/{visita.data['id']}/"
        self.conectar(self.ana)
        self.assertEqual(self.client.get(self.detalhe).data["status"], "ABERTO")
        self.assertEqual(self.client.get(link).data, visita.data)
        self.conectar(self.aparecida)
        self.assertEqual(self.mudar("FECHADO").status_code, 200)
        self.conectar(self.ana)
        self.assertEqual(self.client.get(self.detalhe).data["status"], "FECHADO")
        mudanca = self.client.patch(
            "/api/v1/contas/eu/", {"prefeitura_id": self.goiania.pk}, format="json"
        )
        self.assertEqual(mudanca.status_code, 200)
        for rota in (self.detalhe, self.etapas, link):
            self.assertEqual(self.client.get(rota).status_code, 404)
        self.conectar(self.aparecida)
        self.assertEqual(self.client.get(self.detalhe).data["status"], "FECHADO")
        self.assertEqual(self.client.get(self.etapas).data["count"], 1)
        self.assertEqual(self.client.get(link).status_code, 200)

    def test_escrita_apenas_pela_equipe_responsavel(self):
        for conta, esperado in [
            (self.ana, 403),
            (self.bia, 403),
            (self.goiania, 404),
            (self.limpeza, 404),
            (self.admin, 404),
            (self.vias, 404),
        ]:
            self.conectar(conta)
            self.assertEqual(self.mudar("ABERTO").status_code, esperado)
            self.assertEqual(self.registrar().status_code, esperado)
        self.assertFalse(Etapa.objects.exists())
        self.assertEqual(Chamado.objects.get().status, "EM_ANALISE")

    def test_fechado_recusa_destino_nulo_no_servico(self):
        self.conectar(self.obras)
        self.assertEqual(self.mudar("ABERTO").status_code, 200)
        self.assertEqual(self.mudar("FECHADO").status_code, 200)
        with self.assertRaises(ConflitoDeStatus):
            alterar_status(self.obras, self.chamado.pk, None)
        self.chamado.refresh_from_db()
        self.assertEqual(self.chamado.status, "FECHADO")

    def test_transicoes_invalidas_e_repetidas_em_conflito(self):
        self.conectar(self.obras)
        conflito = self.mudar("FECHADO")
        self.assertEqual(conflito.status_code, 409)
        self.assertIn("Transição", conflito.data["erro"])
        self.assertEqual(self.mudar("ABERTO").status_code, 200)
        for destino in ["EM_ANALISE", "ABERTO"]:
            self.assertEqual(self.mudar(destino).status_code, 409)
        self.assertEqual(self.mudar("DESCONHECIDO").status_code, 400)
        self.assertEqual(Chamado.objects.get().status, "ABERTO")

    def test_etapas_ordenadas_sem_alterar_estado_e_autoria_protegida(self):
        self.conectar(self.aparecida)
        self.assertEqual(self.registrar("   ").status_code, 400)
        for campo in ["autor_id", "chamado_id", "status"]:
            dados = {"descricao": "Teste", campo: 1}
            self.assertEqual(self.client.post(self.etapas, dados, format="json").status_code, 400)
        primeira = self.registrar("Primeira").data
        segunda = self.registrar("Segunda").data
        with autoria(self.admin.pk):
            Etapa.objects.update(criado_em=self.chamado.criado_em)
        self.conectar(self.bia)
        etapas = self.client.get(self.etapas).data["results"]
        self.assertEqual([e["id"] for e in etapas], [primeira["id"], segunda["id"]])
        self.assertEqual(Chamado.objects.get().status, "EM_ANALISE")
        privado = self.abrir(publico=False)
        self.conectar(self.obras)
        rota = f"/api/v1/chamados/{privado.pk}/etapas/"
        etapa = self.client.post(rota, {"descricao": "Detalhes"}, format="json")
        self.conectar(self.bia)
        self.assertEqual(self.client.get(rota).status_code, 404)
        self.assertEqual(self.client.get(f"/api/v1/etapas/{etapa.data['id']}/").status_code, 404)


@override_settings(PASSWORD_HASHERS=HASH_DE_TESTE)
class DisputaAtendimento(TransactionTestCase):
    def test_duas_transicoes_simultaneas_so_uma_muda_o_registro(self):
        carregar()
        ana = Usuario.objects.get(email="ana@example.org")
        equipe = Usuario.objects.get(email="obras@example.org")
        chamado = abrir_chamado(
            ana,
            titulo="Buraco",
            descricao="Faixa",
            categoria_id=Categoria.objects.get(nome="Pavimentação").pk,
            publico=True,
            localizacao={"endereco": "Rua A"},
        )
        acesso = emitir(equipe)["acesso"]
        barreira = Barrier(2, timeout=10)

        def mudar():
            try:
                cliente = APIClient()
                cliente.credentials(HTTP_AUTHORIZATION=f"Bearer {acesso}")
                barreira.wait()
                return cliente.patch(
                    f"/api/v1/chamados/{chamado.pk}/status/", {"status": "ABERTO"}, format="json"
                ).status_code
            finally:
                connection.close()

        with ThreadPoolExecutor(max_workers=2) as executor:
            operacoes = [executor.submit(mudar) for _ in range(2)]
            self.assertCountEqual([o.result() for o in operacoes], [200, 409])
        chamado.refresh_from_db()
        self.assertEqual(chamado.status, "ABERTO")
