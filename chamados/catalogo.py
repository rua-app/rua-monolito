from django.db import IntegrityError, transaction
from rest_framework import serializers
from rest_framework.exceptions import NotFound, PermissionDenied, ValidationError
from rest_framework.generics import get_object_or_404
from rest_framework.response import Response
from rest_framework.views import APIView

from auditoria.contexto import escrita
from configuracao.api import BooleanoExplicito, EntradaEstrita, Identificador
from contas.models import Administrador, Prefeitura
from contas.servicos import perfil_de, prefeitura_ativa

from .encaminhamento import atribuir_categoria, vinculo_local
from .models import Categoria


class DadosCategoria(EntradaEstrita):
    nome = serializers.CharField(max_length=100)
    descricao = serializers.CharField()
    ativo = BooleanoExplicito(required=False)


def salvar_categoria(request, pk=None):
    if not isinstance(perfil_de(request.user), Administrador):
        raise PermissionDenied("Catálogo restrito ao administrador.")
    entrada = DadosCategoria(data=request.data, partial=pk is not None)
    entrada.is_valid(raise_exception=True)
    if not entrada.validated_data:
        raise ValidationError("Informe os dados da categoria.")
    try:
        with transaction.atomic():
            categoria = (
                Categoria()
                if pk is None
                else get_object_or_404(Categoria.objects.select_for_update(), pk=pk)
            )
            for campo, valor in entrada.validated_data.items():
                setattr(categoria, campo, valor)
            categoria.full_clean()
            categoria.save()
    except IntegrityError as erro:
        raise ValidationError("Não foi possível gravar esta categoria.") from erro
    return Response(
        {"id": categoria.pk, **DadosCategoria(categoria).data}, status=201 if pk is None else 200
    )


class EdicaoCategoria(APIView):
    @escrita
    def patch(self, request, pk):
        return salvar_categoria(request, pk)


class Destino(EntradaEstrita):
    secretaria_id = Identificador()


class Responsavel(APIView):
    def validar(self, cidade, categoria):
        perfil = perfil_de(self.request.user)
        if isinstance(perfil, Prefeitura):
            if perfil.pk != cidade:
                raise NotFound("Registro não encontrado.")
        elif not isinstance(perfil, Administrador):
            raise PermissionDenied("Gestão restrita ao município e ao administrador.")
        prefeitura_ativa(cidade)
        return get_object_or_404(Categoria.objects.select_for_update(), pk=categoria)

    @transaction.atomic
    def get(self, request, cidade, categoria):
        item = self.validar(cidade, categoria)
        atual = vinculo_local(cidade, categoria)
        return Response(
            {
                "secretaria_id": atual.secretaria_id if atual else None,
                "disponivel": bool(item.ativo and atual and atual.secretaria.usuario.is_active),
            }
        )

    @transaction.atomic
    @escrita
    def put(self, request, cidade, categoria):
        self.validar(cidade, categoria)
        entrada = Destino(data=request.data)
        entrada.is_valid(raise_exception=True)
        destino = entrada.validated_data["secretaria_id"]
        atual = vinculo_local(cidade, categoria)
        if atual and atual.secretaria_id != destino:
            atual.delete()
        atribuir_categoria(cidade, categoria, destino)
        return Response(entrada.validated_data)

    @transaction.atomic
    @escrita
    def delete(self, request, cidade, categoria):
        self.validar(cidade, categoria)
        atual = vinculo_local(cidade, categoria)
        if atual:
            atual.delete()
        return Response(status=204)
