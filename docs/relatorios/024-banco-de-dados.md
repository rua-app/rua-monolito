# 24 · Banco de dados e integridade

## Objetivo e método

Verificar as relações entre contas, chamados, mídia, avisos e auditoria. Apliquei as 28 migrações em banco vazio e consultei pg_constraint, pg_index e pg_trigger no esquema public, incluindo tabelas do Django.

## Evidências e decisões

- 24 PK, 31 FK, 11 restrições únicas, 8 CHECK e 94 NOT NULL validadas. Todos os 72 índices válidos. Coordenadas são um par, localização é exclusiva e status tem domínio fechado. PROTECT impede exclusão via ORM de relações históricas. As PK compostas evitam duplicar acompanhamento e par secretaria/categoria.
- 14 gatilhos rua_auditar habilitados. auditoria/tests.py confirma autoria, isolamento e rollback. test_encaminhamento verifica disputa com conexões distintas. Risco médio residual na cobertura por cidade, pois a chave do par não impede duas secretarias diferentes do mesmo município. Manter bloqueio da prefeitura e recusa de ambiguidade, inclusive em importações.
- EXPLAIN (ANALYZE, BUFFERS) SELECT id FROM chamado WHERE secretaria_id=1 ORDER BY id DESC LIMIT 20 usou Index Scan por secretaria e quicksort, 8 blocos em cache e 0,108 ms com zero linhas. Sem evidência para mudar índices ou esquema. Repetir em massa sintética com distribuição por cidade antes de estimar capacidade. Leituras duplicadas na troca de responsável seguem para #25.

## Validação local e conclusão

PostgreSQL 18.7 isolado, Python 3.14.11. Sincronização com lock, Ruff (lint e formato), check do Django, detecção de migrações e 99 testes passaram. Sem migrações novas. Resultado limitado aos cenários descritos, sem serviços externos de produção.
