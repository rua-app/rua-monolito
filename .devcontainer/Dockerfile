FROM python:3.14-slim
COPY --from=ghcr.io/astral-sh/uv:0.14.0 /uv /usr/local/bin/uv
ARG USUARIO_UID=1000
ARG USUARIO_GID=1000
RUN apt-get update && apt-get install -y --no-install-recommends \
        ca-certificates curl git git-lfs postgresql-client ripgrep \
    && rm -rf /var/lib/apt/lists/*
RUN set -eu; \
    test "$USUARIO_UID" -gt 0 && test "$USUARIO_GID" -gt 0 || exit 1; \
    if getent passwd "$USUARIO_UID" || getent passwd rua; then \
        echo "UID ou usuário de desenvolvimento já ocupado" >&2; exit 1; \
    fi; \
    if ! getent group "$USUARIO_GID"; then groupadd --gid "$USUARIO_GID" rua; fi; \
    useradd --uid "$USUARIO_UID" --gid "$USUARIO_GID" --create-home --shell /bin/bash rua; \
    install -d -o rua -g "$USUARIO_GID" /workspace /workspace/.venv /home/rua/.local /home/rua/.local/bin
ENV PATH="/home/rua/.local/bin:${PATH}"
USER rua
WORKDIR /workspace
