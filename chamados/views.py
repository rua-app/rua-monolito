from rest_framework.exceptions import PermissionDenied
from rest_framework.generics import ListAPIView
from rest_framework.response import Response
from rest_framework.views import APIView

from configuracao.api import Paginacao
from contas.models import Cidadao
from contas.servicos import perfil_de

from .abertura import abrir_chamado
from .encaminhamento import categorias_disponiveis
from .serializers import AberturaEntrada, AberturaSaida, CategoriaSaida


class Categorias(ListAPIView):
    serializer_class = CategoriaSaida
    pagination_class = Paginacao

    def get_queryset(self):
        perfil = perfil_de(self.request.user)
        if not isinstance(perfil, Cidadao):
            raise PermissionDenied("Apenas cidadãos consultam as opções de abertura.")
        return categorias_disponiveis(perfil.prefeitura_id)


class Chamados(APIView):
    def post(self, request):
        entrada = AberturaEntrada(data=request.data)
        entrada.is_valid(raise_exception=True)
        chamado = abrir_chamado(request.user, **entrada.validated_data)
        return Response(AberturaSaida(chamado).data, status=201)
