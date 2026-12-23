# RUA • Progresso do backend

## Retomada

- Branch principal e SHA inicial • `main` em `793bcf51fd90538ec93ff51a774607647851b7cd`.
- A #01 já estava na branch prevista, sem commit próprio. Os 18 testes e a migração foram preservados.
- Ao retomar, confirme as pontas, o estado dos PRs e a primeira linha ainda sem entrega. A URL mais recente pode estar apenas no GitHub.
- Cada validação inclui sincronização com lock, Ruff (lint e formato), check, verificação de migrações, migrate em PostgreSQL 18 descartável, suíte Django completa e diff. As limitações específicas ficam abaixo.

## Controle dos PRs

A meta é uma branch, um commit próprio e um PR para cada task. A base abaixo é a planejada. Use a principal real para a primeira entrega ou quando a anterior já estiver integrada. Valide a base efetiva no GitHub antes de publicar.

Em “PR no GitHub”, registre o link real ou a pendência. Consulte pelo nome da branch, inclusive após interrupções. Atualize a URL já conhecida no próximo commit de implementação. A URL da última task fica no relatório final, sem gerar um commit de controle. Estado local e estado do PR são independentes.

## Registro de execução

Substitua os traços pelo SHA curto da base e pela evidência concisa dos testes. Use os estados Pendente, Em andamento, Bloqueada e Validada. Uma linha validada só vale se houver o commit correspondente. O SHA de entrega é consultado pela branch para evitar um segundo commit de atualização. Ao retomar, reconcilie este arquivo com o histórico e mantenha o trabalho local.

