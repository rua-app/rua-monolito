from io import BytesIO
from uuid import uuid4

from django.conf import settings
from django.core.files.base import ContentFile
from django.core.files.storage import default_storage
from django.db import DatabaseError
from django.db.models import Q
from django.http import FileResponse
from PIL import Image, ImageOps
from rest_framework import serializers
from rest_framework.exceptions import APIException, PermissionDenied, ValidationError
from rest_framework.generics import get_object_or_404
from rest_framework.parsers import MultiPartParser
from rest_framework.response import Response
from rest_framework.views import APIView

from auditoria.contexto import autoria
from chamados.atendimento import exigir_equipe
from chamados.consultas import visiveis_para
from chamados.models import Etapa
from configuracao.api import EntradaEstrita

from .models import Imagem


class Indisponivel(APIException):
    status_code = 503
    default_detail = "Imagem indisponível. Tente novamente."


class Entrada(EntradaEstrita):
    arquivo = serializers.FileField()
    legenda = serializers.CharField(max_length=255, required=False, allow_blank=True)

    def validate_arquivo(self, arquivo):
        if arquivo.size > settings.IMAGEM_BYTES:
            raise ValidationError("Arquivo acima do limite.")
        try:
            with Image.open(arquivo, formats=["JPEG", "PNG"]) as foto:
                if foto.width * foto.height > settings.IMAGEM_PIXELS or getattr(
                    foto, "is_animated", False
                ):
                    raise ValidationError("Dimensões ou animação não permitidas.")
                if arquivo.content_type != Image.MIME[foto.format]:
                    raise ValidationError("Tipo de arquivo incompatível.")
                foto.load()
                limpa = ImageOps.exif_transpose(foto).convert("RGB")
                limpa.info.clear()
                saida = BytesIO()
                limpa.save(saida, "JPEG", quality=88)
                return ContentFile(saida.getvalue())
        except (OSError, ValueError, SyntaxError, Image.DecompressionBombError) as erro:
            raise ValidationError("Envie uma imagem JPEG ou PNG válida.") from erro


class Envio(APIView):
    parser_classes = [MultiPartParser]
    etapa = False

    def post(self, request, pk):
        if len(request.data.getlist("arquivo")) != 1:
            raise ValidationError({"arquivo": "Envie um arquivo por vez."})
        entrada = Entrada(data=request.data)
        entrada.is_valid(raise_exception=True)
        dados = entrada.validated_data
        arquivo = dados.pop("arquivo")
        chave = None
        try:
            with autoria(request.user.pk):
                consulta = visiveis_para(request.user).select_for_update(of=("self",))
                if self.etapa:
                    origem = get_object_or_404(
                        Etapa.objects.select_for_update().filter(
                            chamado__in=visiveis_para(request.user)
                        ),
                        pk=pk,
                    )
                    exigir_equipe(request.user)
                    dados["etapa"] = origem
                else:
                    origem = get_object_or_404(consulta, pk=pk)
                    if origem.cidadao_id != request.user.pk:
                        raise PermissionDenied("Somente o autor pode anexar fotos da abertura.")
                    dados["chamado"] = origem
                if origem.imagens.count() >= settings.IMAGENS_POR_ORIGEM:
                    raise ValidationError({"arquivo": "Limite de fotos atingido."})
                chave = default_storage.save(f"{uuid4().hex}.jpg", arquivo)
                imagem = Imagem.objects.create(url=chave, **dados)
        except Exception as erro:
            if chave:
                default_storage.delete(chave)
            if isinstance(erro, (OSError, DatabaseError)):
                raise Indisponivel() from erro
            raise
        return Response({"id": imagem.pk, "legenda": imagem.legenda}, status=201)


class Foto(APIView):
    def get(self, request, pk):
        chamados = visiveis_para(request.user)
        imagem = get_object_or_404(
            Imagem.objects.filter(Q(chamado__in=chamados) | Q(etapa__chamado__in=chamados)), pk=pk
        )
        try:
            arquivo = imagem.url.open("rb")
        except OSError as erro:
            raise Indisponivel() from erro
        resposta = FileResponse(arquivo, filename="foto.jpg", content_type="image/jpeg")
        resposta["Cache-Control"] = "private, no-store"
        return resposta
