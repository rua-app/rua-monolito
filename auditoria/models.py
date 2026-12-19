from django.conf import settings
from django.db import models
from django.db.models.functions import Now


class Auditoria(models.Model):
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    acao = models.CharField(max_length=6)
    entidade_tipo = models.CharField(max_length=60)
    entidade_id = models.TextField()
    ocorreu_em = models.DateTimeField(db_default=Now())

    class Meta:
        db_table = "auditoria"
        constraints = [
            models.CheckConstraint(
                condition=models.Q(acao__in=["INSERT", "UPDATE", "DELETE"]),
                name="acao_auditoria_valida",
            )
        ]
