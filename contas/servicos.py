from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction

from auditoria.contexto import atual, autoria, servico

from .models import PERFIS, Cidadao, Prefeitura, Usuario


def associar_perfil(usuario, modelo, **dados):
    """O save do perfil serializa as associações pela chave compartilhada."""
    if modelo not in PERFIS:
        raise ValidationError("Perfil desconhecido.")
    return modelo.objects.create(usuario=usuario, **dados)


@transaction.atomic
def criar_conta(modelo, *, nome, email, senha=None, google_sub=None, **dados):
    usuario = Usuario.objects.create_user(email, nome, senha, google_sub=google_sub)
    with autoria(int(atual() or usuario.pk)):
        return associar_perfil(usuario, modelo, **dados)


def perfil_de(usuario):
    """Considera apenas contas de negócio com um único vínculo."""
    perfis = [
        perfil
        for modelo in PERFIS
        if (perfil := getattr(usuario, modelo._meta.model_name, None)) is not None
    ]
    if len(perfis) == 1 and not usuario.is_superuser and not usuario.is_staff:
        return perfis[0]
    return None


def prefeitura_ativa(prefeitura_id):
    """Executar dentro da transação que vai usar o vínculo."""
    try:
        cidade = Prefeitura.objects.select_for_update().get(pk=prefeitura_id)
        # Leia a conta após obter o bloqueio, inclusive se outra transação acabou de liberá-lo.
        if not cidade.usuario.is_active:
            raise Prefeitura.DoesNotExist
        return cidade
    except Prefeitura.DoesNotExist:
        raise ValidationError({"prefeitura_id": "Escolha uma prefeitura ativa."}) from None


@transaction.atomic
def cadastrar_cidadao(*, nome, email, prefeitura_id, senha=None, google_sub=None):
    prefeitura = prefeitura_ativa(prefeitura_id)
    try:
        return criar_conta(
            Cidadao,
            nome=nome,
            email=email,
            senha=senha,
            google_sub=google_sub,
            prefeitura=prefeitura,
        )
    except IntegrityError as erro:
        if getattr(erro.__cause__, "sqlstate", None) != "23505":
            raise
        raise ValidationError({"email": "Não foi possível cadastrar esta conta."}) from None


@servico
def editar_cidadao(usuario, *, nome=None, prefeitura_id=None):
    cidade = prefeitura_ativa(prefeitura_id) if prefeitura_id else None
    conta = Usuario.objects.select_for_update().get(pk=usuario.pk)
    cidadao = Cidadao.objects.select_for_update().get(usuario=conta)
    if nome is not None and nome != conta.nome:
        conta.nome = nome
        conta.save(update_fields=["nome"])
    if cidade and cidade.pk != cidadao.prefeitura_id:
        cidadao.prefeitura = cidade
        cidadao.save(update_fields=["prefeitura"])
    return conta
