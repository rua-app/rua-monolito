from django.db.models import Count, F, Value
from django.db.models.functions import Coalesce, NullIf, TruncDate
from django.utils import timezone
from rest_framework import serializers
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response
from rest_framework.views import APIView

from contas.models import Prefeitura
from contas.servicos import perfil_de

from .consultas import limites_periodo, visiveis_para
from .serializers import Periodo


class Intervalo(Periodo):
    inicio = serializers.DateField()
    fim = serializers.DateField()


def agrupar(consulta, nome, expressao):
    return list(consulta.values(**{nome: expressao}).annotate(total=Count("pk")).order_by(nome))


def indicadores(consulta, parametros):
    entrada = Intervalo(data=parametros)
    entrada.is_valid(raise_exception=True)
    registros = consulta.filter(**limites_periodo(**entrada.validated_data))
    bairro = Coalesce(NullIf(F("localizacao__bairro"), Value("")), Value("Não informado"))
    return dict(
        total=registros.count(),
        por_dia=agrupar(
            registros, "dia", TruncDate("criado_em", tzinfo=timezone.get_default_timezone())
        ),
        por_categoria=agrupar(registros, "nome_categoria", F("categoria__nome")),
        por_bairro=agrupar(registros, "bairro", bairro),
    )


class Municipais(APIView):
    def get(self, request):
        if not isinstance(perfil_de(request.user), Prefeitura):
            raise PermissionDenied("Acesso exclusivo da prefeitura.")
        return Response(indicadores(visiveis_para(request.user), request.query_params))
