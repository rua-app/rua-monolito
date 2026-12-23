import uuid

from django.contrib.auth.base_user import AbstractBaseUser, BaseUserManager
from django.contrib.auth.hashers import identify_hasher
from django.contrib.auth.models import PermissionsMixin
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator
from django.db import models, transaction
from django.db.models.functions import Lower, Trim

from auditoria.contexto import nova_conta


class GerenciadorUsuario(BaseUserManager):
    @classmethod
    def normalize_email(cls, email):
        return (email or "").strip().lower()

    def get_by_natural_key(self, username):
        return super().get_by_natural_key(self.normalize_email(username))

    async def aget_by_natural_key(self, username):
        return await super().aget_by_natural_key(self.normalize_email(username))

    def create_user(self, email, nome, password=None, **extra_fields):
        return self._criar(email, nome, password, False, extra_fields)

    def create_superuser(self, email, nome, password=None, **extra_fields):
        return self._criar(email, nome, password, True, extra_fields)

    def _criar(self, email, nome, senha, superusuario, campos):
        for flag in ("is_staff", "is_superuser"):
            if campos.get(flag, superusuario) is not superusuario:
                raise ValueError(f"Valor inválido para {flag} neste tipo de conta.")
            campos[flag] = superusuario
        ativo = campos.setdefault("is_active", True)
        if not isinstance(ativo, bool) or (superusuario and not ativo):
            raise ValueError("Valor inválido para is_active.")

        usuario = self.model(email=email, nome=nome, **campos)
        usuario.normalizar()
        if senha is None and usuario.google_sub and not superusuario:
            usuario.set_unusable_password()
        elif not isinstance(senha, str) or not senha.strip():
            raise ValueError("Informe uma senha válida.")
        else:
            validate_password(senha, usuario)
            usuario.set_password(senha)

        usuario.full_clean()
        with nova_conta() as chave:
            if chave is not None:
                usuario.pk = chave
            usuario.save(using=self._db, force_insert=True)
        return usuario


class Usuario(AbstractBaseUser, PermissionsMixin):
    nome = models.CharField(max_length=150)
    email = models.EmailField(unique=True)
    google_sub = models.CharField(max_length=255, unique=True, null=True, blank=True)
    criado_em = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)

    objects = GerenciadorUsuario()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["nome"]

    class Meta:
        db_table = "usuario"
        verbose_name = "usuário"
        verbose_name_plural = "usuários"
        constraints = [
            models.CheckConstraint(
                condition=models.Q(email=Lower(Trim("email"))) & ~models.Q(email__regex=r"\s"),
                name="usuario_email_canonico",
            ),
        ]

    def normalizar(self):
        self.email = Usuario.objects.normalize_email(self.email)
        self.nome = (self.nome or "").strip()
        self.google_sub = (self.google_sub or "").strip() or None

    def clean(self):
        super().clean()
        self.normalizar()
        if not self.nome:
            raise ValidationError({"nome": "Informe o nome."})

    def save(self, *args, **kwargs):
        self.normalizar()
        if not self.nome:
            raise ValidationError({"nome": "Informe o nome."})
        if not self.password:
            raise ValidationError("Defina uma senha ou use set_unusable_password().")
        if self.is_superuser and not (
            self.is_active and self.is_staff and self.has_usable_password()
        ):
            raise ValidationError("Superusuário exige conta ativa, acesso à equipe e senha.")
        if self.has_usable_password():
            try:
                identify_hasher(self.password)
            except ValueError as erro:
                raise ValidationError("Defina a senha com set_password().") from erro
        elif not self.google_sub:
            raise ValidationError("Informe uma senha ou vincule uma conta externa.")
        return super().save(*args, **kwargs)


class Perfil(models.Model):
    usuario = models.OneToOneField(Usuario, primary_key=True, on_delete=models.PROTECT)

    class Meta:
        abstract = True

    def save(self, *args, **kwargs):
        # Todas as subclasses disputam o mesmo bloqueio, inclusive no ORM direto.
        with transaction.atomic():
            if self._state.adding:
                if not self.usuario_id:
                    raise ValidationError("Informe a conta.")
                conta = Usuario.objects.select_for_update().get(pk=self.usuario_id)
                if conta.is_staff or conta.is_superuser:
                    raise ValidationError("Conta técnica não recebe perfil de negócio.")
                if any(modelo.objects.filter(pk=conta.pk).exists() for modelo in PERFIS):
                    raise ValidationError("A conta já tem um perfil.")
            self.full_clean()
            return super().save(*args, **kwargs)


class Administrador(Perfil):
    class Meta:
        db_table = "administrador"


class Prefeitura(Perfil):
    municipio = models.CharField(max_length=120)
    uf = models.CharField(max_length=2, validators=[RegexValidator(r"^[A-Z]{2}\Z", "UF inválida.")])

    class Meta:
        db_table = "prefeitura"
        constraints = [
            models.UniqueConstraint(Lower("municipio"), "uf", name="prefeitura_municipio_uf"),
            models.CheckConstraint(condition=models.Q(uf__regex=r"^[A-Z]{2}$"), name="uf_valida"),
            models.CheckConstraint(
                condition=~models.Q(municipio="") & ~models.Q(municipio__regex=r"^\s|\s$|\s{2}"),
                name="municipio_normalizado",
            ),
        ]

    def clean_fields(self, exclude=None):
        self.municipio = " ".join((self.municipio or "").split())
        self.uf = (self.uf or "").strip()
        super().clean_fields(exclude=exclude)


class Secretaria(Perfil):
    prefeitura = models.ForeignKey(Prefeitura, on_delete=models.PROTECT, related_name="secretarias")

    class Meta:
        db_table = "secretaria"


class Cidadao(Perfil):
    prefeitura = models.ForeignKey(Prefeitura, on_delete=models.PROTECT, related_name="moradores")

    class Meta:
        db_table = "cidadao"
        verbose_name = "cidadão"
        verbose_name_plural = "cidadãos"


PERFIS = (Cidadao, Administrador, Prefeitura, Secretaria)


class Renovacao(models.Model):
    """Somente o identificador de uso único, nunca a credencial."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    usuario = models.ForeignKey(Usuario, on_delete=models.CASCADE)
    expira_em = models.DateTimeField(db_index=True)

    class Meta:
        db_table = "renovacao"
