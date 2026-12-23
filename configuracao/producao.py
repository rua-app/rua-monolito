"""Perfil explícito para WSGI atrás de um terminador TLS confiável."""

import logging
import os
import re
from pathlib import Path

from django.core.exceptions import ImproperlyConfigured

from . import settings as base
from .settings import *  # noqa: F403


def validar(hosts, segredo, senha, debug, documentacao):
    if debug or documentacao or os.getenv("CODESPACE_NAME"):
        raise ImproperlyConfigured("Desative DEBUG e documentação e use um ambiente dedicado.")
    if not hosts or any(
        not re.fullmatch(r"(?:[a-zA-Z0-9][a-zA-Z0-9-]*\.)+[a-zA-Z]{2,}", host) for host in hosts
    ):
        raise ImproperlyConfigured("Informe hosts DNS explícitos em ALLOWED_HOSTS.")
    if len(segredo) < 50 or len(set(segredo)) < 5 or segredo.startswith("django-insecure-"):
        raise ImproperlyConfigured("Gere uma SECRET_KEY exclusiva de alta entropia.")
    if senha == "senha-ficticia-substitua" or senha == segredo:
        raise ImproperlyConfigured("Configure uma senha de banco exclusiva.")


banco = base.DATABASES["default"]
validar(base.ALLOWED_HOSTS, base.SECRET_KEY, banco["PASSWORD"], base.DEBUG, base.DOCUMENTACAO_API)
MEDIA_ROOT = Path(base.obrigatoria("RUA_MIDIA"))
if not MEDIA_ROOT.is_absolute() or MEDIA_ROOT.resolve().is_relative_to(base.BASE_DIR.resolve()):
    raise ImproperlyConfigured("Use diretório absoluto privado fora do código para a mídia.")
if base.NOTIFICAR_EMAIL and base.URL_PUBLICA not in {f"https://{h}" for h in base.ALLOWED_HOSTS}:
    raise ImproperlyConfigured("Use uma origem pública HTTPS autorizada.")

DATABASES = {
    "default": {
        **banco,
        "CONN_MAX_AGE": base.inteiro_positivo("POSTGRES_CONEXAO_SEGUNDOS", 60),
        "CONN_HEALTH_CHECKS": True,
        "OPTIONS": {
            "connect_timeout": 5,
            "sslmode": "verify-full",
            "sslrootcert": base.obrigatoria("POSTGRES_CA"),
        },
    }
}
SECURE_SSL_REDIRECT = True
SECURE_HSTS_SECONDS = base.inteiro_positivo("RUA_HSTS_SEGUNDOS", 300)
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_REFERRER_POLICY = "same-origin"
X_FRAME_OPTIONS = "DENY"


class FormatoSeguro(logging.Formatter):
    def format(self, record):
        codigo = getattr(record, "status_code", None)
        status = codigo if isinstance(codigo, int) else "-"
        return f"{record.levelname} {record.name} HTTP={status}"


LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {"seguro": {"()": FormatoSeguro}},
    "handlers": {"console": {"class": "logging.StreamHandler", "formatter": "seguro"}},
    "root": {"handlers": ["console"], "level": "WARNING"},
    "loggers": {
        nome: {"handlers": ["console"], "level": "WARNING", "propagate": False}
        for nome in ("django", "django.server")
    },
}
