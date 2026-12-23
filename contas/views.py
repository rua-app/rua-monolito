from django.utils.decorators import method_decorator
from django.views.decorators.cache import never_cache
from django.views.decorators.debug import sensitive_post_parameters
from rest_framework.exceptions import PermissionDenied
from rest_framework.generics import ListAPIView
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.throttling import AnonRateThrottle
from rest_framework.views import APIView

from configuracao.api import Paginacao

from .autenticacao import autenticar, consumir, emitir
from .models import Cidadao, Prefeitura
from .serializers import (
    BuscaMunicipio,
    CadastroCidadao,
    ContaSaida,
    EdicaoCidadao,
    EntradaLogin,
    EntradaRenovacao,
    MunicipioSaida,
)
from .servicos import cadastrar_cidadao, editar_cidadao, perfil_de


class LimiteEntrada(AnonRateThrottle):
    scope = "entrada"


@method_decorator([never_cache, sensitive_post_parameters()], name="dispatch")
class Sessao(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get_authenticate_header(self, request):
        return "Bearer"


class Entrar(Sessao):
    throttle_classes = [LimiteEntrada]

    def post(self, request):
        entrada = EntradaLogin(data=request.data)
        entrada.is_valid(raise_exception=True)
        usuario = autenticar(**entrada.validated_data)
        return Response(emitir(usuario))


class Renovar(Sessao):
    encerrar = False

    def post(self, request):
        entrada = EntradaRenovacao(data=request.data)
        entrada.is_valid(raise_exception=True)
        par = consumir(entrada.validated_data["renovacao"], encerrar=self.encerrar)
        return Response(par, status=204 if self.encerrar else 200)


class Sair(Renovar):
    encerrar = True


class MinhaConta(APIView):
    def get(self, request):
        return Response(ContaSaida(request.user).data)

    def patch(self, request):
        if not isinstance(perfil_de(request.user), Cidadao):
            raise PermissionDenied("Somente o cidadão pode editar sua residência.")
        entrada = EdicaoCidadao(data=request.data)
        entrada.is_valid(raise_exception=True)
        conta = editar_cidadao(request.user, **entrada.validated_data)
        return Response(ContaSaida(conta).data)


class Municipios(ListAPIView):
    authentication_classes = []
    permission_classes = [AllowAny]
    serializer_class = MunicipioSaida
    pagination_class = Paginacao

    def get_queryset(self):
        entrada = BuscaMunicipio(data={"busca": self.request.query_params.get("busca", "")})
        entrada.is_valid(raise_exception=True)
        busca = " ".join(entrada.validated_data["busca"].split())
        return (
            Prefeitura.objects.filter(usuario__is_active=True, municipio__icontains=busca)
            .only("usuario_id", "municipio", "uf")
            .order_by("municipio", "uf", "pk")
        )


@method_decorator(sensitive_post_parameters(), name="dispatch")
class Cidadaos(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    def post(self, request):
        entrada = CadastroCidadao(data=request.data)
        entrada.is_valid(raise_exception=True)
        perfil = cadastrar_cidadao(**entrada.validated_data)
        return Response(ContaSaida(perfil.usuario).data, status=201)
