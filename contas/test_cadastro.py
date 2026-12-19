from django.core.cache import cache

from auditoria.contexto import autoria

from .cenarios import SENHA, CenarioMunicipal
from .models import Cidadao, Usuario

CADASTRO = "/api/v1/cidadaos/"
CONTA = "/api/v1/contas/eu/"


class TestesCadastro(CenarioMunicipal):
    def setUp(self):
        self.dados = {
            "nome": " Célia ",
            "email": " CELIA@Example.Org ",
            "senha": SENHA,
            "prefeitura_id": self.aparecida.pk,
        }

    def test_cadastro_normalizado_entrada_e_mudanca_na_mesma_sessao(self):
        self.addCleanup(cache.clear)
        resultado = self.client.post(CADASTRO, self.dados, format="json")
        self.assertEqual(resultado.status_code, 201)
        self.assertEqual(resultado.data["perfil"], "cidadao")
        self.assertEqual(resultado.data["nome"], "Célia")
        self.assertEqual(resultado.data["email"], "celia@example.org")
        self.assertNotIn("senha", resultado.data)
        entrada = self.client.post(
            "/api/v1/autenticacao/entrar/",
            {"email": "celia@example.org", "senha": SENHA},
            format="json",
        )
        self.assertEqual(entrada.status_code, 200)
        self.client.credentials(HTTP_AUTHORIZATION="Bearer " + entrada.data["acesso"])
        dados = {"nome": "Célia Silva", "prefeitura_id": self.goiania.pk}
        alterada = self.client.patch(CONTA, dados, format="json")
        self.assertEqual(alterada.status_code, 200)
        self.assertEqual(alterada.data["nome"], dados["nome"])
        self.assertEqual(alterada.data["prefeitura"]["id"], self.goiania.pk)
        self.assertEqual(self.client.get(CONTA).data, alterada.data)

    def test_municipios_publicos_paginados_e_busca_parcial(self):
        dados = self.client.get("/api/v1/municipios/?busca=Goi&tamanho=1").data
        self.assertEqual(dados["count"], 2)
        self.assertIsNotNone(dados["next"])
        self.assertEqual(
            dados["results"],
            [{"id": self.aparecida.pk, "municipio": "Aparecida de Goiânia", "uf": "GO"}],
        )
        with autoria(self.admin.pk):
            Usuario.objects.filter(pk=self.goiania.pk).update(is_active=False)
        self.assertEqual(self.client.get("/api/v1/municipios/").data["count"], 1)

    def test_cadastro_invalido_sem_registros_parciais(self):
        with autoria(self.admin.pk):
            Usuario.objects.filter(pk=self.goiania.pk).update(is_active=False)
        for dados in (
            {"email": " ANA@EXAMPLE.ORG "},
            {"senha": "12345678"},
            {"senha": "   "},
            {"prefeitura_id": self.goiania.pk},
            {"prefeitura_id": 999999},
            {"prefeitura_id": 2**70},
            {"nome": " "},
            {"perfil": "administrador"},
            {"ativo": True},
            {"is_staff": True},
            {"google_sub": "forjado"},
            {"usuario_id": self.bia.pk},
            {"cpf": "qualquer"},
        ):
            with self.subTest(campos=list(dados)):
                resposta = self.client.post(CADASTRO, self.dados | dados, format="json")
                self.assertEqual(resposta.status_code, 400)
                self.assertIn("erro", resposta.data)
                self.assertEqual(Usuario.objects.count(), 9)
                self.assertEqual(Cidadao.objects.count(), 3)

    def test_edicao_estrita_do_proprio_cidadao(self):
        self.conectar(self.ana)
        for campo in ["usuario_id", "perfil", "senha", "email", "google_sub", "is_staff", "ativo"]:
            self.assertEqual(
                self.client.patch(CONTA, {campo: self.bia.pk}, format="json").status_code, 400
            )
        self.assertEqual(self.client.patch(f"/api/v1/cidadaos/{self.bia.pk}/", {}).status_code, 404)
        with autoria(self.admin.pk):
            Usuario.objects.filter(pk=self.goiania.pk).update(is_active=False)
        invalida = {"nome": "Alterado", "prefeitura_id": self.goiania.pk}
        self.assertEqual(self.client.patch(CONTA, invalida, format="json").status_code, 400)
        self.assertEqual(self.client.get(CONTA).data["nome"], "Ana")
        self.conectar(self.obras)
        self.assertEqual(self.client.patch(CONTA, {"nome": "X"}).status_code, 403)
        self.assertEqual(Usuario.objects.get(pk=self.bia.pk).nome, "Bia")

    def test_busca_municipal_recusa_caractere_nulo(self):
        rota = "/api/v1/municipios/"
        resposta = self.client.get(rota, {"busca": "Goi\x00"})
        self.assertEqual(resposta.status_code, 400)
        self.assertIn("busca", resposta.data["campos"])
        self.assertEqual(self.client.get(rota, {"busca": "   "}).data["count"], 2)

    def test_json_malformado_recebe_mensagem_em_portugues(self):
        resposta = self.client.post(CADASTRO, '{"nome":', content_type="application/json")
        self.assertEqual(resposta.status_code, 400)
        self.assertEqual(resposta.data["erro"], "Corpo JSON inválido.")
