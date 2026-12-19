from django.db import models
from django.db.models.functions import Lower

from contas.models import Cidadao, Secretaria, Usuario


class Categoria(models.Model):
    nome = models.CharField(max_length=100, unique=True)
    descricao = models.TextField(blank=True)
    ativo = models.BooleanField(default=True)
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "categoria"
        constraints = [
            models.UniqueConstraint(Lower("nome"), name="categoria_nome_unico"),
        ]


class SecretariaCategoria(models.Model):
    pk = models.CompositePrimaryKey("secretaria_id", "categoria_id")
    secretaria = models.ForeignKey(Secretaria, on_delete=models.PROTECT, related_name="coberturas")
    categoria = models.ForeignKey(Categoria, on_delete=models.PROTECT, related_name="coberturas")

    class Meta:
        db_table = "secretaria_categoria"


class Localizacao(models.Model):
    endereco = models.CharField(max_length=255)
    bairro = models.CharField(max_length=100, blank=True)
    referencia = models.CharField(max_length=255, blank=True)
    cep = models.CharField(max_length=8, blank=True)
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)

    class Meta:
        db_table = "localizacao"
        constraints = [
            models.CheckConstraint(
                condition=(
                    models.Q(latitude__isnull=True, longitude__isnull=True)
                    | models.Q(
                        latitude__isnull=False,
                        longitude__isnull=False,
                        latitude__range=(-90, 90),
                        longitude__range=(-180, 180),
                    )
                ),
                name="coordenadas_validas",
            ),
            models.CheckConstraint(
                condition=models.Q(cep="") | models.Q(cep__regex=r"^[0-9]{8}$"),
                name="cep_valido",
            ),
        ]


class StatusChamado(models.TextChoices):
    EM_ANALISE = "EM_ANALISE", "Em análise"
    ABERTO = "ABERTO", "Aberto"
    FECHADO = "FECHADO", "Fechado"


class Chamado(models.Model):
    titulo = models.CharField(max_length=160)
    descricao = models.TextField()
    publico = models.BooleanField()
    status = models.CharField(
        max_length=15, choices=StatusChamado, default=StatusChamado.EM_ANALISE
    )
    criado_em = models.DateTimeField(auto_now_add=True)
    cidadao = models.ForeignKey(Cidadao, on_delete=models.PROTECT, related_name="chamados")
    categoria = models.ForeignKey(Categoria, on_delete=models.PROTECT, related_name="chamados")
    secretaria = models.ForeignKey(Secretaria, on_delete=models.PROTECT, related_name="chamados")
    localizacao = models.OneToOneField(Localizacao, on_delete=models.PROTECT)

    class Meta:
        db_table = "chamado"
        constraints = [
            models.CheckConstraint(
                condition=models.Q(status__in=StatusChamado.values), name="chamado_status_valido"
            )
        ]


class Etapa(models.Model):
    chamado = models.ForeignKey(Chamado, on_delete=models.PROTECT, related_name="etapas")
    autor = models.ForeignKey(Usuario, on_delete=models.PROTECT, related_name="etapas")
    descricao = models.TextField()
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "etapa"
        ordering = ["criado_em", "id"]


class Comentario(models.Model):
    chamado = models.ForeignKey(Chamado, on_delete=models.PROTECT, related_name="comentarios")
    cidadao = models.ForeignKey(Cidadao, on_delete=models.PROTECT, related_name="comentarios")
    texto = models.TextField()
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "comentario"
        ordering = ["criado_em", "id"]


class Acompanhamento(models.Model):
    pk = models.CompositePrimaryKey("cidadao_id", "chamado_id")
    cidadao = models.ForeignKey(Cidadao, on_delete=models.PROTECT, related_name="acompanhamentos")
    chamado = models.ForeignKey(Chamado, on_delete=models.PROTECT, related_name="acompanhamentos")
    ativo = models.BooleanField(default=True)

    class Meta:
        db_table = "acompanhamento"
