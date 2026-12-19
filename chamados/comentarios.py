from django.db import transaction
from rest_framework import serializers
from rest_framework.exceptions import PermissionDenied
from rest_framework.generics import ListAPIView, get_object_or_404
from rest_framework.response import Response

from auditoria.contexto import escrita
from configuracao.api import EntradaEstrita, Paginacao
from contas.models import Cidadao
from contas.servicos import perfil_de

from .consultas import visiveis_para
from .models import Comentario


class Texto(EntradaEstrita):
    texto = serializers.CharField()


class Saida(serializers.ModelSerializer):
    class Meta:
        model = Comentario
        fields = ["id", "texto", "criado_em"]


class Comentarios(ListAPIView):
    serializer_class = Saida
    pagination_class = Paginacao

    def chamado(self):
        return get_object_or_404(
            visiveis_para(self.request.user), pk=self.kwargs["pk"], publico=True
        )

    def get_queryset(self):
        return self.chamado().comentarios.only("id", "texto", "criado_em", "chamado_id")

    @transaction.atomic
    @escrita
    def post(self, request, pk):
        chamado = self.chamado()
        if not isinstance(perfil_de(request.user), Cidadao):
            raise PermissionDenied("Somente cidadãos podem comentar.")
        entrada = Texto(data=request.data)
        entrada.is_valid(raise_exception=True)
        comentario = Comentario.objects.create(
            chamado=chamado, cidadao_id=request.user.pk, **entrada.validated_data
        )
        return Response(Saida(comentario).data, status=201)
