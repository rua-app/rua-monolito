# 26 · Cobertura de testes

## Objetivo e método

Transformar verificações manuais de isolamento e privacidade em regressões. Usei coverage 7.18 no grupo dev. Reproduza com `uv run --locked coverage run manage.py test -v 2` e `uv run --locked coverage report -m`. Percentual de linhas e ramificações cobertas sobre oportunidades totais. Excluí migrações, testes e cenários auxiliares em ambas as medições.

| Módulo | Antes, 100 testes | Depois, 106 testes |
| --- | ---: | ---: |
| anexos | 98,31 | 98,31 |
| auditoria | 97,18 | 97,18 |
| chamados | 97,82 | 98,13 |
| configuracao | 88,81 | 97,76 |
| contas | 94,69 | 94,69 |
| notificacoes | 100 | 100 |
| Total | 95,99 | 96,76 |

## Achados, alterações e limites

Lacuna média nas projeções administrativas e na comparação de IDs entre páginas. A nova matriz cobre lista, mapa e detalhe para duas cidades, anônimo, conta desativada, titular com o mesmo JWT após mudança e controle positivo no novo município. Compara destinatários com visibilidade e confere chaves de agregados com chamado privado. Acrescentei categoria inativa, configuração de sessão inválida e carga WSGI/ASGI.

A suíte inclui rotação simultânea, disputa de cobertura municipal e rollback de auditoria, cadastro, atendimento e notificações. Não simula carga sustentada. Priorizar caminhos excepcionais de contas/servicos e criar_administrador. A matriz de mídia e recursos vinculados de #23 continua parcialmente manual. Google e correio permanecem simulados.

## Validação local e conclusão

PostgreSQL 18.7 isolado, Python 3.14.11. Sincronização com lock, Ruff (lint e formato), check do Django, detecção de migrações e 106 testes passaram. Sem migrações novas. Resultado limitado aos cenários descritos, sem serviços externos de produção.
