#!/bin/sh
set -eu
test "$(id -u)" -ne 0 || { echo "Use o usuário de desenvolvimento sem privilégios." >&2; exit 1; }
git status --short >/dev/null
mkdir -p .venv
test -w .venv || { echo "Confira o proprietário do volume de .venv." >&2; exit 1; }
uv sync --locked
if ! timeout 60 sh -c '
    until pg_isready -q -h "$POSTGRES_HOST" -p "$POSTGRES_PORT" -U "$POSTGRES_USER" \
        -d "$POSTGRES_DB" -t 3; do
        sleep 2
    done
'; then
    echo "PostgreSQL indisponível após 60 segundos." >&2
    exit 1
fi
uv run --locked python manage.py migrate --noinput
uv run --locked python manage.py check
