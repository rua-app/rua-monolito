from io import BytesIO
from tempfile import TemporaryDirectory

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings
from PIL import Image

from .cenarios import CenarioChamados


class TestesMapa(CenarioChamados):
    mapa = "/api/v1/chamados/mapa/"
    area = {"sul": -17, "oeste": -50, "norte": -16, "leste": -49}

    def ponto(self, lat, lon, autor=None, **campos):
        return self.abrir(
            autor, localizacao={"endereco": "Rua A", "latitude": lat, "longitude": lon}, **campos
        )

    def test_area_e_paginacao(self):
        borda = self.ponto(-17, -49)
        dentro = self.ponto(-16.5, -49.5, publico=False)
        zero = self.ponto(0, 0, categoria_id=self.residuos.pk)
        self.abrir()
        self.ponto(-16, -50, self.caio)
        self.ponto(-16, -50, self.bia, publico=False)
        self.conectar(self.ana)
        self.assertEqual(self.client.get("/api/v1/chamados/").data["count"], 4)
        dados = self.client.get(self.mapa, self.area | {"tamanho": 1}).data
        self.assertEqual(dados["count"], 2)
        self.assertEqual(
            dados["results"],
            [
                {
                    "id": borda.pk,
                    "latitude": -17,
                    "longitude": -49,
                    "categoria": self.pavimentacao.nome,
                    "status": "EM_ANALISE",
                }
            ],
        )
        pagina = self.client.get(self.mapa, self.area | {"tamanho": 1, "page": 2}).data
        self.assertEqual(pagina["results"][0]["id"], dentro.pk)
        mundo = {"sul": -90, "oeste": -180, "norte": 90, "leste": 180}
        self.assertEqual(self.client.get(self.mapa, mundo).data["count"], 3)
        self.assertEqual(self.client.get(self.mapa, {"categoria": 999999}).data["count"], 0)
        ponto = self.client.get(self.mapa, {"categoria": self.residuos.pk}).data["results"][0]
        self.assertEqual((ponto["id"], ponto["latitude"], ponto["longitude"]), (zero.pk, 0, 0))
        self.conectar(self.admin)
        self.assertEqual(self.client.get(self.mapa).data["count"], 0)

    def test_limites(self):
        self.assertEqual(self.client.get(self.mapa).status_code, 401)
        self.conectar(self.ana)
        self.assertEqual(self.client.get(self.mapa, {"sul": 0}).status_code, 400)
        for campo, valor in [
            ("sul", -91),
            ("norte", 91),
            ("oeste", -181),
            ("leste", 181),
            ("sul", 0),
            ("oeste", 0),
            ("leste", "NaN"),
            ("sul", ""),
            ("municipio", 1),
        ]:
            with self.subTest(campo=campo, valor=valor):
                self.assertEqual(
                    self.client.get(self.mapa, self.area | {campo: valor}).status_code, 400
                )

    def test_fluxo_e_perda_de_acesso(self):
        pasta = self.enterContext(TemporaryDirectory())
        self.enterContext(override_settings(MEDIA_ROOT=pasta))
        chamado = self.ponto(-16, -50)
        detalhe = f"/api/v1/chamados/{chamado.pk}/"
        buffer = BytesIO()
        Image.new("RGB", (8, 8)).save(buffer, "PNG")
        arquivo = SimpleUploadedFile("foto.png", buffer.getvalue(), "image/png")
        foto = self.client.post(detalhe + "imagens/", {"arquivo": arquivo}, format="multipart")
        self.assertEqual(foto.status_code, 201)
        imagem = f"/api/v1/imagens/{foto.data['id']}/"
        self.conectar(self.bia)
        self.assertEqual(self.client.put(detalhe + "acompanhamento/").status_code, 204)
        comentarios = detalhe + "comentarios/"
        self.assertEqual(
            self.client.post(comentarios, {"texto": "Confirmado"}, format="json").status_code, 201
        )
        self.conectar(self.obras)
        self.assertEqual(
            self.client.patch(detalhe + "status/", {"status": "ABERTO"}, format="json").status_code,
            200,
        )
        self.assertEqual(
            self.client.post(
                detalhe + "etapas/", {"descricao": "Inspeção"}, format="json"
            ).status_code,
            201,
        )
        self.assertEqual(
            self.client.patch(
                detalhe + "status/", {"status": "FECHADO"}, format="json"
            ).status_code,
            200,
        )
        self.conectar(self.bia)
        avisos = "/api/v1/notificacoes/"
        seguidos = "/api/v1/chamados/?acompanhados=true"
        aviso = self.client.get(avisos).data["results"][0]["id"]
        links = [detalhe, imagem, comentarios, detalhe + "etapas/", f"{avisos}{aviso}/"]
        for url in links:
            resposta = self.client.get(url)
            self.assertEqual(resposta.status_code, 200)
            if resposta.streaming:
                self.assertTrue(b"".join(resposta.streaming_content))
        self.assertEqual(self.client.get(self.mapa).data["results"][0]["status"], "FECHADO")
        self.assertEqual(self.client.get(seguidos).data["count"], 1)
        self.assertEqual(self.client.get(avisos).data["count"], 3)
        self.assertEqual(
            self.client.patch(
                "/api/v1/contas/eu/", {"prefeitura_id": self.goiania.pk}, format="json"
            ).status_code,
            200,
        )
        for url in links:
            self.assertEqual(self.client.get(url).status_code, 404)
        for url in [self.mapa, seguidos, avisos]:
            self.assertEqual(self.client.get(url).data["count"], 0)
