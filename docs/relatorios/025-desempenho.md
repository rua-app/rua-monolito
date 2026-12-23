# 25 · Consultas e desempenho

## Objetivo e método

Comparei as mesmas requisições autenticadas com CaptureQueriesContext no cenário municipal, antes e depois. Avaliei também o filtro de período, a ordenação, as projeções e as agregações da plataforma.

| Operação | Antes | Depois |
| --- | --- | --- |
| PUT trocando a secretaria | 21 comandos, 13 SELECT | 15 comandos, 9 SELECT |
| GET chamados, páginas com 1 e 4 itens | 3 e 3 comandos | 3 e 3 comandos |

## Achados e decisões

Severidade média. O PUT relia vínculos e dados já bloqueados. Reutilizei a categoria bloqueada e concentrei a atribuição no encaminhamento. Atribuição comum continua recusando troca. A falha injetada agora ocorre na criação depois da remoção e comprova rollback. Fixei limites de consultas em test_catalogo.

Na lista, RN001 e filtros precedem paginação. select_related de categoria evita N+1 e o detalhe inclui localização. Não há coleção nessa projeção que justifique prefetch_related. test_indicadores compara consultas com 3 e 12 municípios. Sem regressão observada. Medição de SQL não estima latência de rede ou concorrência em escala. Recomendo medir percentis sob carga e custo de mídia. Corrigida a contagem do relatório 024 conforme django_migrations (27).

## Validação local e conclusão

PostgreSQL 18.7 isolado, Python 3.14.11. Sincronização com lock, Ruff (lint e formato), check do Django, detecção de migrações e 100 testes passaram. Sem migrações novas. Resultado limitado aos cenários descritos, sem serviços externos de produção.
