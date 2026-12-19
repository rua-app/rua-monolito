from rest_framework import serializers

from configuracao.api import EntradaEstrita, Identificador

from .models import Prefeitura
from .servicos import perfil_de


class EntradaLogin(EntradaEstrita):
    email = serializers.EmailField(max_length=254)
    senha = serializers.CharField(write_only=True, trim_whitespace=False, max_length=4096)


class EntradaRenovacao(EntradaEstrita):
    renovacao = serializers.CharField(write_only=True, max_length=4096)


class BuscaMunicipio(EntradaEstrita):
    busca = serializers.CharField(allow_blank=True)


class MunicipioSaida(serializers.Serializer):
    id = serializers.IntegerField(source="pk")
    municipio = serializers.CharField()
    uf = serializers.CharField()


class ContaSaida(serializers.Serializer):
    id = serializers.IntegerField()
    nome = serializers.CharField()
    email = serializers.EmailField()
    perfil = serializers.SerializerMethodField()
    prefeitura = serializers.SerializerMethodField()

    def get_perfil(self, usuario):
        return perfil_de(usuario)._meta.model_name

    def get_prefeitura(self, usuario):
        perfil = perfil_de(usuario)
        cidade = perfil if isinstance(perfil, Prefeitura) else getattr(perfil, "prefeitura", None)
        if cidade:
            return MunicipioSaida(cidade).data
        return None


class CadastroCidadao(EntradaEstrita):
    nome = serializers.CharField(max_length=150)
    email = serializers.EmailField(max_length=254)
    senha = serializers.CharField(write_only=True, trim_whitespace=False, max_length=4096)
    prefeitura_id = Identificador()

    def validate_senha(self, valor):
        if not valor.strip():
            raise serializers.ValidationError("Informe a senha.")
        return valor


class EdicaoCidadao(EntradaEstrita):
    nome = serializers.CharField(max_length=150, required=False)
    prefeitura_id = Identificador(required=False)

    def validate(self, dados):
        if not dados:
            raise serializers.ValidationError("Informe o nome ou a prefeitura.")
        return dados
