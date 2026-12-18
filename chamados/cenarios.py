from contas.cenarios import CenarioMunicipal

from .models import Categoria


class CenarioCategorias(CenarioMunicipal):
    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()
        cls.pavimentacao = Categoria.objects.get(nome="Pavimentação")
        cls.residuos = Categoria.objects.get(nome="Limpeza urbana")
