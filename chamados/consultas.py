from datetime import datetime, time, timedelta

from django.db.models import Q
from django.utils import timezone

from contas.models import Cidadao, Prefeitura, Secretaria
from contas.servicos import perfil_de

from .models import Chamado


def visiveis_para(usuario):
    chamados = Chamado.objects.all()
    if not usuario.is_authenticated or not usuario.is_active:
        return chamados.none()
    perfil = perfil_de(usuario)
    if isinstance(perfil, Cidadao):
        # A subconsulta relê a residência até quando o objeto de sessão foi carregado antes.
        residencia = Cidadao.objects.filter(pk=usuario.pk, usuario__is_active=True).values(
            "prefeitura_id"
        )
        return chamados.filter(
            Q(secretaria__prefeitura_id__in=residencia)
            & (Q(publico=True) | Q(cidadao_id=usuario.pk))
        )
    if isinstance(perfil, Prefeitura):
        return chamados.filter(secretaria__prefeitura_id=usuario.pk)
    if isinstance(perfil, Secretaria):
        return chamados.filter(secretaria_id=usuario.pk)
    return chamados.none()


def limites_periodo(inicio=None, fim=None, campo="criado_em"):
    def meia_noite(dia):
        return timezone.make_aware(datetime.combine(dia, time.min), timezone.get_default_timezone())

    limites = {}
    if inicio:
        limites[f"{campo}__gte"] = meia_noite(inicio)
    if fim:
        limites[f"{campo}__lt"] = meia_noite(fim + timedelta(days=1))
    return limites


def filtrar_chamados(usuario, filtros):
    consulta = visiveis_para(usuario)
    if filtros.get("acompanhados"):
        consulta = consulta.filter(
            acompanhamentos__cidadao_id=usuario.pk, acompanhamentos__ativo=True, publico=True
        )
    if filtros.get("meus"):
        consulta = consulta.filter(cidadao_id=usuario.pk)
    if "categoria" in filtros:
        consulta = consulta.filter(categoria_id=filtros["categoria"])
    if "secretaria" in filtros:
        consulta = consulta.filter(secretaria_id=filtros["secretaria"])
    if "status" in filtros:
        consulta = consulta.filter(status=filtros["status"])
    return consulta.filter(**limites_periodo(filtros.get("inicio"), filtros.get("fim")))
