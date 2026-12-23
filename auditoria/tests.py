from concurrent.futures import ThreadPoolExecutor

from django.db import IntegrityError, connection, transaction
from django.test import TransactionTestCase, override_settings

from chamados.models import Categoria
from contas.cenarios import HASH_DE_TESTE, SENHA, CenarioMunicipal, carregar
from contas.models import Prefeitura
from contas.servicos import cadastrar_cidadao

from .contexto import atual, autoria
from .models import Auditoria


class TestesAuditoria(CenarioMunicipal):
    def test_cobertura_e_carga(self):
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT tgrelid::regclass::text FROM pg_trigger WHERE tgname='rua_auditar'"
            )
            tabelas = {linha[0] for linha in cursor}
        esperadas = {
            "usuario",
            "cidadao",
            "administrador",
            "prefeitura",
            "secretaria",
            "categoria",
            "secretaria_categoria",
            "localizacao",
            "chamado",
            "etapa",
            "comentario",
            "imagem",
            "acompanhamento",
            "notificacao",
        }
        self.assertTrue(esperadas <= tabelas)
        self.assertTrue(
            Auditoria.objects.filter(
                entidade_tipo="cidadao", entidade_id=str(self.ana.pk), usuario=self.admin
            ).exists()
        )
        categoria = Categoria.objects.get(nome="Pavimentação")
        self.assertTrue(
            Auditoria.objects.filter(
                entidade_tipo="secretaria_categoria", entidade_id=f"{self.obras.pk}:{categoria.pk}"
            ).exists()
        )

    def test_operacoes_e_rollback(self):
        with autoria(self.admin.pk):
            categoria = Categoria.objects.create(nome="Extra")
            chave = str(categoria.pk)
            Categoria.objects.update(ativo=False)
            categoria.delete()
        self.assertEqual(Auditoria.objects.filter(acao="UPDATE").count(), 3)
        self.assertEqual(
            list(
                Auditoria.objects.filter(entidade_tipo="categoria", entidade_id=chave)
                .order_by("pk")
                .values_list("acao", flat=True)
            ),
            ["INSERT", "UPDATE", "DELETE"],
        )
        total = Auditoria.objects.count()
        with self.assertRaises(ValueError), autoria(self.ana.pk):
            Categoria.objects.create(nome="Teste")
            raise ValueError
        self.assertEqual(Auditoria.objects.count(), total)
        with self.assertRaises(IntegrityError), transaction.atomic():
            Auditoria.objects.create(
                usuario=self.admin, acao="ERRO", entidade_tipo="x", entidade_id="1"
            )

    def test_isolamento(self):
        for conta in [self.admin, self.aparecida]:
            with autoria(conta.pk):
                with autoria(conta.pk):
                    Categoria.objects.update(ativo=True)
                with self.assertRaises(ValueError), autoria(self.ana.pk):
                    pass
                self.assertEqual(atual(), str(conta.pk))
            self.assertEqual(atual(), "")
            self.assertEqual(Auditoria.objects.latest("id").usuario_id, conta.pk)
        with self.assertRaises(IntegrityError), transaction.atomic():
            Categoria.objects.update(ativo=False)

    def test_institucional(self):
        self.conectar(self.admin)
        self.assertEqual(
            self.client.patch(
                f"/api/v1/prefeituras/{self.aparecida.pk}/", {"ativo": False}, format="json"
            ).status_code,
            200,
        )
        evento = Auditoria.objects.latest("id")
        self.assertEqual(
            (evento.usuario_id, evento.entidade_id), (self.admin.pk, str(self.aparecida.pk))
        )


@override_settings(PASSWORD_HASHERS=HASH_DE_TESTE)
class CadastroConcorrente(TransactionTestCase):
    def test_autocadastro(self):
        carregar()

        def criar(cidade):
            try:
                return cadastrar_cidadao(
                    nome="Teste",
                    senha=SENHA,
                    email=f"teste{cidade}@example.org",
                    prefeitura_id=cidade,
                ).pk
            finally:
                connection.close()

        with ThreadPoolExecutor(max_workers=2) as executor:
            ids = list(executor.map(criar, Prefeitura.objects.values_list("pk", flat=True)))
        self.assertEqual(len(set(ids)), 2)
        for chave in ids:
            self.assertEqual(
                Auditoria.objects.filter(usuario_id=chave, entidade_id=str(chave)).count(), 2
            )