| Task | Branch | Base do PR | Estado local | SHA da base | Testes e observações | PR no GitHub |
|---|---|---|---|---|---|---|
| 01 | `rua-01-base-django` | `main` | Validada | `793bcf5` | 18 testes OK. Esquema idêntico após duas aplicações, saúde sem SQL. | https://github.com/rua-app/rua-monolito/pull/1 |
| 02 | `rua-02-perfis-municipais` | `rua-01-base-django` | Validada | `fd4affd` | 24 testes OK. Carga repetida, rollback e duas associações concorrentes. | https://github.com/rua-app/rua-monolito/pull/2 |
| 03 | `rua-03-autenticacao-local` | `rua-02-perfis-municipais` | Validada | `b3129e5` | 32 testes OK. Quatro perfis, expiração, limite, revogação e rotação concorrente. | https://github.com/rua-app/rua-monolito/pull/3 |
| 04 | `rua-04-cadastro-cidadao` | `rua-03-autenticacao-local` | Validada | `cdbe311` | 36 testes OK. Cadastro, edição, municípios e sessão preservada. | https://github.com/rua-app/rua-monolito/pull/4 |
| 05 | `rua-05-encaminhamento` | `rua-04-cadastro-cidadao` | Validada | `3cb7db0` | 41 testes OK. Cobertura por cidade, ambiguidade e concorrência entre duas conexões. | https://github.com/rua-app/rua-monolito/pull/5 |
| 06 | `rua-06-abertura-chamado` | `rua-05-encaminhamento` | Validada | `7557fad` | 47 testes OK. CEP, limites geográficos, rollback e destino histórico. | https://github.com/rua-app/rua-monolito/pull/6 |
| 07 | `rua-07-consulta-chamados` | `rua-06-abertura-chamado` | Validada | `640f509` | 52 testes OK. Matriz RN001, troca de cidade, filtros, páginas e número constante de consultas. | https://github.com/rua-app/rua-monolito/pull/7 |
| 08 | `rua-08-atendimento` | `rua-07-consulta-chamados` | Validada | `1c6ab88` | 57 testes OK. Fluxo em duas cidades por HTTP, linha do tempo e disputa 200/409. | https://github.com/rua-app/rua-monolito/pull/8 |
| 09 | `rua-09-fotos` | `rua-08-atendimento` | Validada | `8662dd6` | 61 testes OK. Fotos, RN001, limites, exclusividade, falhas e nova tentativa. | https://github.com/rua-app/rua-monolito/pull/9 |
| 10 | `rua-10-prefeituras` | `rua-09-fotos` | Validada | `cf3543e` | 65 testes OK. Provisionamento, isolamento, suspensão e reativação. | https://github.com/rua-app/rua-monolito/pull/10 |
| 11 | `rua-11-secretarias` | `rua-10-prefeituras` | Validada | `b56086a` | 68 testes OK. Isolamento, lacunas e histórico. | https://github.com/rua-app/rua-monolito/pull/11 |
| 12 | `rua-12-gestao-categorias` | `rua-11-secretarias` | Validada | `1d5b058` | 71 testes OK. Catálogo, troca idempotente, isolamento e rollback. | https://github.com/rua-app/rua-monolito/pull/12 |
| 13 | `rua-13-login-google` | `rua-12-gestao-categorias` | Validada | `b39e30d` | 74 testes OK. Provedor simulado, colisões e residência preservada. | https://github.com/rua-app/rua-monolito/pull/13 |
| 14 | `rua-14-indicadores-municipais` | `rua-13-login-google` | Validada | `3d2b128` | 76 testes OK. Duas cidades, três categorias, somas e meia-noite local. | https://github.com/rua-app/rua-monolito/pull/14 |
| 15 | `rua-15-comentarios` | `rua-14-indicadores-municipais` | Validada | `754991f` | 78 testes OK. Comentários públicos, empates, paginação e mudança de cidade. | https://github.com/rua-app/rua-monolito/pull/15 |
| 16 | `rua-16-auditoria` | `rua-15-comentarios` | Validada | `b9c668c` | 83 testes OK. Gatilhos 12 → 0 → 12 em banco descartável. Autoria, lote, rollback e concorrência. | https://github.com/rua-app/rua-monolito/pull/16 |
| 17 | `rua-17-indicadores-gerais` | `rua-16-auditoria` | Validada | `9fe09ba` | 84 testes OK. Totais 4, 2 e 0, inativas, paginação e consultas constantes. | https://github.com/rua-app/rua-monolito/pull/17 |
| 18 | `rua-18-acompanhamento` | `rua-17-indicadores-gerais` | Validada | `d8d1c50` | 86 testes OK. PUT concorrente, RN001 e gatilhos 13 → 12 → 13. | https://github.com/rua-app/rua-monolito/pull/18 |
| 19 | `rua-19-notificacoes` | `rua-18-acompanhamento` | Validada | `2763e6a` | 90 testes OK. Destinatários, rollback, e-mail em memória, gatilhos 14 → 13 → 14. | https://github.com/rua-app/rua-monolito/pull/19 |
| 20 | `rua-20-pontos-mapa` | `rua-19-notificacoes` | Validada | `42752ba` | 93 testes OK. Mapa, limites, RN001 e fluxo completo com troca de residência. | A publicar |

## Conferência das pontas locais

```bash
git branch --list 'rua-??-*' --format='%(refname:short) %(objectname:short) %(subject)' --sort=refname
```

## Conferência dos PRs

Com o GitHub CLI autenticado no repositório correto, compare os resultados com as branches da tabela.

```bash
gh pr list --state all --limit 100 --json number,headRefName,baseRefName,state,url
```

## Decisões e pendências

