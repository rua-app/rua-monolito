from django.utils import timezone

from auditoria.contexto import autoria
from contas.models import Usuario
from notificacoes.servicos import destinatarios

from .cenarios import CenarioChamados
from .consultas import visiveis_para

BASE = "/api/v1/chamados/"


class MatrizMunicipal(CenarioChamados):
    def ponto(self, autor, publico=True):
        return self.abrir(
            autor, publico=publico, localizacao={"endereco": "Rua A", "latitude": 0, "longitude": 0}
        )

    def conferir(self, esperados):
        for rota in (BASE, BASE + "mapa/"):
            ids = []
            for numero in range(1, max(1, len(esperados)) + 1):
                resposta = self.client.get(rota, {"page": numero, "tamanho": 1})
                self.assertEqual(resposta.status_code, 200)
                pagina = resposta.data
                self.assertEqual(pagina["count"], len(esperados))
                ids.extend(item["id"] for item in pagina["results"])
            self.assertCountEqual(ids, esperados)
        for pk in self.todos:
            self.assertEqual(
                self.client.get(f"{BASE}{pk}/").status_code, 200 if pk in esperados else 404
            )

    def test_paginas_e_residencia_na_mesma_sessao(self):
        a, b, c, d = self.todos = [
            self.ponto(u, p).pk
            for u, p in ((self.ana, True), (self.ana, False), (self.caio, True), (self.caio, False))
        ]
        for conta, ids in [
            (self.ana, [a, b]),
            (self.bia, [a]),
            (self.caio, [c, d]),
            (self.aparecida, [a, b]),
            (self.goiania, [c, d]),
            (self.obras, [a, b]),
            (self.limpeza, []),
            (self.vias, [c, d]),
            (self.admin, []),
        ]:
            with self.subTest(perfil=conta.pk):
                self.conectar(conta)
                self.conferir(ids)
        self.conectar(self.ana)
        self.assertEqual(
            self.client.patch(
                "/api/v1/contas/eu/", {"prefeitura_id": self.goiania.pk}, format="json"
            ).status_code,
            200,
        )
        self.conferir([c])
        self.conectar(self.aparecida)
        self.conferir([a, b])
        self.conectar(self.bia)
        with autoria(self.admin.pk):
            Usuario.objects.filter(pk=self.bia.pk).update(is_active=False)
        for _ in range(2):
            for rota in (BASE, BASE + "mapa/"):
                self.assertEqual(self.client.get(rota).status_code, 401)
            self.client.credentials()

    def test_destinatarios_e_visibilidade(self):
        aberto = self.abrir()
        privado = self.abrir(publico=False)
        for pessoa in (self.ana, self.bia):
            self.conectar(pessoa)
            self.assertEqual(self.client.put(f"{BASE}{aberto.pk}/acompanhamento/").status_code, 204)

        def conferir():
            for chamado in (aberto, privado):
                esperados = [
                    p.pk
                    for p in (self.ana, self.bia)
                    if (chamado.publico or p.pk == chamado.cidadao_id)
                    and visiveis_para(p).filter(pk=chamado.pk).exists()
                ]
                self.assertCountEqual(
                    destinatarios(chamado).values_list("pk", flat=True), esperados
                )

        conferir()
        self.assertEqual(
            self.client.patch(
                "/api/v1/contas/eu/", {"prefeitura_id": self.goiania.pk}, format="json"
            ).status_code,
            200,
        )
        conferir()
        with autoria(self.admin.pk):
            Usuario.objects.filter(pk=self.ana.pk).update(is_active=False)
        conferir()

    def test_agregados_sem_dados_individuais(self):
        chamado = self.ponto(self.ana, False)
        dia = timezone.localdate(chamado.criado_em).isoformat()
        periodo = {"inicio": dia, "fim": dia}
        self.conectar(self.admin)
        self.todos = [chamado.pk]
        self.conferir([])
        geral = self.client.get("/api/v1/indicadores/plataforma/", periodo).data
        self.assertEqual(
            set(geral),
            {"count", "next", "previous", "results", "total_prefeituras", "total_chamados"},
        )
        for item in geral["results"]:
            self.assertEqual(set(item), {"id", "municipio", "uf", "ativa", "total"})
        grupos = {"por_dia": "dia", "por_categoria": "nome_categoria", "por_bairro": "bairro"}
        for usuario, rota in (
            (self.admin, f"municipios/{self.aparecida.pk}"),
            (self.aparecida, "municipio"),
        ):
            self.conectar(usuario)
            dados = self.client.get(f"/api/v1/indicadores/{rota}/", periodo).data
            self.assertEqual(set(dados), {"total", *grupos})
            self.assertEqual(dados["total"], 1)
            for grupo, chave in grupos.items():
                self.assertEqual(set(dados[grupo][0]), {chave, "total"})
