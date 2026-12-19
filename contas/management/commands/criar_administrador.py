from getpass import getpass

from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand, CommandError
from django.db import IntegrityError, transaction

from contas.models import Administrador, Usuario
from contas.servicos import criar_conta


class Command(BaseCommand):
    help = "Provisiona o primeiro administrador de negócio."

    @transaction.atomic
    def handle(self, *args, **options):
        from django.db import connection

        with connection.cursor() as cursor:
            cursor.execute("SELECT pg_advisory_xact_lock(930010)")
        if Administrador.objects.exists():
            self.stdout.write("Administrador já provisionado.")
            return
        nome = input("Nome institucional: ").strip()
        email = Usuario.objects.normalize_email(input("E-mail: "))
        if Usuario.objects.filter(email=email).exists():
            raise CommandError("Conta já cadastrada.")
        senha = getpass("Senha: ")
        if not senha.strip() or senha != getpass("Confirme a senha: "):
            raise CommandError("Verifique a senha e a confirmação.")
        try:
            criar_conta(Administrador, nome=nome, email=email, senha=senha)
        except ValidationError, IntegrityError:
            raise CommandError("Confira nome, e-mail e força da senha.") from None
        self.stdout.write("Administrador criado.")
