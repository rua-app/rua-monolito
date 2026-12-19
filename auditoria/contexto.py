from contextlib import contextmanager
from functools import wraps

from django.db import connection, transaction


def atual():
    with connection.cursor() as cursor:
        cursor.execute("SELECT current_setting('rua.usuario_id',true)")
        return cursor.fetchone()[0] or ""


def definir(valor):
    with connection.cursor() as cursor:
        cursor.execute("SELECT set_config('rua.usuario_id',%s,true)", [valor])


@contextmanager
def autoria(usuario_id):
    with transaction.atomic():
        anterior = atual()
        if (
            type(usuario_id) is not int
            or usuario_id <= 0
            or (anterior and anterior != str(usuario_id))
        ):
            raise ValueError("Autor de auditoria inválido ou conflitante.")
        if not anterior:
            definir(str(usuario_id))
        yield
        if not anterior and not connection.needs_rollback:
            definir("")


@contextmanager
def nova_conta():
    with transaction.atomic():
        if atual():
            yield None
        else:
            with connection.cursor() as cursor:
                cursor.execute("SELECT nextval(pg_get_serial_sequence('usuario','id'))")
                chave = cursor.fetchone()[0]
            with autoria(chave):
                yield chave


def escrita(metodo):
    @wraps(metodo)
    def executar(self, request, *args, **kwargs):
        with autoria(request.user.pk):
            return metodo(self, request, *args, **kwargs)

    return executar


def servico(funcao):
    @wraps(funcao)
    def executar(usuario, *args, **kwargs):
        with autoria(usuario.pk):
            return funcao(usuario, *args, **kwargs)

    return executar
