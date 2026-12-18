from django.contrib.auth import authenticate
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.test import TestCase

from .models import Usuario


class TestesUsuario(TestCase):
    email = "bia@example.org"
    senha = "Tarde!48_chuva"

    def test_normaliza_nome_email_e_login_e_armazena_hash(self):
        usuario = Usuario.objects.create_user(" BIA@Example.Org ", " Bia ", self.senha)
        usuario.refresh_from_db()
        self.assertEqual(usuario.nome, "Bia")
        self.assertEqual(usuario.email, self.email)
        self.assertNotEqual(usuario.password, self.senha)
        self.assertTrue(usuario.check_password(self.senha))
        self.assertFalse(usuario.is_staff)
        self.assertFalse(usuario.is_superuser)
        self.assertEqual(authenticate(email=" BIA@EXAMPLE.ORG ", password=self.senha), usuario)

    def test_recusa_nome_vazio_email_invalido_e_senha_fraca(self):
        for nome, email, senha in [
            ("  ", self.email, self.senha),
            ("Bia", "invalido", self.senha),
            ("Bia", self.email, "12345678"),
        ]:
            with self.subTest(nome=nome, email=email), self.assertRaises(ValidationError):
                Usuario.objects.create_user(email, nome, senha)

    def test_recusa_email_equivalente(self):
        Usuario.objects.create_user(self.email, "Bia", self.senha)
        with self.assertRaises(ValidationError):
            Usuario.objects.create_user(" Bia@EXAMPLE.org ", "Outra", self.senha)

    def test_banco_impede_email_duplicado_ou_nao_canonico_sem_save(self):
        Usuario.objects.create_user(self.email, "Bia", self.senha)
        outro = Usuario.objects.create_user("outro@example.org", "Outro", self.senha)
        for email in (self.email, " BIA@example.org ", "NOVO@example.org", " novo@example.org"):
            with self.subTest(email=email), self.assertRaises(IntegrityError), transaction.atomic():
                Usuario.objects.filter(pk=outro.pk).update(email=email)

    def test_inativo_nao_autentica(self):
        Usuario.objects.create_user(self.email, "Bia", self.senha, is_active=False)
        self.assertIsNone(authenticate(email=self.email, password=self.senha))

    def test_recusa_conta_sem_credencial(self):
        for sub in (None, "", "   "):
            with self.subTest(sub=sub), self.assertRaises(ValueError):
                Usuario.objects.create_user(self.email, "Bia", google_sub=sub)
        with self.assertRaises(ValidationError):
            Usuario.objects.create(email=self.email, nome="Bia")

    def test_identificador_ausente_vira_nulo_e_pode_se_repetir(self):
        for indice, sub in enumerate((None, "", "   ")):
            Usuario.objects.create_user(f"{indice}@example.org", "Bia", self.senha, google_sub=sub)
        self.assertEqual(Usuario.objects.filter(google_sub__isnull=True).count(), 3)

    def test_conta_externa_preserva_caixa_e_nao_aceita_duplicacao(self):
        usuario = Usuario.objects.create_user(self.email, "Bia", google_sub=" AbC ")
        self.assertEqual(usuario.google_sub, "AbC")
        self.assertFalse(usuario.has_usable_password())
        outro = Usuario.objects.create_user("outra@example.org", "Outra", google_sub="abc")
        with self.assertRaises(ValidationError):
            Usuario.objects.create_user("mais@example.org", "Mais", google_sub="AbC")
        with self.assertRaises(IntegrityError), transaction.atomic():
            Usuario.objects.filter(pk=outro.pk).update(google_sub="AbC")

    def test_criacao_comum_recusa_privilegios_e_flags_nao_booleanas(self):
        for campos in (
            {"is_staff": True},
            {"is_superuser": True},
            {"is_active": 1},
            {"is_staff": 0},
            {"is_superuser": "False"},
        ):
            with self.subTest(campos=campos), self.assertRaises(ValueError):
                Usuario.objects.create_user(self.email, "Bia", self.senha, **campos)

    def test_superusuario_tecnico(self):
        usuario = Usuario.objects.create_superuser(self.email, "Bia", self.senha)
        self.assertTrue(usuario.is_staff)
        self.assertTrue(usuario.is_superuser)
        self.assertTrue(usuario.is_active)
        self.assertTrue(usuario.check_password(self.senha))

    def test_superusuario_exige_senha_e_flags_corretas(self):
        for flag in ("is_active", "is_staff", "is_superuser"):
            for valor in (False, 1):
                with self.subTest(flag=flag, valor=valor), self.assertRaises(ValueError):
                    Usuario.objects.create_superuser(self.email, "Bia", self.senha, **{flag: valor})
        with self.assertRaises(ValueError):
            Usuario.objects.create_superuser(self.email, "Bia", google_sub="AbC")

    def test_gravacao_direta_recusa_senha_nula_ou_em_texto_puro(self):
        for senha in (None, self.senha):
            with self.subTest(nula=senha is None), self.assertRaises(ValidationError):
                Usuario.objects.create(email=self.email, nome="Bia", password=senha)

    def test_superusuario_nao_pode_perder_senha_mesmo_com_google(self):
        usuario = Usuario.objects.create_superuser(self.email, "Bia", self.senha, google_sub="AbC")
        usuario.set_unusable_password()
        with self.assertRaises(ValidationError):
            usuario.save()
