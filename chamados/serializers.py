from datetime import date

from rest_framework import serializers

from configuracao.api import EntradaEstrita, Identificador

from .models import Localizacao, StatusChamado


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


class Periodo(EntradaEstrita):
    inicio = serializers.DateField(required=False)
    fim = serializers.DateField(required=False)

    def validate(self, dados):
        inicio, fim = dados.get("inicio"), dados.get("fim")
        if fim == date.max or (inicio and fim and inicio > fim):
            raise serializers.ValidationError("Intervalo de datas inválido.")
        return dados


class FiltrosChamado(Periodo):
    acompanhados = serializers.BooleanField(required=False)
    meus = serializers.BooleanField(required=False)
    categoria = Identificador(required=False)
    secretaria = Identificador(required=False)
    status = serializers.ChoiceField(choices=StatusChamado.choices, required=False)


class ResumoChamado(AberturaSaida):
    titulo = serializers.CharField()
    publico = serializers.BooleanField()
    categoria_id = serializers.IntegerField()
    categoria = serializers.CharField(source="categoria.nome")
    criado_em = serializers.DateTimeField()


class LocalizacaoSaida(serializers.ModelSerializer):
    class Meta:
        model = Localizacao
        fields = ["endereco", "bairro", "referencia", "cep", "latitude", "longitude"]


class DetalheChamado(ResumoChamado):
    descricao = serializers.CharField()
    localizacao = LocalizacaoSaida()


class EtapaEntrada(EntradaEstrita):
    descricao = serializers.CharField()


class EtapaSaida(serializers.Serializer):
    id = serializers.IntegerField()
    descricao = serializers.CharField()
    criado_em = serializers.DateTimeField()
    orgao = serializers.CharField(source="autor.nome")


class StatusEntrada(EntradaEstrita):
    status = serializers.ChoiceField(choices=StatusChamado.choices)
