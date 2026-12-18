from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction

from contas.models import Cidadao
from contas.servicos import perfil_de

from .encaminhamento import resolver_secretaria
from .models import Chamado, Localizacao


def municipio_de_abertura(cidadao):
    """No MVP, o endereço informado pertence à cidade de residência declarada."""
    return cidadao.prefeitura_id


@transaction.atomic
def abrir_chamado(usuario, *, titulo, descricao, categoria_id, publico, localizacao):
    autor = perfil_de(usuario)
    if not isinstance(autor, Cidadao):
        raise PermissionDenied("Somente cidadãos podem abrir chamados.")
    cidade_id = municipio_de_abertura(autor)
    secretaria = resolver_secretaria(cidade_id, categoria_id)
    # Mesma ordem de bloqueios da mudança de residência.
    atual = Cidadao.objects.select_for_update().get(pk=usuario.pk)
    if municipio_de_abertura(atual) != cidade_id:
        raise ValidationError("A residência mudou. Consulte novamente as categorias disponíveis.")
    endereco = Localizacao.objects.create(**localizacao)
    return Chamado.objects.create(
        titulo=titulo,
        descricao=descricao,
        categoria_id=categoria_id,
        publico=publico,
        secretaria=secretaria,
        cidadao=atual,
        localizacao=endereco,
    )
