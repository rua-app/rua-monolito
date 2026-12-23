from datetime import timedelta
from uuid import UUID, uuid4

import jwt
from django.conf import settings
from django.contrib.auth.hashers import check_password
from django.db import transaction
from django.utils import timezone
from django.views.decorators.debug import sensitive_variables
from rest_framework.authentication import BaseAuthentication, get_authorization_header
from rest_framework.exceptions import AuthenticationFailed

from .models import Renovacao, Secretaria, Usuario
from .servicos import perfil_de

CREDENCIAL_INVALIDA = "Credencial inválida ou expirada."
ENTRADA_INVALIDA = "E-mail ou senha inválidos."


def contas_com_perfil():
    return Usuario.objects.select_related(
        "administrador", "prefeitura", "cidadao__prefeitura", "secretaria__prefeitura__usuario"
    )


def pode_entrar(usuario):
    perfil = perfil_de(usuario)
    return (
        usuario.is_active
        and perfil is not None
        and (not isinstance(perfil, Secretaria) or perfil.prefeitura.usuario.is_active)
    )


@sensitive_variables()
def autenticar(email, senha):
    email = Usuario.objects.normalize_email(email)
    try:
        usuario = contas_com_perfil().get(email=email)
    except Usuario.DoesNotExist:
        # Mantém o custo do hash também quando a conta não existe.
        Usuario().set_password(senha)
    else:
        if check_password(senha, usuario.password) and pode_entrar(usuario):
            return usuario
    raise AuthenticationFailed(ENTRADA_INVALIDA)


def emitir(usuario):
    agora = timezone.now()
    fim = agora + timedelta(days=settings.RENOVACAO_DIAS)
    renovacao = Renovacao.objects.create(usuario=usuario, expira_em=fim)

    def assinar(tipo, identificador, expira_em):
        return jwt.encode(
            {
                "iss": "rua",
                "aud": "rua-api",
                "sub": str(usuario.pk),
                "tipo": tipo,
                "jti": str(identificador),
                "iat": agora,
                "exp": expira_em,
            },
            settings.SECRET_KEY,
            algorithm="HS256",
        )

    return {
        "acesso": assinar("acesso", uuid4(), agora + timedelta(minutes=settings.ACESSO_MINUTOS)),
        "renovacao": assinar("renovacao", renovacao.pk, fim),
    }


@sensitive_variables()
def validar(credencial, tipo):
    try:
        dados = jwt.decode(
            credencial,
            settings.SECRET_KEY,
            algorithms=["HS256"],
            issuer="rua",
            audience="rua-api",
            options={"require": ["exp", "iat", "iss", "aud", "sub", "jti", "tipo"]},
        )
        if dados["tipo"] == tipo:
            usuario = contas_com_perfil().get(pk=int(dados["sub"]))
            if pode_entrar(usuario):
                return usuario, UUID(dados["jti"])
    except jwt.InvalidTokenError, Usuario.DoesNotExist, ValueError, TypeError:
        pass
    raise AuthenticationFailed(CREDENCIAL_INVALIDA)


@transaction.atomic
@sensitive_variables()
def consumir(credencial, *, encerrar=False):
    usuario, chave = validar(credencial, "renovacao")
    try:
        registro = Renovacao.objects.select_for_update().get(
            pk=chave, usuario=usuario, expira_em__gt=timezone.now()
        )
    except Renovacao.DoesNotExist:
        raise AuthenticationFailed(CREDENCIAL_INVALIDA) from None
    registro.delete()
    if not encerrar:
        return emitir(usuario)


class AutenticacaoJWT(BaseAuthentication):
    @sensitive_variables()
    def authenticate(self, request):
        partes = get_authorization_header(request).split()
        if not partes:
            return None
        if len(partes) != 2 or partes[0].lower() != b"bearer":
            raise AuthenticationFailed(CREDENCIAL_INVALIDA)
        return validar(partes[1], "acesso")

    def authenticate_header(self, request):
        return "Bearer"
