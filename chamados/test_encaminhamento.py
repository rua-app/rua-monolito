from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

from django.core.exceptions import ValidationError
from django.db import IntegrityError, connection, transaction
from django.test import TransactionTestCase, override_settings

from auditoria.contexto import autoria
from contas.cenarios import HASH_DE_TESTE, carregar
from contas.models import Prefeitura

from .cenarios import CenarioCategorias
from .encaminhamento import atribuir_categoria, resolver_secretaria
from .models import Categoria, SecretariaCategoria

CATEGORIAS = "/api/v1/categorias/"


class TestesEncaminhamento(CenarioCategorias):
    def test_carga_repetida_e_destinos_distintos_com_mesmo_catalogo(self):
        carregar()
        self.assertEqual(Categoria.objects.count(), 2)
        self.assertEqual(SecretariaCategoria.objects.count(), 3)
        for cidade, equipe in [(self.aparecida, self.obras), (self.goiania, self.vias)]:
            self.assertEqual(resolver_secretaria(cidade.pk, self.pavimentacao.pk).pk, equipe.pk)
        with autoria(self.admin.pk):
            atribuir_categoria(self.goiania.pk, self.residuos.pk, self.vias.pk)
        self.assertEqual(self.vias.secretaria.coberturas.count(), 2)
        with self.assertRaises(IntegrityError), transaction.atomic():
            SecretariaCategoria.objects.create(secretaria_id=self.vias.pk, categoria=self.residuos)

    def test_opcoes_exclusivas_do_municipio_da_sessao(self):
        self.assertEqual(self.client.get(CATEGORIAS).status_code, 401)
        self.conectar(self.ana)
        self.assertEqual(self.client.get(CATEGORIAS).data["count"], 2)
        self.conectar(self.caio)
        resposta = self.client.get(CATEGORIAS, {"prefeitura_id": self.aparecida.pk})
        self.assertEqual(resposta.data["count"], 1)
        self.assertEqual(resposta.data["results"][0]["nome"], "Pavimentação")
        self.conectar(self.vias)
        self.assertEqual(self.client.get(CATEGORIAS).status_code, 403)

    def test_sem_cobertura_ou_orgao_inativo(self):
        self.conectar(self.caio)
        with self.assertRaises(ValidationError):
            resolver_secretaria(self.goiania.pk, self.residuos.pk)
        with self.assertRaises(ValidationError):
            atribuir_categoria(self.goiania.pk, self.residuos.pk, self.obras.pk)
        for objeto in [self.vias, self.goiania, self.pavimentacao]:
            campo = "ativo" if isinstance(objeto, Categoria) else "is_active"
            consulta = type(objeto).objects.filter(pk=objeto.pk)
            with autoria(self.admin.pk):
                consulta.update(**{campo: False})
            self.assertEqual(self.client.get(CATEGORIAS).data["count"], 0)
            with self.assertRaises(ValidationError):
                resolver_secretaria(self.goiania.pk, self.pavimentacao.pk)
            with self.assertRaises(ValidationError):
                atribuir_categoria(self.goiania.pk, self.pavimentacao.pk, self.vias.pk)
            with autoria(self.admin.pk):
                consulta.update(**{campo: True})

    def test_ambiguidade_explicita_em_dados_inconsistentes(self):
        with autoria(self.admin.pk):
            SecretariaCategoria.objects.create(
                secretaria_id=self.limpeza.pk, categoria=self.pavimentacao
            )
        with self.assertRaisesMessage(ValidationError, "ambígua"):
            resolver_secretaria(self.aparecida.pk, self.pavimentacao.pk)
        self.conectar(self.ana)
        self.assertEqual(self.client.get(CATEGORIAS).data["count"], 1)


@override_settings(PASSWORD_HASHERS=HASH_DE_TESTE)
class DisputaCobertura(TransactionTestCase):
    def test_uma_atribuicao_por_municipio_com_conexoes_independentes(self):
        carregar()
        cidade = Prefeitura.objects.get(municipio="Aparecida de Goiânia")
        with autoria(cidade.pk):
            categoria = Categoria.objects.create(nome="Parques")
        equipes = list(cidade.secretarias.values_list("pk", flat=True))
        barreira = Barrier(2, timeout=10)

        def atribuir(equipe):
            try:
                connection.ensure_connection()
                barreira.wait()
                with autoria(cidade.pk):
                    atribuir_categoria(cidade.pk, categoria.pk, equipe)
                return True
            except ValidationError:
                return False
            finally:
                connection.close()

        with ThreadPoolExecutor(max_workers=2) as executor:
            self.assertCountEqual(executor.map(atribuir, equipes), [True, False])
        self.assertEqual(categoria.coberturas.count(), 1)
