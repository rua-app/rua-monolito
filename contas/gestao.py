from django.db import IntegrityError, transaction
from rest_framework import serializers
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.generics import ListAPIView, RetrieveAPIView
from rest_framework.response import Response

from auditoria.contexto import escrita
from configuracao.api import BooleanoExplicito, EntradaEstrita, Paginacao

from .models import Administrador, Prefeitura, Usuario
from .servicos import criar_conta, perfil_de


class DadosOrgao(EntradaEstrita):
    nome = serializers.CharField(max_length=150)
    email = serializers.EmailField(max_length=254)
    senha = serializers.CharField(write_only=True, trim_whitespace=False, max_length=4096)

    def validate_senha(self, valor):
        if not valor.strip():
            raise ValidationError("Informe a senha.")
        return valor


class NovaPrefeitura(DadosOrgao):
    municipio = serializers.CharField(max_length=120)
    uf = serializers.CharField(min_length=2, max_length=2)


class EdicaoOrgao(EntradaEstrita):
    nome = serializers.CharField(max_length=150, required=False)
    email = serializers.EmailField(max_length=254, required=False)
    ativo = BooleanoExplicito(required=False, source="is_active")

    def validate_email(self, valor):
        email = Usuario.objects.normalize_email(valor)
        if len(email) > self.fields["email"].max_length:
            raise ValidationError("O e-mail normalizado excede 254 caracteres.")
        return email

    def validate(self, dados):
        if not dados:
            raise ValidationError("Informe uma alteração.")
        return dados


class OrgaoSaida(serializers.Serializer):
    id = serializers.IntegerField(source="pk")
    nome = serializers.CharField(source="usuario.nome")
    email = serializers.EmailField(source="usuario.email")
    ativo = serializers.BooleanField(source="usuario.is_active")


class PrefeituraSaida(OrgaoSaida):
    municipio = serializers.CharField()
    uf = serializers.CharField()


def gravar(operacao):
    try:
        with transaction.atomic():
            return operacao()
    except IntegrityError as erro:
        if getattr(erro.__cause__, "sqlstate", None) != "23505":
            raise
        raise ValidationError("Conta ou órgão já cadastrado.") from None


def editar_conta(orgao, dados):
    conta = orgao.usuario
    for campo, valor in dados.items():
        setattr(conta, campo, valor)
    conta.save(update_fields=list(dados))
    return orgao


class GestaoPrefeitura:
    serializer_class = PrefeituraSaida

    def get_queryset(self):
        if not isinstance(perfil_de(self.request.user), Administrador):
            raise PermissionDenied("Apenas administradores gerenciam prefeituras.")
        consulta = Prefeitura.objects.select_related("usuario").order_by("municipio", "uf")
        return consulta.select_for_update() if self.request.method == "PATCH" else consulta


class Prefeituras(GestaoPrefeitura, ListAPIView):
    pagination_class = Paginacao

    @escrita
    def post(self, request):
        self.get_queryset()
        entrada = NovaPrefeitura(data=request.data)
        entrada.is_valid(raise_exception=True)
        cidade = gravar(lambda: criar_conta(Prefeitura, **entrada.validated_data))
        return Response(self.get_serializer(cidade).data, status=201)


class DetalhePrefeitura(GestaoPrefeitura, RetrieveAPIView):
    @escrita
    def patch(self, request, pk):
        def alterar():
            cidade = self.get_object()
            entrada = EdicaoOrgao(data=request.data)
            entrada.is_valid(raise_exception=True)
            return editar_conta(cidade, entrada.validated_data)

        return Response(self.get_serializer(gravar(alterar)).data)
