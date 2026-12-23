# RUA · Revisão final do backend

## Resumo executivo

A cadeia até a #29 permite desenvolver o cliente em ambiente local com dados fictícios. A main examinada em 2bfc690 contém apenas a base #01. O GitHub mostra integrações nas respectivas branches de destino, inclusive depois que elas próprias já tinham sido integradas. Isso não propagou todas as mudanças à main. A árvore consolidada nesta revisão deriva de 3ee14a9. Antes de promover, reconciliar o histórico em revisão própria e validar o SHA escolhido desde banco vazio. Nenhum merge foi realizado nesta sequência.

**Frontend integrado — APROVADO COM RESSALVAS.** Usar a ponta revisada e [guia de integração](../integracao/guia-frontend.md). Falta descoberta de imagens existentes e validação da interface em dispositivos reais. Para cliente web, manter mesma origem ou definir política CORS antes de separar domínios.

**Homologação — APROVADO COM RESSALVAS.** Adequado para ensaio isolado com dados sintéticos. Antes de acesso compartilhado, confirmar permissões pendentes da #23, definir o artefato integrado, TLS, segredos, papéis restritos, limitação de entrada e monitoramento. Provedores externos exigem ambiente de teste.

**Produção — REPROVADO.** A [simulação](029-producao.md) validou recuperação local, sem medir capacidade, continuidade real ou exposição da infraestrutura. Exigir fechamento das pendências prioritárias, aprovação de segurança e homologação do mesmo artefato.

## Arquitetura e evidências

Monólito modular com Python 3.14.11, Django 5.2.20, DRF 3.18.3, PostgreSQL 18.7, psycopg 3.3.10, PyJWT 2.15.1, Pillow 13.0.0, google-auth 2.63.7 e Gunicorn 27.0.1. uv 0.14.0, Ruff 0.17.8 e coverage 7.18.0. Docker e Compose no Windows com PowerShell. GitHub Actions usa PostgreSQL 18 em serviço descartável.

- contas controla usuário e-mail, JWT, renovação, perfis e gestão institucional. O cidadão edita nome e residência. O administrador de negócio gerencia prefeituras e catálogo. A prefeitura gerencia secretarias e coberturas locais.
- chamados concentra destino, abertura, consulta, etapas, status, comentários, acompanhamento, mapa e indicadores. Secretaria atende a própria fila. Prefeitura acessa todos os chamados municipais. Administrador recebe agregados, sem acesso individual.
- anexos recodifica JPEG e PNG, remove metadados e exige visibilidade da origem para leitura. notificacoes cria avisos e agenda e-mail opcional após commit. auditoria registra mutações no PostgreSQL.
- configuracao define erros, autenticação padrão, saúde, rotas, perfis e Swagger opcional. [OpenAPI 3.0.3](../openapi.json) validado estruturalmente, 30 caminhos v1 e saúde, 44 operações explícitas. A suíte confere método, URL e acesso público. Não há comparação automática de todos os payloads.

### Banco e regras

27 migrações, 24 chaves primárias, 31 estrangeiras e 72 índices válidos no esquema public, incluindo tabelas do framework. O histórico cobre INSERT, UPDATE e DELETE nas 14 tabelas usuario, cidadao, administrador, prefeitura, secretaria, categoria, secretaria_categoria, localizacao, chamado, etapa, comentario, imagem, acompanhamento e notificacao. Guarda ator, ação, entidade, chave e hora, sem valores anteriores e posteriores. Renovação, sessão, leituras e autenticações não compõem essa trilha de negócio.

RN001 usa residência corrente e visibilidade pública ou autoria, inclusive para recursos relacionados. A mudança retira acesso aos próprios chamados antigos. Encaminhamento exige uma secretaria ativa da cidade por categoria, rejeita ambiguidades e mantém destino histórico. A cidade de abertura decorre da residência autodeclarada. Status avança EM_ANALISE → ABERTO → FECHADO com transação e controle de concorrência. Etapas não avançam status automaticamente. Apenas chamados públicos aceitam comentários e seguidores. Avisos são individuais, sem duplicação para autor seguidor.

## Requisitos e funcionalidades

Base de avaliação em Requisitos.docx, TASKS.md, README, código e testes. Os números funcionais seguem a ordem dos 13 blocos do documento. A validação é do contrato de backend em PostgreSQL isolado. O estado parcial indica uma limitação do requisito completo.

