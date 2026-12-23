from django.db import models


class Imagem(models.Model):
    url = models.FileField(unique=True)
    legenda = models.CharField(max_length=255, blank=True)
    chamado = models.ForeignKey(
        "chamados.Chamado", null=True, on_delete=models.PROTECT, related_name="imagens"
    )
    etapa = models.ForeignKey(
        "chamados.Etapa", null=True, on_delete=models.PROTECT, related_name="imagens"
    )

    class Meta:
        db_table = "imagem"
        constraints = [
            models.CheckConstraint(
                condition=models.Q(chamado__isnull=False, etapa__isnull=True)
                | models.Q(chamado__isnull=True, etapa__isnull=False),
                name="imagem_origem_exclusiva",
            )
        ]
