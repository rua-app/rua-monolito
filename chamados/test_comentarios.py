from auditoria.contexto import autoria

from .cenarios import CenarioChamados
from .models import Comentario


class TestesComentarios(CenarioChamados):
    def setUp(self):
        self.chamado = self.abrir()
        self.rota = f"/api/v1/chamados/{self.chamado.pk}/comentarios/"

    def enviar(self, texto="Vistoria", **dados):
        return self.client.post(self.rota, {"texto": texto} | dados, format="json")

    def test_ordem_e_residencia(self):
        for usuario in [self.ana, self.bia]:
            self.conectar(usuario)
            resposta = self.enviar()
            self.assertEqual(resposta.status_code, 201)
            self.assertEqual(set(resposta.data), {"texto", "id", "criado_em"})
        with autoria(self.admin.pk):
            Comentario.objects.update(criado_em=self.chamado.criado_em)
        pagina = self.client.get(self.rota, {"tamanho": 1, "page": 2}).data
        self.assertEqual(pagina["count"], 2)
        self.assertEqual(pagina["results"][0]["id"], resposta.data["id"])
        self.client.patch("/api/v1/contas/eu/", {"prefeitura_id": self.goiania.pk}, format="json")
        self.assertEqual(self.client.get(self.rota).status_code, 404)
        self.assertEqual(self.enviar().status_code, 404)

    def test_restricoes(self):
        for dados in [{"texto": " "}, {"cidadao_id": 1}, {"imagem": 1}]:
            self.assertEqual(self.enviar(**dados).status_code, 400)
        self.client.credentials()
        self.assertEqual(self.client.get(self.rota).status_code, 401)
        for conta in [self.goiania, self.caio]:
            self.conectar(conta)
            self.assertEqual(self.client.get(self.rota).status_code, 404)
        self.conectar(self.obras)
        self.assertEqual(self.client.get(self.rota).status_code, 200)
        self.assertEqual(self.enviar().status_code, 403)
        privado = self.abrir(publico=False)
        self.rota = f"/api/v1/chamados/{privado.pk}/comentarios/"
        self.assertEqual(self.enviar().status_code, 404)
        self.assertFalse(Comentario.objects.exists())
