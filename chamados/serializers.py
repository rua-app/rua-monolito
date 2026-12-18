from rest_framework import serializers


class CategoriaSaida(serializers.Serializer):
    id = serializers.IntegerField()
    nome = serializers.CharField()
    descricao = serializers.CharField()
