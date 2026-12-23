from contas.cenarios import CenarioMunicipal

from .models import Categoria


class CenarioCategorias(CenarioMunicipal):
    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()
        cls.pavimentacao = Categoria.objects.get(nome="Pavimentação")
        cls.residuos = Categoria.objects.get(nome="Limpeza urbana")


class CenarioChamados(CenarioCategorias):
    def dados_abertura(self, **campos):
        return {
            "titulo": "Buraco na pista",
            "descricao": "Após a faixa de pedestres",
            "categoria_id": self.pavimentacao.pk,
            "publico": True,
            "localizacao": {"endereco": "Rua A, 120"},
        } | campos

    def abrir(self, autor=None, **campos):
        from .models import Chamado

        self.conectar(autor or self.ana)
        resposta = self.client.post(
            "/api/v1/chamados/", self.dados_abertura(**campos), format="json"
        )
        self.assertEqual(resposta.status_code, 201, resposta.data)
        return Chamado.objects.get(pk=resposta.data["id"])
