from django.db.models import F
from rest_framework import serializers
from rest_framework.generics import ListAPIView

from configuracao.api import EntradaEstrita, Identificador, Paginacao, parametros_paginados

from .consultas import visiveis_para


def limite(maximo):
    return serializers.DecimalField(9, 6, min_value=-maximo, max_value=maximo, required=False)


class Area(EntradaEstrita):
    sul = limite(90)
    oeste = limite(180)
    norte = limite(90)
    leste = limite(180)
    categoria = Identificador(required=False)

    def validate(self, dados):
        limites = {"sul", "oeste", "norte", "leste"}
        if limites.intersection(dados):
            if not limites.issubset(dados):
                raise serializers.ValidationError("Informe sul, oeste, norte e leste em conjunto.")
            if dados["sul"] > dados["norte"] or dados["oeste"] > dados["leste"]:
                raise serializers.ValidationError("Os limites da área estão invertidos.")
        return dados


class Ponto(serializers.Serializer):
    id = serializers.IntegerField()
    latitude = serializers.FloatField()
    longitude = serializers.FloatField()
    categoria = serializers.CharField(source="nome_categoria")
    status = serializers.CharField()


class Mapa(ListAPIView):
    pagination_class = Paginacao
    serializer_class = Ponto

    def get_queryset(self):
        area = parametros_paginados(self.request, Area)
        pontos = visiveis_para(self.request.user).filter(
            localizacao__latitude__range=(area.get("sul", -90), area.get("norte", 90)),
            localizacao__longitude__range=(area.get("oeste", -180), area.get("leste", 180)),
        )
        if "categoria" in area:
            pontos = pontos.filter(categoria_id=area["categoria"])
        return pontos.order_by("id").values(
            "id",
            "status",
            latitude=F("localizacao__latitude"),
            longitude=F("localizacao__longitude"),
            nome_categoria=F("categoria__nome"),
        )
