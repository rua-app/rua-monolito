"""Instalação opcional por usuário, com a distribuição oficial do npm."""

import base64
import hashlib
import os
import platform
import tarfile
import tempfile
import urllib.request
from pathlib import Path

VERSAO = "0.179.0"
PACOTES = {
    "x86_64": (
        "x64",
        "4+3scHuHLyLkwveuIEifTvBeNJq+P66Y1S/e/b6DhJ07egobs0yjfLqDt4eLgrKHqGjjZOZGPC7D6ExlGWBMqA==",
    ),
    "aarch64": (
        "arm64",
        "lC8ru79BqsM45MgS5GD7oRYKucRp7KrKrSPkk9WMecOZPJ2M9HQc/RAHn7kujvevS5UDQG1d+eBAExAvL9jTzg==",
    ),
}


def instalar():
    maquina = platform.machine()
    if platform.system() != "Linux" or maquina not in PACOTES or os.getuid() == 0:
        raise SystemExit("Use Linux x86_64 ou aarch64 com seu usuário de desenvolvimento.")
    arquitetura, integridade = PACOTES[maquina]
    pasta = Path.home() / ".local"
    destino = pasta / "share" / f"codex-{VERSAO}"
    executavel = destino / f"{maquina}-unknown-linux-musl" / "bin" / "codex"
    atalho = pasta / "bin" / "codex"
    if atalho.is_symlink() and atalho.resolve() == executavel and executavel.is_file():
        return
    if atalho.is_symlink() or atalho.exists() or destino.exists():
        raise SystemExit("Confira a instalação existente antes de prosseguir.")
    destino.parent.mkdir(parents=True, exist_ok=True)
    atalho.parent.mkdir(parents=True, exist_ok=True)
    url = f"https://registry.npmjs.org/@openai/codex/-/codex-{VERSAO}-linux-{arquitetura}.tgz"
    with tempfile.TemporaryDirectory(dir=destino.parent) as temporario:
        arquivo = Path(temporario) / "codex.tgz"
        with urllib.request.urlopen(url, timeout=120) as resposta, arquivo.open("wb") as saida:
            while bloco := resposta.read(1024 * 1024):
                saida.write(bloco)
        with arquivo.open("rb") as entrada:
            if hashlib.file_digest(entrada, "sha512").digest() != base64.b64decode(integridade):
                raise SystemExit("Falha de integridade do pacote.")
        with tarfile.open(arquivo) as pacote:
            pacote.extractall(temporario, filter="data")
        (Path(temporario) / "package" / "vendor").rename(destino)
    atalho.symlink_to(executavel)


if __name__ == "__main__":
    instalar()
