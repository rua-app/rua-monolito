from django.core.exceptions import ValidationError
from django.db import transaction

from .models import PERFIS, Usuario


def associar_perfil(usuario, modelo, **dados):
    """O save do perfil serializa as associações pela chave compartilhada."""
    if modelo not in PERFIS:
        raise ValidationError("Perfil desconhecido.")
    return modelo.objects.create(usuario=usuario, **dados)


@transaction.atomic
def criar_conta(modelo, *, nome, email, senha=None, google_sub=None, **dados):
    usuario = Usuario.objects.create_user(email, nome, senha, google_sub=google_sub)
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
