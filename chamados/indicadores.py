from django.db.models import Count, F, Q, Sum, Value
from django.db.models.functions import Coalesce, NullIf, TruncDate
from django.utils import timezone
from rest_framework import serializers
from rest_framework.exceptions import PermissionDenied
from rest_framework.generics import get_object_or_404
from rest_framework.response import Response
from rest_framework.views import APIView

from configuracao.api import Paginacao, parametros_paginados
from contas.models import Administrador, Prefeitura
from contas.servicos import perfil_de

from .consultas import limites_periodo, visiveis_para
from .models import Chamado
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


def exigir_administrador(usuario):
    if not isinstance(perfil_de(usuario), Administrador):
        raise PermissionDenied("Acesso exclusivo da administração da plataforma.")


class Plataforma(APIView):
    def get(self, request):
        exigir_administrador(request.user)
        periodo = parametros_paginados(request, Intervalo)
        limites = limites_periodo(**periodo, campo="secretarias__chamados__criado_em")
        cidades = (
            Prefeitura.objects.values("municipio", "uf", id=F("pk"), ativa=F("usuario__is_active"))
            .annotate(total=Count("secretarias__chamados", filter=Q(**limites)))
            .order_by("uf", "municipio", "id")
        )
        totais = cidades.aggregate(total_chamados=Sum("total", default=0))
        paginacao = Paginacao()
        pagina = paginacao.paginate_queryset(cidades, request)
        resposta = paginacao.get_paginated_response(pagina)
        resposta.data.update(totais, total_prefeituras=resposta.data["count"])
        return resposta


class PorMunicipio(APIView):
    def get(self, request, pk):
        exigir_administrador(request.user)
        cidade = get_object_or_404(Prefeitura, pk=pk)
        consulta = Chamado.objects.filter(secretaria__prefeitura=cidade)
        return Response(indicadores(consulta, request.query_params))
