import logging
from functools import partial

from django.conf import settings
from django.core.mail import send_mail
from django.db import transaction
from django.db.models import Q

from chamados.consultas import visiveis_para
from contas.models import Cidadao

from .models import Notificacao


def destinatarios(chamado):
    # RN001 para o conjunto de moradores, sem uma consulta por seguidor.
    criterio = Q(pk=chamado.cidadao_id)
    if chamado.publico:
        seguidores = chamado.acompanhamentos.filter(ativo=True).values("cidadao_id")
        criterio |= Q(pk__in=seguidores)
    return Cidadao.objects.filter(
        criterio,
        prefeitura_id=chamado.secretaria.prefeitura_id,
        usuario__is_active=True,
        usuario__is_staff=False,
        usuario__is_superuser=False,
    )


def avisos_para(usuario):
    return Notificacao.objects.filter(
        destinatario_id=usuario.pk, chamado__in=visiveis_para(usuario)
    )


def enviar_email(pk):
    try:
        aviso = Notificacao.objects.select_related("chamado__secretaria").get(pk=pk)
        pessoa = (
            destinatarios(aviso.chamado)
            .select_related("usuario")
            .filter(pk=aviso.destinatario_id)
            .first()
        )
        if pessoa is None or not avisos_para(pessoa.usuario).filter(pk=pk).exists():
            return
        link = f"{settings.URL_PUBLICA}/api/v1/chamados/{aviso.chamado_id}/"
        send_mail(
            "Atualização no RUA",
            f"Entre na sua conta para consultar a atualização.\n{link}",
            settings.DEFAULT_FROM_EMAIL,
            [pessoa.usuario.email],
        )
    except Exception:
        # A transação já terminou. Não registrar mensagem, endereço ou exceção do canal.
        logging.getLogger(__name__).warning("Não foi possível enviar o aviso por e-mail.")


def notificar(chamado, mensagem):
    """Executar na transação auditada da equipe de atendimento."""
    avisos = Notificacao.objects.bulk_create(
        [
            Notificacao(destinatario_id=pk, chamado=chamado, mensagem=mensagem)
            for pk in destinatarios(chamado).values_list("pk", flat=True)
        ]
    )
    if settings.NOTIFICAR_EMAIL:
        for aviso in avisos:
            transaction.on_commit(partial(enviar_email, aviso.pk))
