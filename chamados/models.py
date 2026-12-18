from django.db import models
from django.db.models.functions import Lower

from contas.models import Secretaria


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
