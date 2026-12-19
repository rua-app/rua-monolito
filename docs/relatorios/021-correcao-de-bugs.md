# 021 · Correção de bugs e estabilização do backend

**6 problemas reproduzidos e 6 corrigidos.** A suíte passou de 93 para 99 testes, sem regressões observadas. A revisão abrangeu contas, chamados, anexos, auditoria, notificações e configuração. Não houve alteração de esquema, migrações, dependências ou regras de acesso.

## Entrega

| Item | Referência |
| --- | --- |
| Base | [rua-20-pontos-mapa](https://github.com/rua-app/rua-monolito/commit/7260fbeef8140c880fb54ccf759ba583a0196399) · `7260fbe` · [PR #20](https://github.com/rua-app/rua-monolito/pull/20) |
| Branch | `fix/estabilizacao-backend` |
| Commit | [Consultar SHA no histórico do relatório](https://github.com/rua-app/rua-monolito/commits/fix/estabilizacao-backend/docs/relatorios/021-correcao-de-bugs.md) · `fix: corrigir bugs e inconsistências do backend` |
| Pull request | [Localizar o PR pela branch de origem](https://github.com/rua-app/rua-monolito/pulls?q=is%3Apr+head%3Afix%2Festabilizacao-backend) · [RUA] Correção de bugs e estabilização do backend |

Este relatório integra o próprio commit. O Git calcula o SHA a partir do conteúdo e o GitHub atribui o número do PR após o envio. Para obter o hash exato mesmo após a integração, execute `git log -1 --diff-filter=A --format=%H -- docs/relatorios/021-correcao-de-bugs.md` no histórico original.

## Problemas e soluções

A severidade considera o impacto nas contas, a disponibilidade das operações e a possibilidade de reproduzir o erro pela API. Os dois primeiros casos compartilham a mesma causa no DRF e afetam operações distintas.

| ID | Severidade | Comportamento e causa raiz | Correção |
| --- | --- | --- | --- |
| 1 | Alta | O PATCH por formulário interpretava a ausência de `ativo` como falso. Renomear uma prefeitura podia suspender também suas equipes. O problema afetava secretarias diretamente. | O campo booleano preserva a omissão. Alterar o nome mantém o estado e um formulário vazio recebe 400. |
| 2 | Média | No POST de categoria por formulário, o falso implícito substituía o padrão ativo do modelo. | A criação respeita o padrão e continua aceitando falso explícito. |
| 3 | Média | A busca pública de municípios encaminhava o caractere NUL ao PostgreSQL, causando `DataError`. | Um serializer valida a busca antes da consulta. NUL recebe 400 e espaços continuam equivalendo a uma busca vazia. |
| 4 | Média | Na edição institucional, um e-mail de 254 caracteres podia chegar a 255 ao converter Unicode para minúsculas após a validação. O banco recusava a gravação. | O serializer confere o comprimento normalizado antes de salvar. O excesso recebe 400 e preserva o valor anterior. |
| 5 | Baixa | No serviço interno, a ausência de sucessor de FECHADO retornava `None`, que coincidia com um destino nulo. A gravação violava a restrição do banco. A API já rejeitava nulos. | O serviço exige uma transição definida e sinaliza conflito antes de escrever. |
| 6 | Baixa | O tratamento de JSON malformado repassava a mensagem técnica do parser em inglês. | A resposta mantém HTTP 400 e o campo `erro`, com mensagem em português. |

## Testes de regressão e arquivos modificados

Os seis testes falharam antes das correções e passaram após a implementação. Nenhum teste anterior foi removido ou flexibilizado.

| ID | Teste adicionado | Arquivo de teste |
| --- | --- | --- |
| 1 | `test_formulario_sem_ativo_preserva_prefeitura_e_secretaria` | `contas/test_prefeituras.py` |
| 2 | `test_formulario_de_categoria_preserva_padrao_ativo` | `chamados/test_catalogo.py` |
| 3 | `test_busca_municipal_recusa_caractere_nulo` | `contas/test_cadastro.py` |
| 4 | `test_email_institucional_respeita_limite_apos_normalizacao` | `contas/test_prefeituras.py` |
| 5 | `test_fechado_recusa_destino_nulo_no_servico` | `chamados/test_atendimento.py` |
| 6 | `test_json_malformado_recebe_mensagem_em_portugues` | `contas/test_cadastro.py` |

| Área | Demais arquivos modificados |
| --- | --- |
| API | `configuracao/api.py` |
| Contas | `contas/gestao.py`, `contas/serializers.py`, `contas/views.py` |
| Chamados | `chamados/atendimento.py`, `chamados/catalogo.py` |
| Documentação | `docs/relatorios/021-correcao-de-bugs.md` |

## Validação local

| Verificação | Resultado |
| --- | --- |
| `uv sync --locked` | 20 pacotes conferidos, lock preservado |
| `uv run --locked ruff check .` | Sem violações |
| `uv run --locked ruff format --check .` | 93 arquivos formatados corretamente |
| `uv run --locked python manage.py check` | Sem problemas |
| `uv run --locked python manage.py makemigrations --check --dry-run` | Nenhuma mudança detectada |
| `uv run --locked python manage.py test -v 2` | Antes e depois, respectivamente, 93/93 e 99/99 aprovados |
| `git diff --check` | Sem erros |

A suíte existente exercitou a RN001 e a troca de residência, o acesso a imagens, a cobertura municipal, o atendimento, os acompanhamentos, a deduplicação de avisos e a autoria de INSERT, UPDATE e DELETE.

## Limitações e pendências

- A execução local usou PostgreSQL 17 descartável em socket privado com dados fictícios. A versão 18 prevista no projeto deve ser conferida no fluxo Qualidade do PR.
- Os testes de Google e e-mail usam simulação e caixa em memória. Não houve envio externo nem validação com provedor real.
- O Git LFS estava ausente na troca inicial de branch. O Git criou a referência e a árvore permaneceu limpa. O executável foi disponibilizado temporariamente para a publicação, sem alterar os hooks.
- Nenhum problema estrutural adicional foi confirmado nesta rodada. Não foram identificadas correções simples pendentes entre os casos reproduzidos.
