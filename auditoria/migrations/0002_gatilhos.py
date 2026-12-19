from django.db import migrations

from auditoria.gatilhos import gatilho_v1

FUNCAO = """
CREATE FUNCTION rua_auditar_v1() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE
    autor bigint := NULLIF(current_setting('rua.usuario_id',true),'')::bigint;
    linha jsonb;
    chave text;
BEGIN
    IF autor IS NULL OR NOT EXISTS (SELECT 1 FROM usuario WHERE id=autor) THEN
        RAISE EXCEPTION 'Autoria obrigatória.' USING ERRCODE='23514';
    END IF;
    IF TG_OP='DELETE' THEN
        linha := to_jsonb(OLD);
    ELSE
        linha := to_jsonb(NEW);
    END IF;
    chave := linha ->> TG_ARGV[0];
    IF TG_NARGS=2 THEN
        chave := chave || ':' || (linha ->> TG_ARGV[1]);
    END IF;
    INSERT INTO auditoria(usuario_id,acao,entidade_tipo,entidade_id)
        VALUES(autor,TG_OP,TG_TABLE_NAME,chave);
    RETURN NULL;
END
$$;
"""


class Migration(migrations.Migration):
    dependencies = [
        ("auditoria", "0001_initial"),
        ("contas", "0003_renovacao"),
        ("chamados", "0004_comentarios"),
        ("anexos", "0001_initial"),
    ]
    operations = [
        migrations.RunSQL(FUNCAO, "DROP FUNCTION rua_auditar_v1();"),
        *[
            migrations.RunSQL(*gatilho_v1(t, "id"))
            for t in (
                "usuario",
                "categoria",
                "localizacao",
                "chamado",
                "etapa",
                "comentario",
                "imagem",
            )
        ],
        *[
            migrations.RunSQL(*gatilho_v1(t, "usuario_id"))
            for t in ("cidadao", "administrador", "prefeitura", "secretaria")
        ],
        migrations.RunSQL(*gatilho_v1("secretaria_categoria", "secretaria_id", "categoria_id")),
    ]
