from rest_framework.exceptions import PermissionDenied
from rest_framework.generics import ListAPIView, RetrieveAPIView, get_object_or_404
from rest_framework.response import Response

from configuracao.api import Paginacao, parametros_paginados
from contas.models import Cidadao
from contas.servicos import perfil_de

from .abertura import abrir_chamado
from .consultas import filtrar_chamados, visiveis_para
from .encaminhamento import categorias_disponiveis
from .serializers import (
    AberturaEntrada,
    AberturaSaida,
    CategoriaSaida,
    DetalheChamado,
    FiltrosChamado,
    ResumoChamado,
)


class Categorias(ListAPIView):
    serializer_class = CategoriaSaida
    pagination_class = Paginacao

    def get_queryset(self):
        perfil = perfil_de(self.request.user)
        if not isinstance(perfil, Cidadao):
            raise PermissionDenied("Apenas cidadãos consultam as opções de abertura.")
        return categorias_disponiveis(perfil.prefeitura_id)


class Chamados(ListAPIView):
    serializer_class = ResumoChamado
    pagination_class = Paginacao

    def get_queryset(self):
        filtros = parametros_paginados(self.request, FiltrosChamado)
        return (
            filtrar_chamados(self.request.user, filtros)
            .select_related("categoria")
            .defer("descricao")
            .order_by("-criado_em", "-id")
        )

    def post(self, request):
        entrada = AberturaEntrada(data=request.data)
        entrada.is_valid(raise_exception=True)
        chamado = abrir_chamado(request.user, **entrada.validated_data)
        return Response(AberturaSaida(chamado).data, status=201)


class Detalhe(RetrieveAPIView):
    serializer_class = DetalheChamado

    def get_queryset(self):
        return visiveis_para(self.request.user).select_related("categoria", "localizacao")

    def get_object(self):
        return get_object_or_404(self.get_queryset(), pk=self.kwargs["pk"])