| Requisito | Classificação | Evidência ou lacuna |
| --- | --- | --- |
| RF001 cidadãos e acesso | Implementado parcialmente | Cadastro, edição, autenticação, renovação e saída testados. Google com provedor simulado. |
| RF002 prefeituras | Implementado e validado | Ativação, suspensão e histórico em test_prefeituras. |
| RF003 secretarias | Implementado e validado | Criação, edição, inativação e escopo municipal. |
| RF004 categorias | Implementado parcialmente | Catálogo global só pelo administrador. Prefeitura atribui cobertura. Decisão provisória. |
| RF005 abertura | Implementado e validado | Endereço, coordenadas opcionais, data do servidor e mídia em envio separado. |
| RF006 consulta e acompanhamento | Implementado e validado | RN001, detalhes, seguimento e troca de cidade no mesmo JWT. Público significa cidadão autenticado do município. |
| RF007 andamento | Implementado e validado | Etapas, histórico, conflito 409 e transições simultâneas. |
| RF008 manifestações | Implementado e validado | Comentários públicos de cidadãos, restrições e paginação. |
| RF009 gestão municipal | Implementado e validado | Consultas por categoria, secretaria, período e status. |
| RF010 indicadores municipais | Implementado e validado | Contagens por dia, categoria e bairro, incluindo datas locais. |
| RF011 indicadores gerais | Implementado e validado | Totais, distribuição, município e chaves dos agregados privados. |
| RF012 mapa | Implementado parcialmente | Pontos geográficos e área paginada disponíveis. Renderização pendente no cliente. |
| RF013 avisos | Implementado parcialmente | Caixa interna, marcação e destinatários testados. E-mail simulado e sem retentativa. |
| RNF001 segurança | Implementado parcialmente | JWT, autorização e proteção de arquivos testados. Infraestrutura pendente. |
| RNF002 auditoria | Implementado e validado | Gatilhos de negócio e rollback. Retenção e segregação operacional pendentes. |
| RNF003 integridade | Implementado e validado | Restrições e testes transacionais. A unicidade por município depende do serviço. |
| RNF004 usabilidade | Pendente | Requer interface e usuários representativos. |
| RNF005 portabilidade | Implementado sem validação suficiente | HTTP/JSON e multipart. Faltam navegadores e aparelhos reais. |
| RNF006 acesso e RN001 | Implementado e validado | Matriz de perfis, IDs, páginas, acesso cruzado e sessão após mudança. |

## Qualidade e pendências das revisões

