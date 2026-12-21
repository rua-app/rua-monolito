from unittest.mock import patch

from django.core.exceptions import ValidationError

from auditoria.contexto import autoria

from .cenarios import CenarioChamados
from .models import SecretariaCategoria


class TestesCatalogo(CenarioChamados):
    def setUp(self):
        self.rota = (
            f"/api/v1/prefeituras/{self.aparecida.pk}"
            f"/categorias/{self.pavimentacao.pk}/responsavel/"
        )
        self.conectar(self.aparecida)

    def definir(self, conta):
        return self.client.put(self.rota, {"secretaria_id": conta.pk}, format="json")

    def test_catalogo_global(self):
        rota = "/api/v1/categorias/"
        dados = {"nome": "Água", "descricao": "Vazamentos"}
        self.assertEqual(
            self.client.patch(
                rota + str(self.pavimentacao.pk) + "/", dados, format="json"
            ).status_code,
            403,
        )
        self.conectar(self.admin)
        resposta = self.client.post(rota, dados, format="json")
        self.assertEqual(resposta.status_code, 201)
        self.assertEqual(self.client.post(rota, dados, format="json").status_code, 400)
        self.assertEqual(
            self.client.patch(
                rota + str(resposta.data["id"]) + "/", {"ativo": False}, format="json"
            ).status_code,
            200,
        )

    def test_troca_e_remocao(self):
        anterior = self.abrir()
        self.conectar(self.aparecida)
        for _ in range(2):
            self.assertEqual(self.definir(self.limpeza).status_code, 200)
        self.assertEqual(SecretariaCategoria.objects.filter(categoria=self.pavimentacao).count(), 2)
        self.assertEqual(self.abrir().secretaria_id, self.limpeza.pk)
        anterior.refresh_from_db()
        self.assertEqual(anterior.secretaria_id, self.obras.pk)
        self.conectar(self.admin)
        self.assertEqual(self.client.delete(self.rota).status_code, 204)
        self.assertFalse(self.client.get(self.rota).data["disponivel"])
        self.conectar(self.ana)
        self.assertEqual(
            self.client.post("/api/v1/chamados/", self.dados_abertura(), format="json").status_code,
            400,
        )

    def test_reversao_e_isolamento(self):
        with patch(
            "chamados.encaminhamento.SecretariaCategoria.objects.create",
            side_effect=ValidationError("Falha"),
        ):
            self.assertEqual(self.definir(self.limpeza).status_code, 400)
        self.assertEqual(self.definir(self.vias).status_code, 400)
        self.limpeza.is_active = False
        with autoria(self.admin.pk):
            self.limpeza.save()
        self.assertEqual(self.definir(self.limpeza).status_code, 400)
        self.assertEqual(self.client.get(self.rota).data["secretaria_id"], self.obras.pk)
        self.conectar(self.goiania)
        self.assertEqual(self.definir(self.vias).status_code, 404)

    def test_formulario_de_categoria_preserva_padrao_ativo(self):
        self.conectar(self.admin)
        rota = "/api/v1/categorias/"
        for nome, extra, esperado in [("Água", {}, True), ("Luz", {"ativo": "false"}, False)]:
            with self.subTest(nome=nome):
                dados = {"nome": nome, "descricao": "Manutenção"} | extra
                resposta = self.client.post(rota, dados, format="multipart")
                self.assertEqual(resposta.status_code, 201)
                self.assertIs(resposta.data["ativo"], esperado)

    def test_consultas_da_troca_e_listagem(self):
        from django.db import connection
        from django.test.utils import CaptureQueriesContext

        with CaptureQueriesContext(connection) as troca:
            self.assertEqual(self.definir(self.limpeza).status_code, 200)
        leituras = [q for q in troca if q["sql"].startswith("SELECT")]
        self.assertLessEqual(len(leituras), 9)
        for _ in range(4):
            self.abrir()
        custos = []
        for tamanho in (1, 4):
            with CaptureQueriesContext(connection) as pagina:
                resposta = self.client.get("/api/v1/chamados/", {"tamanho": tamanho})
                self.assertEqual(len(resposta.data["results"]), tamanho)
            custos.append(len(pagina))
        self.assertLessEqual(max(custos), 3)
        self.assertEqual(*custos)

    def test_categoria_inativa_preserva_responsavel(self):
        with autoria(self.admin.pk):
            self.pavimentacao.ativo = False
            self.pavimentacao.save()
        self.assertEqual(self.definir(self.limpeza).status_code, 400)
        self.assertEqual(self.client.get(self.rota).data["secretaria_id"], self.obras.pk)
