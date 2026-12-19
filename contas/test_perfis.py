import os
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from unittest.mock import patch

from django.core.exceptions import ValidationError
from django.core.management import call_command
from django.core.management.base import CommandError
from django.db import IntegrityError, connection, transaction
from django.db.models.deletion import ProtectedError
from django.test import TransactionTestCase, override_settings

from auditoria.contexto import autoria

from .cenarios import HASH_DE_TESTE, SENHA, CenarioMunicipal, carregar
from .models import Administrador, Cidadao, Prefeitura, Secretaria, Usuario
from .servicos import associar_perfil, criar_conta, perfil_de


class TestesPerfis(CenarioMunicipal):
    def test_demonstracao_idempotente_e_vinculos(self):
        carregar()
        self.assertEqual(Usuario.objects.count(), 9)
        self.assertEqual(Administrador.objects.count(), 1)
        self.assertEqual(Prefeitura.objects.count(), 2)
        self.assertEqual(Secretaria.objects.count(), 3)
        self.assertEqual(Cidadao.objects.count(), 3)
        for cidade, moradores, equipes in [(self.aparecida, 2, 2), (self.goiania, 1, 1)]:
            self.assertEqual(cidade.prefeitura.moradores.count(), moradores)
            self.assertEqual(cidade.prefeitura.secretarias.count(), equipes)
        for conta in Usuario.objects.all():
            self.assertEqual(perfil_de(conta).pk, conta.pk)
            self.assertFalse(conta.is_staff or conta.is_superuser)
        with self.assertRaises(ProtectedError):
            self.aparecida.prefeitura.delete()

    def test_demonstracao_restrita_ao_desenvolvimento_e_exige_senha(self):
        with override_settings(DEBUG=False), self.assertRaises(CommandError):
            call_command("carregar_demonstracao")
        with override_settings(DEBUG=True), patch.dict(os.environ, RUA_SENHA_DEMONSTRACAO=""):
            with self.assertRaises(CommandError):
                call_command("carregar_demonstracao")

    def test_falha_ao_gravar_perfil_desfaz_usuario(self):
        for modelo in (Cidadao, Secretaria):
            with self.subTest(modelo=modelo), self.assertRaises(ValidationError):
                criar_conta(modelo, nome="Teste", email="nova@example.org", senha=SENHA)
            self.assertFalse(Usuario.objects.filter(email="nova@example.org").exists())

    def test_recusa_segundo_perfil_e_vinculo_tecnico(self):
        tecnico = Usuario.objects.create_superuser("tecnico@example.org", "Técnico", SENHA)
        self.assertIsNone(perfil_de(tecnico))
        for conta in (tecnico, self.ana, self.goiania, self.limpeza):
            with self.assertRaises(ValidationError):
                associar_perfil(conta, Administrador)
        self.assertEqual(Administrador.objects.count(), 1)

    def test_municipio_normalizado_uf_e_unicidade_no_banco(self):
        def prefeitura(cidade, uf):
            return criar_conta(
                Prefeitura,
                municipio=cidade,
                uf=uf,
                nome="Prefeitura",
                email="cidade@example.org",
                senha=SENHA,
            )

        for cidade, uf in [
            (" APARECIDA  de Goiânia ", "GO"),
            ("X" * 121, "SP"),
            ("Cidade", "sp"),
            ("Cidade", "1A"),
            ("   ", "GO"),
        ]:
            with self.subTest(cidade=cidade), self.assertRaises(ValidationError):
                prefeitura(cidade, uf)
        outra = prefeitura(" Aparecida   de Goiânia  ", "SP")
        self.assertEqual(outra.municipio, "Aparecida de Goiânia")
        with self.assertRaises(IntegrityError), transaction.atomic():
            Prefeitura.objects.filter(pk=outra.pk).update(uf="GO")


@override_settings(PASSWORD_HASHERS=HASH_DE_TESTE)
class TestesConcorrenciaPerfis(TransactionTestCase):
    def test_associacoes_concorrentes_em_conexoes_distintas(self):
        conta = Usuario.objects.create_user("uma@example.org", "Uma", SENHA)
        barreira = Barrier(2, timeout=10)

        def associar(modelo):
            try:
                usuario = Usuario.objects.get(pk=conta.pk)
                barreira.wait()
                dados = {"municipio": "Cidade", "uf": "GO"} if modelo is Prefeitura else {}
                with autoria(usuario.pk):
                    associar_perfil(usuario, modelo, **dados)
                return True
            except ValidationError:
                return False
            finally:
                connection.close()

        with ThreadPoolExecutor(max_workers=2) as executor:
            self.assertCountEqual(
                executor.map(associar, [Administrador, Prefeitura]), [True, False]
            )
        self.assertEqual(Prefeitura.objects.count() + Administrador.objects.count(), 1)
