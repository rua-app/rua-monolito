"""Inicializa o .env local sem alterar credenciais existentes."""

import os
import secrets
from pathlib import Path

raiz = Path(__file__).resolve().parents[1]
modelo = (raiz / ".env.exemplo").read_text(encoding="utf-8")
for exemplo in ("chave-ficticia-substitua", "senha-ficticia-substitua"):
    modelo = modelo.replace(exemplo, secrets.token_hex(32))

try:
    arquivo = os.open(raiz / ".env", os.O_CREAT | os.O_WRONLY | os.O_EXCL, 0o600)
except FileExistsError:
    print("Arquivo .env existente preservado.")
else:
    with os.fdopen(arquivo, "w", encoding="utf-8", newline="\n") as saida:
        saida.write(modelo)
