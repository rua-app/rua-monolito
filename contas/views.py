from django.utils.decorators import method_decorator
from django.views.decorators.cache import never_cache
from django.views.decorators.debug import sensitive_post_parameters
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.throttling import AnonRateThrottle
from rest_framework.views import APIView

from .autenticacao import autenticar, consumir, emitir
from .serializers import ContaSaida, EntradaLogin, EntradaRenovacao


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
