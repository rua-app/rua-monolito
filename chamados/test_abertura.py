from unittest.mock import patch

from django.db import IntegrityError, transaction
from django.db.models.deletion import ProtectedError

from auditoria.contexto import autoria

from .cenarios import CenarioChamados
from .encaminhamento import atribuir_categoria
from .models import Chamado, Localizacao, SecretariaCategoria

ROTA = "/api/v1/chamados/"


class TestesAbertura(CenarioChamados):
    def enviar(self, **campos):
        return self.client.post(ROTA, self.dados_abertura(**campos), format="json")

    def test_abertura_por_endereco_e_cep_com_zero(self):
        self.conectar(self.ana)
        resposta = self.enviar(localizacao={"endereco": " Rua A, 120 ", "cep": "01234567"})
        self.assertEqual(resposta.status_code, 201)
        chamado = Chamado.objects.get()
        self.assertEqual(
            resposta.data,
            {"id": chamado.pk, "status": "EM_ANALISE", "secretaria_id": self.obras.pk},
        )
        self.assertEqual(chamado.cidadao_id, self.ana.pk)
        self.assertEqual(chamado.localizacao.cep, "01234567")
        self.assertEqual(chamado.localizacao.endereco, "Rua A, 120")
        self.assertIsNone(chamado.localizacao.latitude)
        self.assertIsNone(chamado.localizacao.longitude)
        with self.assertRaises(ProtectedError):
            chamado.localizacao.delete()

    def test_coordenadas_validas_nos_limites_e_par_obrigatorio_no_banco(self):
        for latitude, longitude in [(-90, -180), (90, 180), (0, 0)]:
            chamado = self.abrir(
                localizacao={
                    "endereco": "Av. Central",
                    "latitude": latitude,
                    "longitude": longitude,
                }
            )
            self.assertEqual(chamado.localizacao.latitude, latitude)
        for campos in (
            {"latitude": None},
            {"longitude": None},
            {"latitude": 91},
            {"longitude": -181},
        ):
            with self.assertRaises(IntegrityError), transaction.atomic():
                Localizacao.objects.filter(pk=chamado.localizacao_id).update(**campos)

    def test_localizacao_invalida_e_limites(self):
        self.conectar(self.ana)
        for campos in [
            {"latitude": 0},
            {"longitude": 1},
            {"endereco": " "},
            {"cep": "1234567"},
            {"cep": "1234567a"},
            {"bairro": "B" * 101},
            {"referencia": "R" * 256},
            {"latitude": -91, "longitude": 1},
            {"latitude": 0, "longitude": 181},
        ]:
            dados = {"endereco": "Rua A"} | campos
            self.assertEqual(self.enviar(localizacao=dados).status_code, 400)
        self.assertEqual(self.enviar(titulo="x" * 161).status_code, 400)
        self.assertFalse(Localizacao.objects.exists())

    def test_recusa_autoria_destino_e_estado_forjados(self):
        self.assertEqual(self.enviar().status_code, 401)
        self.conectar(self.obras)
        self.assertEqual(self.enviar().status_code, 403)
        self.conectar(self.caio)
        for campo in ("cidadao_id", "autor", "secretaria_id", "prefeitura_id", "status"):
            self.assertEqual(self.enviar(**{campo: 1}).status_code, 400)
        for categoria in (self.residuos.pk, 999999):
            self.assertEqual(self.enviar(categoria_id=categoria).status_code, 400)
        self.assertFalse(Chamado.objects.exists())
        self.assertFalse(Localizacao.objects.exists())

    def test_falha_depois_de_inserir_localizacao_desfaz_operacao(self):
        self.conectar(self.ana)

        def falhar(**kwargs):
            self.assertTrue(Localizacao.objects.filter(pk=kwargs["localizacao"].pk).exists())
            raise RuntimeError("Interrupção simulada")

        with (
            patch.object(Chamado.objects, "create", side_effect=falhar),
            self.assertRaises(RuntimeError),
        ):
            self.enviar()
        self.assertFalse(Localizacao.objects.exists())
        self.assertFalse(Chamado.objects.exists())

    def test_troca_de_cobertura_preserva_destino_original(self):
        anterior = self.abrir()
        with transaction.atomic():
            type(self.aparecida.prefeitura).objects.select_for_update().get(pk=self.aparecida.pk)
            with autoria(self.admin.pk):
                SecretariaCategoria.objects.get(pk=(self.obras.pk, self.pavimentacao.pk)).delete()
                atribuir_categoria(self.aparecida.pk, self.pavimentacao.pk, self.limpeza.pk)
        novo = self.abrir()
        anterior.refresh_from_db()
        self.assertEqual(anterior.secretaria_id, self.obras.pk)
        self.assertEqual(novo.secretaria_id, self.limpeza.pk)
