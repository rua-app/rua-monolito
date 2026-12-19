from io import BytesIO
from tempfile import TemporaryDirectory
from unittest.mock import patch

from django.core.files.uploadedfile import SimpleUploadedFile
from django.db import IntegrityError, transaction
from django.test import override_settings
from PIL import Image

from auditoria.contexto import autoria
from chamados.cenarios import CenarioChamados
from chamados.models import Etapa

from .models import Imagem


class TestesImagens(CenarioChamados):
    def setUp(self):
        self.pasta = self.enterContext(TemporaryDirectory())
        self.enterContext(override_settings(MEDIA_ROOT=self.pasta))
        self.chamado = self.abrir()
        self.rota = f"/api/v1/chamados/{self.chamado.pk}/imagens/"
        with autoria(self.obras.pk):
            self.etapa = Etapa.objects.create(
                chamado=self.chamado, autor=self.obras, descricao="Vistoria"
            )
        self.equipe = f"/api/v1/etapas/{self.etapa.pk}/imagens/"

    def enviar(self, rota=None, mime="image/png", conteudo=None):
        buffer = BytesIO()
        exif = Image.Exif()
        exif[270] = "Privado"
        Image.new("RGB", (10, 10)).save(buffer, "PNG", exif=exif)
        arquivo = SimpleUploadedFile("foto.png", conteudo or buffer.getvalue(), mime)
        return self.client.post(
            rota or self.rota, {"arquivo": arquivo, "legenda": "Rua"}, format="multipart"
        )

    @override_settings(IMAGENS_POR_ORIGEM=2)
    def test_fotos_privadas_e_mudanca(self):
        foto = self.enviar()
        self.assertEqual(foto.status_code, 201, foto.data)
        self.assertEqual(set(foto.data), {"id", "legenda"})
        self.assertEqual(self.enviar().status_code, 201)
        self.assertEqual(self.enviar().status_code, 400)
        self.assertEqual(self.enviar(self.equipe).status_code, 403)
        self.conectar(self.limpeza)
        self.assertEqual(self.enviar(self.equipe).status_code, 404)
        self.conectar(self.obras)
        etapa = self.enviar(self.equipe)
        self.assertEqual(etapa.status_code, 201)
        self.conectar(self.bia)
        self.assertEqual(self.enviar().status_code, 403)
        links = [f"/api/v1/imagens/{r.data['id']}/" for r in (foto, etapa)]
        for link in links:
            resposta = self.client.get(link)
            self.assertEqual(resposta.status_code, 200)
            self.assertNotIn(Imagem.objects.get(pk=foto.data["id"]).url.name, str(resposta.headers))
            with Image.open(BytesIO(b"".join(resposta.streaming_content))) as imagem:
                self.assertFalse(imagem.getexif())
        self.conectar(self.caio)
        for link in links:
            self.assertEqual(self.client.get(link).status_code, 404)
        self.conectar(self.ana)
        self.client.patch("/api/v1/contas/eu/", {"prefeitura_id": self.goiania.pk}, format="json")
        for link in links:
            self.assertEqual(self.client.get(link).status_code, 404)

    def test_rejeita_arquivos(self):
        self.assertEqual(self.enviar(conteudo=b"invalido").status_code, 400)
        self.assertEqual(self.enviar(mime="image/jpeg").status_code, 400)
        with override_settings(IMAGEM_BYTES=2):
            self.assertEqual(self.enviar().status_code, 400)
        with override_settings(IMAGEM_PIXELS=50):
            self.assertEqual(self.enviar().status_code, 400)
        self.assertFalse(Imagem.objects.exists())

    def test_origem_exclusiva_no_banco(self):
        for dados in ({}, {"etapa": self.etapa, "chamado": self.chamado}):
            with self.assertRaises(IntegrityError), transaction.atomic():
                Imagem.objects.create(url="teste", **dados)

    def test_falhas_e_nova_tentativa(self):
        from pathlib import Path

        with patch("anexos.views.default_storage.save", side_effect=OSError):
            self.assertEqual(self.enviar().status_code, 503)
        with patch.object(Imagem.objects, "create", side_effect=IntegrityError):
            self.assertEqual(self.enviar().status_code, 503)
        self.assertFalse(list(Path(self.pasta).iterdir()))
        self.assertFalse(Imagem.objects.exists())
        self.assertEqual(self.enviar().status_code, 201)
        with patch("anexos.views.default_storage.open", side_effect=OSError):
            self.assertEqual(
                self.client.get(f"/api/v1/imagens/{Imagem.objects.get().pk}/").status_code, 503
            )