A [#21](021-correcao-de-bugs.md) corrigiu seis falhas. Suas regressões permanecem na suíte. Após [#24](024-banco-de-dados.md), [#25](025-desempenho.md), [#26](026-cobertura-de-testes.md), [#27](027-openapi.md), [#28](028-devcontainer.md) e #29, a suíte evoluiu de 99 para 110 testes aprovados. Ruff, formatação, check e makemigrations sem alterações. Cobertura combinada final 96,57%, com anexos 98,31%, auditoria 97,18%, chamados 98,13%, configuração 95,65%, contas 94,69% e notificações 100%. A #26 mediu 96,76% antes do acréscimo de código. Excluídos testes, cenários e migrações. CI remota dos PRs #25 a #29 aprovada. A verificação desta própria entrega depende do push.

| Revisão | Estado verificado |
| --- | --- |
| [#22](022-arquitetura.md) ação 1 | Implementado e validado. PUT de cobertura caiu de 21 para 15 comandos SQL. |
| #22 ação 2 | Implementado e validado. test_matriz compara destinatários com visibilidade em mudança, conta inativa e autoria. |
| #22 ação 3 | Implementado e validado. Chaves exatas dos indicadores e ausência de detalhe e ponto individual para administrador. |
| #22 ação 4 | Pendente. Envio.post ainda recodifica antes de verificar autorização da origem. Introduzir pré-verificação sem remover a revalidação sob bloqueio. |
| #22 ação 5 | Implementado parcialmente. README registra formato canônico e tolerância. Falta regressão específica de equivalência entre formatos. |
| [#23](023-seguranca.md) ambiente | Bloqueado para encerramento. Verificação local limitada não comprova correção da divergência anterior. Requer confirmação privada no ambiente afetado. |
| #23 infraestrutura | Pendente. Confirmar acesso externo, retenção, logs e proteção de mídia no destino. |
| #23 matriz | Implementado parcialmente. IDs, totais, páginas, mudança com controle positivo e inativação automatizados. Falta cruzar todos os recursos vinculados com todos os perfis. |

### Ordem recomendada

1. **Alta antes de compartilhamento** — resolver a pendência privada, consolidar a branch de entrega, controlar segredos e acesso ao banco e mídia, testar o proxy e a limitação de entrada por cliente.
2. **Alta antes de produção** — estabelecer monitoramento e retenção, medir concorrência e recuperação com volume representativo, validar TLS e políticas HSTS, exercitar Google e SMTP se habilitados.
3. **Média para integração** — permitir redescobrir fotos por origem autorizada, testar payloads reais contra OpenAPI, resolver a pré-verificação de uploads, ampliar a matriz de regressão e validar datas.
4. **Ambiente opcional** — Bubblewrap bloqueado pelo runtime. Usar extensão do VS Code no host. Validar Dev Container e Codespaces em sessão independente.

## Histórico de entregas

SHA na tabela identifica a ponta do PR consultado. Parte do histórico recebeu merges e os commits próprios da árvore consolidada podem ter outros hashes. Em particular as tasks 18 a 20 aparecem nela como 2763e6a, 42752ba e 7260fbe. PRs 1–23 integrados em suas bases, PRs 25–29 abertos na consulta. A linha 29 aponta para o histórico e a busca por branch porque o próprio SHA e o número do PR só são atribuídos depois da gravação.

| Task | Branch | Base real | SHA do PR | GitHub |
| --- | --- | --- | --- | --- |
| 1 | rua-01-base-django | main | fd4affd | [#1](https://github.com/rua-app/rua-monolito/pull/1) |
| 2 | rua-02-perfis-municipais | rua-01-base-django | b3129e5 | [#2](https://github.com/rua-app/rua-monolito/pull/2) |
| 3 | rua-03-autenticacao-local | rua-02-perfis-municipais | cdbe311 | [#3](https://github.com/rua-app/rua-monolito/pull/3) |
| 4 | rua-04-cadastro-cidadao | rua-03-autenticacao-local | 3cb7db0 | [#4](https://github.com/rua-app/rua-monolito/pull/4) |
| 5 | rua-05-encaminhamento | rua-04-cadastro-cidadao | 7557fad | [#5](https://github.com/rua-app/rua-monolito/pull/5) |
| 6 | rua-06-abertura-chamado | rua-05-encaminhamento | 640f509 | [#6](https://github.com/rua-app/rua-monolito/pull/6) |
| 7 | rua-07-consulta-chamados | rua-06-abertura-chamado | 1c6ab88 | [#7](https://github.com/rua-app/rua-monolito/pull/7) |
| 8 | rua-08-atendimento | rua-07-consulta-chamados | 8662dd6 | [#8](https://github.com/rua-app/rua-monolito/pull/8) |
| 9 | rua-09-fotos | rua-07-consulta-chamados | ca42fb5 | [#9](https://github.com/rua-app/rua-monolito/pull/9) |
| 10 | rua-10-prefeituras | rua-07-consulta-chamados | 55ac63b | [#10](https://github.com/rua-app/rua-monolito/pull/10) |
| 11 | rua-11-secretarias | rua-07-consulta-chamados | 6de327b | [#11](https://github.com/rua-app/rua-monolito/pull/11) |
| 12 | rua-12-gestao-categorias | rua-07-consulta-chamados | 464138b | [#12](https://github.com/rua-app/rua-monolito/pull/12) |
| 13 | rua-13-login-google | rua-07-consulta-chamados | 7b2165a | [#13](https://github.com/rua-app/rua-monolito/pull/13) |
| 14 | rua-14-indicadores-municipais | rua-07-consulta-chamados | 2c9a2f7 | [#14](https://github.com/rua-app/rua-monolito/pull/14) |
| 15 | rua-15-comentarios | rua-07-consulta-chamados | 450c300 | [#15](https://github.com/rua-app/rua-monolito/pull/15) |
| 16 | rua-16-auditoria | rua-07-consulta-chamados | 76f4801 | [#16](https://github.com/rua-app/rua-monolito/pull/16) |
| 17 | rua-17-indicadores-gerais | rua-07-consulta-chamados | 46a6f5e | [#17](https://github.com/rua-app/rua-monolito/pull/17) |
| 18 | rua-18-acompanhamento | rua-07-consulta-chamados | 04023dd | [#18](https://github.com/rua-app/rua-monolito/pull/18) |
| 19 | rua-19-notificacoes | rua-18-acompanhamento | 56d1a9f | [#19](https://github.com/rua-app/rua-monolito/pull/19) |
| 20 | rua-20-pontos-mapa | rua-19-notificacoes | 4ba4462 | [#20](https://github.com/rua-app/rua-monolito/pull/20) |
| 21 | fix/estabilizacao-backend | rua-20-pontos-mapa | 81f975e | [#21](https://github.com/rua-app/rua-monolito/pull/21) |
| 22 | docs/revisao-arquitetura | fix/estabilizacao-backend | 63fa792 | [#22](https://github.com/rua-app/rua-monolito/pull/22) |
| 23 | docs/revisao-seguranca | docs/revisao-arquitetura | 3ee14a9 | [#23](https://github.com/rua-app/rua-monolito/pull/23) |
| 24 | revisao/banco-de-dados | docs/revisao-seguranca | 07a8a32 | [#25](https://github.com/rua-app/rua-monolito/pull/25) |
| 25 | perf/consultas | revisao/banco-de-dados | bf975dc | [#26](https://github.com/rua-app/rua-monolito/pull/26) |
| 26 | test/cobertura | perf/consultas | a8f933e | [#27](https://github.com/rua-app/rua-monolito/pull/27) |
| 27 | docs/openapi | test/cobertura | 4c1dc3e | [#28](https://github.com/rua-app/rua-monolito/pull/28) |
| 28 | chore/ambiente-local | docs/openapi | 37b50b1 | [#29](https://github.com/rua-app/rua-monolito/pull/29) |
| 29 | chore/preparacao-producao | chore/ambiente-local | [Histórico](https://github.com/rua-app/rua-monolito/commits/chore/preparacao-producao/docs/relatorios/relatorio-final-backend.md) | [PR da entrega](https://github.com/rua-app/rua-monolito/pulls?q=is%3Apr+head%3Achore%2Fpreparacao-producao) |
