from rest_framework import serializers
from rest_framework.exceptions import PermissionDenied
from rest_framework.generics import ListAPIView, get_object_or_404
from rest_framework.response import Response
from rest_framework.views import APIView

from auditoria.contexto import escrita
from configuracao.api import EntradaEstrita, Paginacao
from contas.models import Cidadao
from contas.servicos import perfil_de

from .models import Notificacao
from .servicos import avisos_para


class Aviso(serializers.ModelSerializer):
    class Meta:
        model = Notificacao
        fields = ("id", "chamado_id", "mensagem", "lida", "criado_em")


def caixa(usuario):
    if not isinstance(perfil_de(usuario), Cidadao):
        raise PermissionDenied("Apenas cidadãos consultam notificações.")
    return avisos_para(usuario)


class Lista(ListAPIView):
    pagination_class = Paginacao
    serializer_class = Aviso

    def get_queryset(self):
        return caixa(self.request.user).order_by("-criado_em", "-pk")


class Leitura(EntradaEstrita):
    lida = serializers.JSONField()

    def validate_lida(self, valor):
        if valor is not True:
            raise serializers.ValidationError("Informe apenas o valor verdadeiro.")
        return valor


class Detalhe(APIView):
    def get(self, request, pk):
        return Response(Aviso(get_object_or_404(caixa(request.user), pk=pk)).data)

    @escrita
    def patch(self, request, pk):
        entrada = Leitura(data=request.data)
        entrada.is_valid(raise_exception=True)
        aviso = get_object_or_404(caixa(request.user).select_for_update(), pk=pk)
        if not aviso.lida:
            aviso.lida = True
            aviso.save(update_fields=["lida"])
        return Response(Aviso(aviso).data)
