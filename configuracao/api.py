from collections.abc import Mapping

from django.core.exceptions import ValidationError as ErroDeValidacao
from django.http import Http404
from rest_framework import serializers
from rest_framework.exceptions import NotFound, ParseError
from rest_framework.pagination import PageNumberPagination
from rest_framework.views import exception_handler


class EntradaEstrita(serializers.Serializer):
    def to_internal_value(self, data):
        if isinstance(data, Mapping) and set(data) - set(self.fields):
            raise serializers.ValidationError({"geral": ["Há campos não permitidos."]})
        return super().to_internal_value(data)


def tratar_excecao(erro, contexto):
    if (
        isinstance(erro, ParseError)
        and contexto["request"].content_type.split(";")[0].lower() == "application/json"
    ):
        erro = ParseError("Corpo JSON inválido.")
    if isinstance(erro, Http404):
        erro = NotFound("Registro não encontrado.")
    if isinstance(erro, ErroDeValidacao):
        erro = serializers.ValidationError(getattr(erro, "message_dict", erro.messages))
    resposta = exception_handler(erro, contexto)
    if resposta is None:
        return None
    dados = resposta.data
    if isinstance(dados, dict) and "detail" in dados:
        resposta.data = {"erro": dados["detail"]}
    else:
        resposta.data = {"erro": "Dados inválidos.", "campos": dados}
    return resposta


class BooleanoExplicito(serializers.BooleanField):
    # O DRF trata a ausência de uma caixa de seleção HTML como falso.
    default_empty_html = serializers.empty


class Identificador(serializers.IntegerField):
    def __init__(self, **kwargs):
        super().__init__(min_value=1, max_value=2**63 - 1, **kwargs)


class Paginacao(PageNumberPagination):
    page_size = 20
    page_size_query_param = "tamanho"
    max_page_size = 100


def parametros_paginados(request, classe):
    dados = request.query_params.dict()
    for nome in (Paginacao.page_query_param, Paginacao.page_size_query_param):
        dados.pop(nome, None)
    entrada = classe(data=dados)
    entrada.is_valid(raise_exception=True)
    return entrada.validated_data
