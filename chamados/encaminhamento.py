from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Count, Q

from contas.models import Secretaria
from contas.servicos import prefeitura_ativa

from .models import Categoria, SecretariaCategoria


def categorias_disponiveis(prefeitura_id):
    return (
        Categoria.objects.filter(
            ativo=True,
            coberturas__secretaria__prefeitura_id=prefeitura_id,
            coberturas__secretaria__prefeitura__usuario__is_active=True,
        )
        .annotate(
            destinos=Count("coberturas__secretaria_id"),
            ativos=Count(
                "coberturas__secretaria_id",
                filter=Q(coberturas__secretaria__usuario__is_active=True),
            ),
        )
        .filter(destinos=1, ativos=1)
        .order_by("nome", "id")
    )


def vinculo_local(prefeitura_id, categoria_id):
    try:
        return SecretariaCategoria.objects.select_related("secretaria__usuario").get(
            secretaria__prefeitura_id=prefeitura_id, categoria_id=categoria_id
        )
    except SecretariaCategoria.DoesNotExist:
        return None
    except SecretariaCategoria.MultipleObjectsReturned:
        raise ValidationError(
            "Configuração ambígua. Há mais de uma secretaria responsável."
        ) from None


def validar_categoria(categoria_id):
    try:
        return Categoria.objects.select_for_update().get(pk=categoria_id, ativo=True)
    except Categoria.DoesNotExist:
        raise ValidationError({"categoria_id": "Selecione uma categoria ativa."}) from None


@transaction.atomic
def atribuir_categoria(prefeitura_id, categoria_id, secretaria_id):
    prefeitura_ativa(prefeitura_id)
    validar_categoria(categoria_id)
    return _gravar_destino(prefeitura_id, categoria_id, secretaria_id, substituir=False)


def substituir_responsavel(prefeitura_id, categoria, secretaria_id):
    """A prefeitura e a categoria devem estar bloqueadas pela gestão municipal."""
    if not categoria.ativo:
        raise ValidationError({"categoria_id": "Selecione uma categoria ativa."})
    return _gravar_destino(prefeitura_id, categoria.pk, secretaria_id, substituir=True)


def _gravar_destino(prefeitura_id, categoria_id, secretaria_id, *, substituir):
    if not Secretaria.objects.filter(
        pk=secretaria_id, prefeitura_id=prefeitura_id, usuario__is_active=True
    ).exists():
        raise ValidationError({"secretaria_id": "Selecione uma secretaria ativa desta cidade."})
    vinculo = vinculo_local(prefeitura_id, categoria_id)
    if vinculo:
        if vinculo.secretaria_id == secretaria_id:
            return vinculo
        if not substituir:
            raise ValidationError("Esta categoria já possui responsável neste município.")
        vinculo.delete()
    return SecretariaCategoria.objects.create(
        secretaria_id=secretaria_id, categoria_id=categoria_id
    )


@transaction.atomic
def resolver_secretaria(prefeitura_id, categoria_id):
    prefeitura_ativa(prefeitura_id)
    validar_categoria(categoria_id)
    vinculo = vinculo_local(prefeitura_id, categoria_id)
    if not vinculo or not vinculo.secretaria.usuario.is_active:
        raise ValidationError({"categoria_id": "Sem atendimento para esta categoria no município."})
    return vinculo.secretaria
