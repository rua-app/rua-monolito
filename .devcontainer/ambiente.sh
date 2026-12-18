#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
if [ -e .env ]; then
    exit 0
fi

umask 077
segredo() {
    od -An -N32 -tx1 /dev/urandom | tr -d ' \n'
}
# noclobber também protege contra outra inicialização concorrente.
set -C
sed -e "s/^SECRET_KEY=.*/SECRET_KEY=$(segredo)/" \
    -e "s/^POSTGRES_PASSWORD=.*/POSTGRES_PASSWORD=$(segredo)/" .env.exemplo > .env
