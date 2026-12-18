from collections.abc import Mapping

from rest_framework import serializers
from rest_framework.views import exception_handler


class EntradaEstrita(serializers.Serializer):
    def to_internal_value(self, data):
        if isinstance(data, Mapping) and set(data) - set(self.fields):
            raise serializers.ValidationError({"geral": ["Há campos não permitidos."]})
        return super().to_internal_value(data)


def tratar_excecao(erro, contexto):
    resposta = exception_handler(erro, contexto)
    if resposta is None:
        return None
    dados = resposta.data
    if isinstance(dados, dict) and "detail" in dados:
        resposta.data = {"erro": dados["detail"]}
    else:
        resposta.data = {"erro": "Dados inválidos.", "campos": dados}
    return resposta
