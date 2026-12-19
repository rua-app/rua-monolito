from django.db import models

from chamados.models import Chamado
from contas.models import Cidadao


class Notificacao(models.Model):
    destinatario = models.ForeignKey(Cidadao, on_delete=models.PROTECT, related_name="notificacoes")
    chamado = models.ForeignKey(Chamado, on_delete=models.PROTECT, related_name="notificacoes")
    mensagem = models.CharField(max_length=200)
    lida = models.BooleanField(default=False)
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "notificacao"
        indexes = [
            models.Index(fields=["destinatario", "-criado_em", "-id"], name="avisos_recentes")
        ]
