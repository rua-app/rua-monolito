from rest_framework import serializers

from configuracao.api import EntradaEstrita

from .models import Prefeitura
from .servicos import perfil_de


class EntradaLogin(EntradaEstrita):
    email = serializers.EmailField(max_length=254)
    senha = serializers.CharField(write_only=True, trim_whitespace=False, max_length=4096)


class EntradaRenovacao(EntradaEstrita):
    renovacao = serializers.CharField(write_only=True, max_length=4096)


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