- #01 • CPython 3.14.11 convencional. Os metadados do PyPI confirmaram versões estáveis compatíveis de Django 5.2.20, DRF 3.18.3 e psycopg 3.3.10. Mantido o lock existente. PostgreSQL 18.7 em socket privado, testes como UID 1000, sem tocar no banco local preexistente.
- #01 • Cópia limpa com .env gerado duas vezes sem sobrescrita, uv, script de preparação, duas migrações com esquema idêntico por pg_dump e GET /saude/ no servidor local. Compose v2 config --quiet passou. Sem daemon Docker, criação da imagem, montagem de volumes, porta privada e persistência após rebuild dependem de um novo Codespace. Sem reconstrução nesta sessão.
- #01 • Instalação opcional do Codex CLI 0.179.0 verificada em x86_64. O kernel negou namespaces ao teste de sandbox. Autenticação manual, isolamento em host compatível e aarch64 ficam pendentes.
- #02 • Demonstração exclusiva de desenvolvimento com DEBUG ativo e senha do ambiente. Perfis de negócio criados pela operação transacional, com bloqueio por usuário.
- #03 • PyJWT 2.15.1 estável com suporte declarado a Python 3.14. Acesso de 15 minutos e renovação de sete dias configuráveis. Limite de entrada por endereço remoto no cache do processo. A tabela técnica de renovações guarda só UUID, vínculo e prazo.
- #04 • Residência autodeclarada, sem comprovação de endereço. Conferir na #07 a perda de acesso inclusive aos próprios chamados anteriores.
- #05 • Proposta de um destino por categoria e cidade. Par de chaves nativo do Django 5.2 e bloqueio da prefeitura nas atribuições. Ambiguidade impede resolução.
- #06 • Município de abertura determinado provisoriamente pela residência. Coordenadas em par opcional e localização protegida.
- #07 • A troca de residência prevista na #04 foi verificada com o mesmo JWT, inclusive para chamados próprios privados e públicos. Administrador sem acesso a registros individuais.
- #08 • Sequência inicial EM_ANALISE → ABERTO → FECHADO. Marco validado também no servidor local em banco novo, duas cargas, sessões reais, vistoria, encerramento, 404 em outra cidade e troca de residência.
- #12 • Proposta provisória do RF004. A edição global prevista para a prefeitura fica reservada ao administrador. A prefeitura gerencia apenas associações locais.

## Revisões após o planejamento original

| Entrega | Branch e base analisada | Resultado |
| --- | --- | --- |
| 22 · [Arquitetura e qualidade do código](docs/relatorios/022-arquitetura.md) | `docs/revisao-arquitetura` sobre `fix/estabilizacao-backend` em `81f975e` ([PR #21](https://github.com/rua-app/rua-monolito/pull/21)) | Diagnóstico dos cinco apps e cinco ações propostas. Ruff, Django, migrações e 99 testes aprovados em PostgreSQL 17 isolado. Apenas documentação. |
| 23 · [Segurança e isolamento municipal](docs/relatorios/023-seguranca.md) | `docs/revisao-seguranca` sobre `docs/revisao-arquitetura` em `63fa792` (última referência local do PR #22) | RN001 confirmada na matriz local, inclusive após mudança de residência. Ruff, Django, migrações e 99 testes aprovados em PostgreSQL 17 isolado. Uma pendência do ambiente para tratamento privado. Apenas documentação. |

### Segunda fase no ambiente local

- [#24 · Banco de dados e integridade](docs/relatorios/024-banco-de-dados.md) validada com 99 testes sobre 3ee14a9. PRs 1–23 integrados nas bases individuais, main em 2bfc690. Sem artefatos recuperáveis da #24 no remoto. Escopo e nomes das entregas seguintes seguem o anexo de retomada onde faltam prompts individuais.
- [#25 · Consultas e desempenho](docs/relatorios/025-desempenho.md) validada com 100 testes em `perf/consultas`.
- [#26 · Cobertura de testes](docs/relatorios/026-cobertura-de-testes.md) validada com 106 testes em `test/cobertura`.
- [#27 · OpenAPI e Swagger UI](docs/relatorios/027-openapi.md) validada com 108 testes em `docs/openapi`.
- [#28 · VS Code local e Dev Container](docs/relatorios/028-devcontainer.md) validada com 108 testes em `chore/ambiente-local`.
- [#29 · Preparação de produção e recuperação](docs/relatorios/029-producao.md) validada com 110 testes em `chore/preparacao-producao`.

Confira o [inventário de entregas](docs/relatorios/relatorio-final-backend.md) e o [guia de integração](docs/integracao/guia-frontend.md). A cadeia parte da revisão de segurança. Os PRs #25 a #29 foram publicados e passaram na CI. [Consultar a entrega final](https://github.com/rua-app/rua-monolito/pulls?q=is%3Apr+head%3Achore%2Fpreparacao-producao).
