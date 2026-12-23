import os
from pathlib import Path

from django.core.exceptions import ImproperlyConfigured


def obrigatoria(nome):
    valor = os.environ.get(nome)
    if not valor or not valor.strip():
        raise ImproperlyConfigured(f"Variável de ambiente obrigatória ausente: {nome}.")
    return valor


BASE_DIR = Path(__file__).resolve().parent.parent
SECRET_KEY = obrigatoria("SECRET_KEY")
DEBUG = os.getenv("DEBUG", "").strip().lower() in {"true", "1", "sim"}
ALLOWED_HOSTS = [host.strip() for host in obrigatoria("ALLOWED_HOSTS").split(",") if host.strip()]
if nome_codespace := os.getenv("CODESPACE_NAME"):
    dominio = os.getenv("GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN", "app.github.dev")
    ALLOWED_HOSTS.append(f"{nome_codespace}-8000.{dominio}")

INSTALLED_APPS = [
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "rest_framework",
    "contas",
    "chamados",
    "anexos",
    "auditoria",
    "notificacoes",
]
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]
ROOT_URLCONF = "configuracao.urls"
WSGI_APPLICATION = "configuracao.wsgi.application"
ASGI_APPLICATION = "configuracao.asgi.application"

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": obrigatoria("POSTGRES_DB"),
        "USER": obrigatoria("POSTGRES_USER"),
        "PASSWORD": obrigatoria("POSTGRES_PASSWORD"),
        "HOST": obrigatoria("POSTGRES_HOST"),
        "PORT": obrigatoria("POSTGRES_PORT"),
    }
}

AUTH_USER_MODEL = "contas.Usuario"
AUTH_PASSWORD_VALIDATORS = [
    {"NAME": f"django.contrib.auth.password_validation.{validador}"}
    for validador in (
        "UserAttributeSimilarityValidator",
        "MinimumLengthValidator",
        "CommonPasswordValidator",
        "NumericPasswordValidator",
    )
]

LANGUAGE_CODE = "pt-br"
TIME_ZONE = "America/Sao_Paulo"
USE_I18N = True
USE_TZ = True
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": ["contas.autenticacao.AutenticacaoJWT"],
    "EXCEPTION_HANDLER": "configuracao.api.tratar_excecao",
    "NUM_PROXIES": 0,
    "DEFAULT_THROTTLE_RATES": {"entrada": "10/min"},
    "DEFAULT_PERMISSION_CLASSES": ["rest_framework.permissions.IsAuthenticated"],
    "DEFAULT_RENDERER_CLASSES": ["rest_framework.renderers.JSONRenderer"],
}


def inteiro_positivo(nome, padrao):
    try:
        valor = int(os.getenv(nome, padrao))
        if valor > 0:
            return valor
    except ValueError:
        pass
    raise ImproperlyConfigured(f"Informe um inteiro positivo em {nome}.")


ACESSO_MINUTOS = inteiro_positivo("ACESSO_MINUTOS", 15)
RENOVACAO_DIAS = inteiro_positivo("RENOVACAO_DIAS", 7)

MEDIA_ROOT = BASE_DIR / "midia_privada"
IMAGEM_BYTES = inteiro_positivo("IMAGEM_BYTES", 5242880)
IMAGEM_PIXELS = inteiro_positivo("IMAGEM_PIXELS", 12000000)
IMAGENS_POR_ORIGEM = inteiro_positivo("IMAGENS_POR_ORIGEM", 5)

GOOGLE_CLIENT_IDS = [
    valor.strip() for valor in os.getenv("GOOGLE_CLIENT_IDS", "").split(",") if valor.strip()
]

NOTIFICAR_EMAIL = os.getenv("NOTIFICAR_EMAIL", "").lower() in {"true", "1", "sim"}
URL_PUBLICA = obrigatoria("URL_PUBLICA").rstrip("/") if NOTIFICAR_EMAIL else ""
EMAIL_HOST = os.getenv("EMAIL_HOST", "localhost")
EMAIL_PORT = inteiro_positivo("EMAIL_PORT", 25)
EMAIL_TIMEOUT = 5
DEFAULT_FROM_EMAIL = os.getenv("DEFAULT_FROM_EMAIL", "rua@localhost")

DOCUMENTACAO_API = os.getenv("DOCUMENTACAO_API", "false").lower() in {"1", "true", "sim"}
