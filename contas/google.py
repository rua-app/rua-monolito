from django.conf import settings
from django.core.exceptions import ValidationError as DadosInvalidos
from django.db import transaction
from django.views.decorators.debug import sensitive_variables
from google.auth.exceptions import GoogleAuthError
from google.auth.transport.requests import Request
from google.oauth2.id_token import verify_oauth2_token
from rest_framework import serializers
from rest_framework.exceptions import AuthenticationFailed, ValidationError
from rest_framework.response import Response

from configuracao.api import EntradaEstrita, Identificador

from .autenticacao import contas_com_perfil, emitir, pode_entrar
from .models import Cidadao
from .servicos import cadastrar_cidadao, perfil_de, prefeitura_ativa
from .views import LimiteEntrada, Sessao


class Entrada(EntradaEstrita):
    token_identidade = serializers.CharField(max_length=8192, write_only=True)
    prefeitura_id = Identificador(required=False)


def recusar():
    raise AuthenticationFailed("Não foi possível confirmar a identidade.")


@sensitive_variables()
def verificar(token):
    clientes = settings.GOOGLE_CLIENT_IDS
    if not clientes:
        recusar()
    try:
        dados = verify_oauth2_token(token, Request(), audience=clientes)
        sub = dados["sub"]
        if (
            not isinstance(sub, str)
            or not sub
            or len(sub) > 255
            or sub.strip() != sub
            or dados["aud"] not in clientes
        ):
            recusar()
        return dados
    except ValueError, GoogleAuthError, KeyError, TypeError:
        recusar()


@transaction.atomic
def entrar(dados, prefeitura_id=None):
    sub = dados["sub"]

    def existente():
        return contas_com_perfil().filter(google_sub=sub).first()

    usuario = existente()
    if not usuario:
        if not prefeitura_id:
            raise ValidationError({"prefeitura_id": "Informe a residência inicial."})
        prefeitura_ativa(prefeitura_id)
        if dados.get("email_verified") is not True or not isinstance(dados.get("email"), str):
            recusar()
        nome = dados.get("name") or "Cidadão"
        if not isinstance(nome, str):
            recusar()
        try:
            usuario = cadastrar_cidadao(
                nome=nome, email=dados["email"], google_sub=sub, prefeitura_id=prefeitura_id
            ).usuario
        except DadosInvalidos:
            usuario = existente()
    if not usuario or not pode_entrar(usuario) or not isinstance(perfil_de(usuario), Cidadao):
        recusar()
    return emitir(usuario)


class Google(Sessao):
    throttle_classes = [LimiteEntrada]

    @sensitive_variables()
    def post(self, request):
        entrada = Entrada(data=request.data)
        entrada.is_valid(raise_exception=True)
        dados = entrada.validated_data
        return Response(entrar(verificar(dados["token_identidade"]), dados.get("prefeitura_id")))
