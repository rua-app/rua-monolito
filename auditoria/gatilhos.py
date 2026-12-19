"""SQL versionado. Manter a versão 1 disponível para as migrações históricas."""

import re


def gatilho_v1(tabela, *chaves):
    if not chaves or not all(re.fullmatch("[a-z_]+", nome) for nome in (tabela, *chaves)):
        raise ValueError("Identificador de auditoria inválido.")
    argumentos = ", ".join(f"'{nome}'" for nome in chaves)
    return (
        f'CREATE TRIGGER rua_auditar AFTER INSERT OR UPDATE OR DELETE ON "{tabela}" '
        f"FOR EACH ROW EXECUTE FUNCTION rua_auditar_v1({argumentos});",
        f'DROP TRIGGER rua_auditar ON "{tabela}";',
    )
