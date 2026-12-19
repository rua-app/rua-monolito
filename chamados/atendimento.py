from django.core.exceptions import PermissionDenied, ValidationError
from django.shortcuts import get_object_or_404
from rest_framework.exceptions import APIException

from auditoria.contexto import servico
from contas.models import Prefeitura, Secretaria
from contas.servicos import perfil_de
from notificacoes.servicos import notificar

from .consultas import visiveis_para
from .models import Etapa, StatusChamado

PROXIMO_STATUS = {
    StatusChamado.EM_ANALISE: StatusChamado.ABERTO,
    StatusChamado.ABERTO: StatusChamado.FECHADO,
}


class ConflitoDeStatus(APIException):
    status_code = 409
    default_detail = "Transição incompatível com o status atual. Atualize o chamado."
    default_code = "transicao_invalida"


def exigir_equipe(usuario):
    if not isinstance(perfil_de(usuario), (Prefeitura, Secretaria)):
        raise PermissionDenied("Apenas a equipe responsável pode registrar o atendimento.")


def chamado_para_atendimento(usuario, chamado_id):
    chamado = get_object_or_404(
        visiveis_para(usuario).select_for_update(of=("self",)), pk=chamado_id
    )
    exigir_equipe(usuario)
    return chamado


@servico
def registrar_etapa(usuario, chamado_id, descricao):
    descricao = descricao.strip()
    if not descricao:
        raise ValidationError({"descricao": "Informe a descrição da etapa."})
    chamado = chamado_para_atendimento(usuario, chamado_id)
    etapa = Etapa.objects.create(chamado=chamado, autor=usuario, descricao=descricao)
    notificar(chamado, "Nova etapa publicada no chamado.")
    return etapa


@servico
def alterar_status(usuario, chamado_id, status):
    chamado = chamado_para_atendimento(usuario, chamado_id)
    if chamado.status not in PROXIMO_STATUS or PROXIMO_STATUS[chamado.status] != status:
        raise ConflitoDeStatus()
    chamado.status = status
    chamado.save(update_fields=["status"])
    notificar(chamado, "O status do chamado mudou.")
    return chamado
