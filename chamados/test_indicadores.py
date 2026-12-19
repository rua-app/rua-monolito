from datetime import UTC, datetime

from auditoria.contexto import autoria

from .cenarios import CenarioChamados
from .encaminhamento import atribuir_categoria
from .models import Categoria, Chamado


class TestesIndicadores(CenarioChamados):
    rota = "/api/v1/indicadores/municipio/"
    periodo = {"inicio": "2026-12-01", "fim": "2026-12-31"}

    def test_somas_e_meia_noite(self):
        with autoria(self.admin.pk):
            terceira = Categoria.objects.create(nome="Sinalização")
        with autoria(self.admin.pk):
            atribuir_categoria(self.aparecida.pk, terceira.pk, self.obras.pk)
        for i, categoria in enumerate([terceira, self.residuos, self.pavimentacao, terceira]):
            local = {"endereco": "Rua A"}
            if i:
                local["bairro"] = "Centro"
            chamado = self.abrir(categoria_id=categoria.pk, publico=bool(i), localizacao=local)
            data = (
                datetime(2026, 12, 1, 3, tzinfo=UTC)
                if i < 3
                else datetime(2027, 1, 1, 2, 59, 59, tzinfo=UTC)
            )
            with autoria(self.admin.pk):
                Chamado.objects.filter(pk=chamado.pk).update(criado_em=data)
        for _ in range(2):
            self.abrir(self.caio)
        with autoria(self.admin.pk):
            Chamado.objects.filter(cidadao_id=self.caio.pk).update(criado_em=data)
        fora = self.abrir()
        with autoria(self.admin.pk):
            Chamado.objects.filter(pk=fora.pk).update(criado_em=datetime(2027, 1, 1, 3, tzinfo=UTC))
        self.conectar(self.aparecida)
        dados = self.client.get(self.rota, self.periodo).data
        self.assertEqual(dados["total"], 4)
        self.assertEqual(len(dados["por_categoria"]), 3)
        for chave in ["por_dia", "por_categoria", "por_bairro"]:
            self.assertEqual(sum(item["total"] for item in dados[chave]), 4)
        self.assertIn({"bairro": "Não informado", "total": 1}, dados["por_bairro"])
        self.assertNotIn("Rua A", str(dados))

    def test_intervalo_e_perfil(self):
        self.conectar(self.ana)
        self.assertEqual(self.client.get(self.rota, self.periodo).status_code, 403)
        self.conectar(self.aparecida)
        self.assertEqual(self.client.get(self.rota, self.periodo).data["total"], 0)
        for extra in [{"inicio": "2027-01-01"}, {"prefeitura_id": 1}, {"fim": "erro"}]:
            self.assertEqual(self.client.get(self.rota, self.periodo | extra).status_code, 400)
