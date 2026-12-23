from chamados.cenarios import CenarioChamados

from .cenarios import SENHA
from .models import Secretaria


class TestesSecretarias(CenarioChamados):
    rota = "/api/v1/secretarias/"

    def criar(self, nome, **extra):
        dados = dict(nome=nome, email=nome + "@example.org", senha=SENHA)
        return self.client.post(self.rota, dados | extra, format="json")

    def test_gestao_local(self):
        self.conectar(self.aparecida)
        for nome in ["leste", "oeste"]:
            resposta = self.criar(nome)
            self.assertEqual(resposta.status_code, 201, resposta.data)
            self.assertEqual(resposta.data["prefeitura_id"], self.aparecida.pk)
        self.assertEqual(self.criar("sul", prefeitura_id=self.goiania.pk).status_code, 400)
        self.assertEqual(self.client.get(self.rota).data["count"], 4)
        self.assertEqual(
            self.client.patch(
                f"{self.rota}{self.vias.pk}/", {"ativo": False}, format="json"
            ).status_code,
            404,
        )
        self.assertEqual(
            self.client.patch(
                f"{self.rota}{self.obras.pk}/", {"prefeitura_id": self.goiania.pk}, format="json"
            ).status_code,
            400,
        )

    def test_administrador_e_duplicidade(self):
        self.conectar(self.admin)
        for cidade in [self.aparecida, self.goiania]:
            self.assertEqual(
                self.criar(f"equipe{cidade.pk}", prefeitura_id=cidade.pk).status_code, 201
            )
        total = Secretaria.objects.count()
        self.assertEqual(self.criar("ana", prefeitura_id=self.aparecida.pk).status_code, 400)
        self.assertEqual(Secretaria.objects.count(), total)
        self.conectar(self.obras)
        self.assertEqual(self.client.get(self.rota).status_code, 403)

    def test_lacuna_e_historico(self):
        antigo = self.abrir()
        for ativo in [False, True]:
            self.conectar(self.aparecida)
            resposta = self.client.patch(
                f"{self.rota}{self.obras.pk}/", {"ativo": ativo}, format="json"
            )
            self.assertEqual(
                resposta.data["categorias_sem_cobertura"], [] if ativo else ["Pavimentação"]
            )
            self.assertEqual(self.client.get(f"/api/v1/chamados/{antigo.pk}/").status_code, 200)
            self.conectar(self.obras)
            self.assertEqual(
                self.client.get("/api/v1/contas/eu/").status_code, 200 if ativo else 401
            )
            self.conectar(self.ana)
            self.assertEqual(
                self.client.post(
                    "/api/v1/chamados/", self.dados_abertura(), format="json"
                ).status_code,
                201 if ativo else 400,
            )
