from rest_framework.exceptions import PermissionDenied
from rest_framework.generics import ListAPIView

from configuracao.api import Paginacao
from contas.models import Cidadao
from contas.servicos import perfil_de

from .encaminhamento import categorias_disponiveis
from .serializers import CategoriaSaida


class Categorias(ListAPIView):
    serializer_class = CategoriaSaida
    pagination_class = Paginacao

    def get_queryset(self):
        perfil = perfil_de(self.request.user)
        if not isinstance(perfil, Cidadao):
            raise PermissionDenied("Apenas cidadãos consultam as opções de abertura.")
        return categorias_disponiveis(perfil.prefeitura_id)
