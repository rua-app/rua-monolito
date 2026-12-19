import os

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand, CommandError
from django.db import IntegrityError, transaction

from auditoria.contexto import autoria
from chamados.encaminhamento import atribuir_categoria
from chamados.models import Categoria
from contas.models import Administrador, Cidadao, Prefeitura, Secretaria, Usuario
from contas.servicos import criar_conta, perfil_de


class Command(BaseCommand):
    help = "Carrega contas fictícias em desenvolvimento, sem redefinir senhas."

    def handle(self, *args, **options):
        if not settings.DEBUG:
            raise CommandError("A demonstração exige ambiente de desenvolvimento com DEBUG ativo.")
        senha = os.environ.get("RUA_SENHA_DEMONSTRACAO")
        if not senha:
            raise CommandError("Defina RUA_SENHA_DEMONSTRACAO no ambiente.")
        try:
            with transaction.atomic():
                self.carregar(senha)
        except (ValidationError, IntegrityError, ValueError) as erro:
            raise CommandError("Confira a senha e os vínculos da demonstração.") from erro
        self.stdout.write("Demonstração carregada.")

    def carregar(self, senha):
        def conta(modelo, apelido, nome, **dados):
            email = f"{apelido}@example.org"
            try:
                usuario = Usuario.objects.get(email=email)
            except Usuario.DoesNotExist:
                return criar_conta(modelo, nome=nome, email=email, senha=senha, **dados)
            perfil = perfil_de(usuario)
            if not isinstance(perfil, modelo) or any(
                getattr(perfil, campo) != valor for campo, valor in dados.items()
            ):
                raise CommandError("Conflito com conta existente. A carga foi cancelada.")
            return perfil

        admin = conta(Administrador, "admin", "Administração RUA")
        with autoria(admin.pk):
            aparecida = conta(
                Prefeitura,
                "aparecida",
                "Prefeitura de Aparecida",
                municipio="Aparecida de Goiânia",
                uf="GO",
            )
            goiania = conta(
                Prefeitura, "goiania", "Prefeitura de Goiânia", municipio="Goiânia", uf="GO"
            )
            obras = conta(Secretaria, "obras", "Obras de Aparecida", prefeitura=aparecida)
            limpeza = conta(Secretaria, "limpeza", "Limpeza de Aparecida", prefeitura=aparecida)
            vias = conta(Secretaria, "vias", "Vias de Goiânia", prefeitura=goiania)
            conta(Cidadao, "ana", "Ana", prefeitura=aparecida)
            conta(Cidadao, "bia", "Bia", prefeitura=aparecida)
            conta(Cidadao, "caio", "Caio", prefeitura=goiania)

            pavimentacao, _ = Categoria.objects.get_or_create(
                nome="Pavimentação",
                defaults={"descricao": "Buracos na pista e asfalto danificado."},
            )
            residuos, _ = Categoria.objects.get_or_create(
                nome="Limpeza urbana", defaults={"descricao": "Lixo e entulho em vias públicas."}
            )
            atribuir_categoria(aparecida.pk, pavimentacao.pk, obras.pk)
            atribuir_categoria(goiania.pk, pavimentacao.pk, vias.pk)
            atribuir_categoria(aparecida.pk, residuos.pk, limpeza.pk)
