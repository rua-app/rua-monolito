from rest_framework import serializers

from configuracao.api import EntradaEstrita, Identificador


class CategoriaSaida(serializers.Serializer):
    id = serializers.IntegerField()
    nome = serializers.CharField()
    descricao = serializers.CharField()


class LocalizacaoEntrada(EntradaEstrita):
    endereco = serializers.CharField(max_length=255)
    bairro = serializers.CharField(max_length=100, required=False, allow_blank=True)
    referencia = serializers.CharField(max_length=255, required=False, allow_blank=True)
    cep = serializers.RegexField(r"^[0-9]{8}\Z", required=False, allow_blank=True)
    latitude = serializers.DecimalField(
        9, 6, min_value=-90, max_value=90, required=False, allow_null=True
    )
    longitude = serializers.DecimalField(
        9, 6, min_value=-180, max_value=180, required=False, allow_null=True
    )

    def validate(self, dados):
        if (dados.get("latitude") is None) != (dados.get("longitude") is None):
            raise serializers.ValidationError("Informe latitude e longitude em conjunto.")
        return dados


class AberturaEntrada(EntradaEstrita):
    titulo = serializers.CharField(max_length=160)
    descricao = serializers.CharField()
    categoria_id = Identificador()
    publico = serializers.BooleanField()
    localizacao = LocalizacaoEntrada()


class AberturaSaida(serializers.Serializer):
    id = serializers.IntegerField()
    status = serializers.CharField()
    secretaria_id = serializers.IntegerField()
