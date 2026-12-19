# 023 · Segurança e isolamento municipal

**A RN001 foi respeitada na matriz local.** A autora viu os dois chamados na cidade de origem. Com a mesma sessão, logo após mudar a residência, deixou de ver os dois e os respectivos recursos. A prefeitura de origem manteve o histórico. O administrador obteve os indicadores agregados e recebeu 404 nos detalhes dos chamados.

| Estado | Conclusão e impacto |
| --- | --- |
| Controle confirmado | A API aplicou as restrições de leitura e escrita esperadas nas requisições avaliadas. Nenhuma falha de isolamento municipal foi reproduzida. |
| Falha local confirmada | Uma divergência nas permissões do ambiente de desenvolvimento requer tratamento privado. A evidência é de configuração. Não foi constatado acesso por terceiros. |
| Sem verificação | Permissões do repositório remoto, infraestrutura implantada, provedores reais e registros de produção ficaram fora da revisão. Não se pode extrapolar o resultado local para esses ambientes. |

**Prioridade imediata.** O responsável pelo ambiente deve tratar a divergência em canal privado, revisar o acesso efetivo e confirmar que apenas as identidades autorizadas mantêm as permissões necessárias. Esta versão omite detalhes operacionais. A revisão não alterou permissões nem abriu uma issue.

## Escopo e método

- **Base analisada** — `docs/revisao-arquitetura` em `63fa792eb725860d6a09f9358db6633462310429`. A referência local de acompanhamento coincidia com a branch. O último estado conhecido do PR #22 era aberto. A revisão ocorreu sem consulta externa.
- **Escopo** — Contas, chamados, anexos, notificações, auditoria, configuração e documentação. Referências em `AGENTS.md`, `TASKS.md` (#03, #04, #06 a #11, #13 a #20), `README.md` e `PROGRESSO.md`.
- **Ambiente** — PostgreSQL 17.12 descartável, socket privado, segredos efêmeros, mídia temporária e cliente de testes do DRF. A revisão não carregou o arquivo local de segredos. Os testes usaram identidades fictícias, sem chamadas a sistemas externos.
- **Evidência** — Os códigos M (matriz), E (escrita) e P (privacidade) identificam verificações complementares executadas em memória pelo shell do Django. Os nomes iniciados por `test_` identificam testes versionados da suíte. Os cenários complementares não entram na contagem de 99 testes. A transação foi revertida e a ausência de usuários, chamados e eventos de teste foi conferida.

## Matriz de leitura

A carga de `contas/cenarios.py` → `carregar` criou duas prefeituras. Na cidade A havia a autora A1, a moradora A2 e as secretarias Obras e Limpeza. Na cidade B havia o morador B1 e a secretaria Vias. A revisão também usou o administrador de negócio, uma sessão anônima e a sessão de A2 durante sua desativação.

A1 abriu dois chamados de Pavimentação em A, um público e um privado, ambos destinados a Obras. Cada um recebeu coordenadas, uma etapa, uma foto de abertura e uma foto da etapa. A1 e A2 seguiram o público, que recebeu um comentário de A2. A etapa de cada chamado gerou os avisos avaliados. As sessões autenticadas da matriz usaram credenciais emitidas localmente por `contas/autenticacao.py` → `emitir`.

### Como ler os resultados

Nas colunas de recursos e comentários, os códigos HTTP seguem a ordem **público / privado**. Comentários só são permitidos no público. A coluna de totais apresenta **lista / mapa**. Para cada chamado, o código da coluna de recursos foi conferido separadamente no detalhe, na lista de etapas, no link da etapa e nas duas fotos. Na caixa, um número de 0 a 2 representa a contagem com HTTP 200. Os demais valores são códigos HTTP. A leitura de cada aviso também foi verificada pelo destinatário e pelos demais perfis.

| Teste | Perfil e relação | Acesso esperado | Totais observados | Recursos observados | Comentários observados | Caixa observada |
| --- | --- | --- | --- | --- | --- | --- |
| M1 | A1, autora local e seguidora | Ambos, 2 avisos | 2 / 2 | 200 / 200 | 200 / 404 | 2 |
| M2 | A2, moradora local e seguidora | Só público, 1 aviso | 1 / 1 | 200 / 404 | 200 / 404 | 1 |
| M3 | B1, outra cidade | Nenhum, sem avisos | 0 / 0 | 404 / 404 | 404 / 404 | 0 |
| M4 | Prefeitura de A, cidade responsável | Ambos, sem caixa de cidadão | 2 / 2 | 200 / 200 | 200 / 404 | 403 |
| M5 | Prefeitura de B, outra cidade | Nenhum, sem caixa de cidadão | 0 / 0 | 404 / 404 | 404 / 404 | 403 |
| M6 | Obras, responsável em A | Ambos, sem caixa de cidadão | 2 / 2 | 200 / 200 | 200 / 404 | 403 |
| M7 | Limpeza, outra fila em A | Nenhum, sem caixa de cidadão | 0 / 0 | 404 / 404 | 404 / 404 | 403 |
| M8 | Vias, equipe de B | Nenhum, sem caixa de cidadão | 0 / 0 | 404 / 404 | 404 / 404 | 403 |
| M9 | Administrador de negócio | Nenhum individual, sem caixa | 0 / 0 | 404 / 404 | 404 / 404 | 403 |
| M10 | Anônimo | Autenticação exigida | 401 / 401 | 401 / 401 | 401 / 401 | 401 |
| M11 | A2 desativada após autenticar | Sessão recusada | 401 / 401 | 401 / 401 | 401 / 401 | 401 |
| M12 | A1 após mudança para B, mesma sessão | Nenhum antigo, sem avisos de A | 0 / 0 | 404 / 404 | 404 / 404 | 0 |
| M13 | Prefeitura de A após a mudança de A1 | Ambos preservados, sem caixa | 2 / 2 | 200 / 200 | 200 / 404 | 403 |

**M14 · Controle positivo após a mudança.** B1 abriu um terceiro chamado público em B. Esperava-se que A1 visse apenas esse registro. Lista e mapa mostraram somente o novo ID, e o detalhe retornou 200. A prefeitura de B viu o novo chamado e a de A continuou vendo apenas os dois originais. Assim, a perda de acesso de M12 decorreu da residência, com a sessão ainda válida.

### Por que os resultados diferem

- **Escopo antes da contagem.** Em `chamados/consultas.py`, `visiveis_para` exige, para o cidadão, município atual igual ao da secretaria **E** (público **OU** autoria própria). A residência vem de uma subconsulta ao banco. `filtrar_chamados` parte desse conjunto. `chamados/views.py` → `Chamados.get_queryset` e `chamados/mapa.py` → `Mapa.get_queryset` entregam a consulta já restrita à paginação.
- **Filtros e páginas.** Nos perfis ativos, M1–M9 e M12–M13 compararam os IDs e totais sem filtros, com categoria, secretaria e situação na lista, e com área e categoria no mapa. Com tamanho 1, a soma das páginas reproduziu os IDs autorizados, sem registros adicionais. A página excedente retornou 404 nas duas rotas. Os filtros de autoria e acompanhamento não recuperaram chamados antigos, mesmo com o vínculo de A1 ainda ativo.
- **Recursos vinculados.** `DetalheEtapa.get_queryset` em `chamados/views.py` e `Foto.get` em `anexos/views.py` partem do escopo do chamado. `Comentarios.chamado` em `chamados/comentarios.py` exige também visibilidade pública, inclusive para a autora. `avisos_para` em `notificacoes/servicos.py` exige o destinatário e um chamado ainda visível. A caixa dos órgãos e do administrador é recusada por `caixa` em `notificacoes/views.py`.

Testes relacionados em `chamados/test_consulta.py` → `test_matriz_de_acesso_a_lista_total_e_detalhe`, `test_filtros_e_paginacao_so_restringem` e `test_atualiza_residencia_ate_para_autor_e_consulta_ja_construida`, `chamados/test_mapa.py` → `test_fluxo_e_perda_de_acesso` e `anexos/tests.py` → `test_fotos_privadas_e_mudanca`.

## Escrita, autoria e gestão municipal

**E1 · Mudança de status do chamado público de A.** Cada tentativa partiu de `EM_ANALISE` e foi revertida separadamente. O serviço `chamados/atendimento.py` → `chamado_para_atendimento` consulta o chamado visível, bloqueia a linha e exige perfil institucional autorizado. As recusas mantiveram o status e as contagens de auditoria e avisos. Nas duas mudanças aceitas, o evento de atualização identificou a conta da sessão.

| Perfil e relação | Esperado | Observado | Evidência |
| --- | --- | --- | --- |
| Prefeitura de A e Obras, responsáveis | Alterar | 200 para cada uma, status `ABERTO` | E1, `chamados/test_atendimento.py` → `test_fluxo_completo_em_duas_cidades_e_mudanca_do_autor` |
| A1, autora sem perfil de equipe | Negar escrita | 403 | E1, `test_escrita_apenas_pela_equipe_responsavel` |
| Limpeza, outra fila de A | Ocultar chamado | 404 | E1, mesmo teste de equipe |
| Prefeitura de B e Vias, outra cidade | Ocultar chamado | 404 para ambas | E1, mesmo teste de equipe |
| Administrador, sem fila | Ocultar chamado | 404 | E1, mesmo teste de equipe |
| Anônimo | Exigir autenticação | 401 | E1 |
| A1 após mudar de cidade | Impedir comentar, seguir e marcar avisos antigos como lidos | 404 nas três operações, nenhum comentário novo nem aviso marcado | E2, `chamados/test_comentarios.py` → `test_ordem_e_residencia` e `notificacoes/tests.py` → `test_mudanca_e_cancelamento_antes_do_envio` |
| A1 e A2, seguidoras após a mudança de A1 | Avisar somente a residente de A | Nova mudança gerou um único aviso para A2 | E2, `notificacoes/servicos.py` → `destinatarios` |
| Prefeitura, gestão de secretarias | Criar localmente e impedir alteração externa | Criação local 201, edição em outra cidade 404, transferência no corpo 400 | `contas/test_secretarias.py` → `test_gestao_local` |
| Prefeitura, cobertura e catálogo | Restringir a cobertura à cidade e reservar edição global ao administrador | Destino externo 400, gestão de outra cidade 404, edição global pela prefeitura 403 | `chamados/test_catalogo.py` → `test_reversao_e_isolamento` e `test_catalogo_global` |
| Cidadão, equipe e titular de cadastro | Derivar autor, destino e privilégios da sessão e dos vínculos | Campos de controle indevidos receberam 400. Na matriz, as linhas gravadas identificaram A1 na abertura, A2 no comentário e Obras nas etapas | `chamados/test_abertura.py` → `test_recusa_autoria_destino_e_estado_forjados`, `chamados/test_atendimento.py` → `test_etapas_ordenadas_sem_alterar_estado_e_autoria_protegida`, `contas/test_cadastro.py` → `test_edicao_estrita_do_proprio_cidadao` |

### Painéis e acesso individual

**P1 · Antes da mudança de residência.** A prefeitura de A deveria contar os dois chamados e a de B nenhum. Os painéis locais retornaram 2 e 0. O administrador obteve total 2, com 2 em A e 0 em B. O agregado de A coincidiu com o painel local. A verificação das chaves de cada grupo confirmou apenas dia, nome da categoria ou bairro e a contagem. O ID no painel geral identifica a prefeitura. A1, Obras e as duas prefeituras receberam 403 nos dois painéis exclusivos do administrador.

O administrador continua sujeito a M9 e E1. O acesso agregado não abriu o conteúdo individual. Ver `chamados/indicadores.py` → `exigir_administrador`, `Plataforma.get`, `PorMunicipio.get` e `chamados/test_indicadores.py` → `test_plataforma`.

## Autenticação e ciclo de vida da sessão

`contas/autenticacao.py` → `validar` verifica o tipo da credencial, a validade e a conta atual. `pode_entrar` exige conta ativa e perfil de negócio válido. A secretaria depende também da prefeitura ativa. `consumir` bloqueia a renovação e a consome na transação. Os prazos padrão em `configuracao/settings.py` são 15 minutos para acesso e sete dias para renovação.

| Cenário e perfil | Esperado | Observado | Teste correspondente |
| --- | --- | --- | --- |
| Quatro perfis ativos, consultando a própria conta | Sessão válida sem divulgar credenciais no perfil | 200, perfil com ID, nome, e-mail, papel e prefeitura, sem senha ou identidade externa | `contas/test_autenticacao.py` → `test_quatro_perfis_e_municipios_sem_segredos` |
| Conta ausente, inativa, técnica ou senha incorreta | Resposta uniforme | 401 com a mesma mensagem genérica | `test_mensagem_generica_sem_perfil_e_desativado` |
| Titular com acesso ou renovação expirados | Recusar ambos | 401 em ambos | `test_sem_credencial_troca_de_finalidade_adulteracao_e_expiracao` |
| Titular durante rotação e saída | Uso único da renovação, acesso já emitido válido até expirar | Rotação 200, reutilização 401, saída 204, renovação encerrada 401, acesso ainda válido 200 | `test_rota_renovacao_saida_e_validade_do_acesso_emitido` |
| Duas renovações simultâneas | Só uma operação bem-sucedida | Uma aceita e outra recusada | `test_apenas_uma_rotacao_simultanea` |
| Cidadão desativado após entrar | Bloquear uso da sessão | Perfil e renovação 401, recursos da matriz 401 | `test_sessao_revista_no_banco` e M11 |
| Secretaria com prefeitura suspensa e cidadão da cidade | Bloquear a equipe e preservar o histórico do cidadão | Sessão institucional 401, detalhe para o cidadão 200, nova abertura 400 | `contas/test_prefeituras.py` → `test_desativacao_e_historico` |
| Entrada local acima do limite configurado | Limitar tentativas | 429 após dez recusas no mesmo período | `contas/test_autenticacao.py` → `test_limite_mesmo_com_cabecalho_de_proxy_forjado` |
| Cidadão Google na primeira entrada, repetição e desativação | Exigir residência inicial, manter a conta e bloquear inativa | Sem residência 400, repetição 200 com cidade preservada, conta sem senha utilizável, inativa 401 | `contas/test_google.py` → `test_primeira_entrada_e_repeticao` |
| Provedor simulado recusa identidade ou há colisão de e-mail | Negar entrada e preservar contas existentes | 401 para recusa de validade, assinatura, audiência ou emissor, e-mail sem verificação e colisões locais ou institucionais. Sem nova conta vinculada | `contas/test_google.py` → `test_provedor_recusa` e `test_colisoes_e_email_nao_verificado` |

A saída revoga a renovação apresentada. O acesso já emitido segue o contrato do README, sujeito à expiração e à situação da conta em cada requisição. Em `contas/google.py`, `verificar` delega a validação ao provedor e `entrar` usa a identidade verificada. O teste substituiu `verify_oauth2_token` por uma simulação. Com a lista de clientes vazia, a API recusou a entrada antes de consultar o provedor (P6). A comunicação e a validação pelo serviço real ficaram fora do escopo.

## Privacidade, mídia e documentação

| Evidência | Controle esperado | Resultado local |
| --- | --- | --- |
| M1–M13, `chamados/serializers.py` → `ResumoChamado` e `DetalheChamado` | Limitar os campos por recurso e não incluir dados do autor | As chaves das respostas autorizadas corresponderam aos contratos. O detalhe acrescentou descrição e localização. O mapa retornou somente ID, coordenadas, categoria e status. A etapa identificou o órgão. Comentários não incluíram identidade do cidadão. |
| M1–M13, `anexos/views.py` → `Envio.post` e `Foto.get` | Servir mídia apenas a quem pode consultar a origem | Quatro fotos em armazenamento temporário. Cada resposta permitida entregou JPEG sem EXIF e com `Cache-Control: private, no-store`. Os cabeçalhos omitiram a chave interna. Recusas não transmitiram o arquivo. A aplicação usa diretório privado sem rota direta de mídia. |
| M1–M13 e E2, `notificacoes/tests.py` → `test_destinatarios_e_leitura` e `test_mudanca_e_cancelamento_antes_do_envio` | Evitar duplicação e restringir leitura e envio | Três avisos para duas etapas. A autora que também seguia recebeu um por etapa. A2 recebeu somente o do público. Avisos alheios ficaram inacessíveis. A simulação de e-mail respeitou a mudança de cidade e o cancelamento antes do envio. |
| P2 e P5, `configuracao/urls.py`, `configuracao/urls_v1.py` e `configuracao/settings.py` | Aplicar autenticação por padrão e respeitar a permissão do recurso nos metadados | Dos 31 padrões de URL, 24 exigem autenticação por padrão e 7 admitem requisição sem sessão prévia (saúde, municípios, cadastro e quatro operações de autenticação). Renovação e saída exigem a credencial correspondente. OPTIONS de chamados retornou 401 para anônimo e 200 para A1. Municípios permitiu OPTIONS anônimo e expôs somente ID, município e UF na lista. |
| P5, documentação | Distinguir a documentação do repositório dos recursos servidos pela API | Não há rota de documentação interativa, esquema, administração Django ou publicação dos relatórios na aplicação. As permissões remotas de leitura e escrita não foram verificadas. |
| P4 e P6, `configuracao/api.py` → `tratar_excecao`, `contas/views.py` → `Sessao` | Não reproduzir credenciais ou conteúdo privado nos erros e nas mensagens de log | As 196 mensagens formatadas de `django.request` da matriz e as 5 do cenário de autenticação não continham os marcadores sensíveis avaliados em cada cenário. Em P6, as respostas de autenticação usaram `no-store`. O teste de falha de e-mail em `notificacoes/tests.py` → `test_rollback_e_falha_do_canal` também confirmou a omissão do detalhe interno. |
| `configuracao/tests.py` → `TestesConfiguracao`, `.gitignore` e `.github/workflows/qualidade.yml` | Configuração por ambiente, falha sem segredo obrigatório e depuração desativada | A falta de chave impediu a inicialização. DEBUG permaneceu falso por padrão. O Git ignora o arquivo local de segredos e a mídia privada. Somente o exemplo de ambiente está rastreado entre esses arquivos. O fluxo de CI declara leitura de conteúdo e gera segredos temporários. |

O exame de logs cobriu mensagens formatadas pelo processo local. Na matriz foram comparados conteúdo fictício, e-mails de teste, acessos de teste e a chave efêmera. No cenário de autenticação foram incluídos senha de teste, renovação e mensagem simulada do provedor. Essas conferências não abrangem todos os caminhos de exceção ou coletores externos.

### Auditoria

**P3 · Estrutura e conteúdo.** A introspecção do PostgreSQL confirmou 14 tabelas de negócio com gatilho ativo e exatamente seis colunas na tabela de eventos. Nos 49 eventos da matriz, as ações eram válidas, as entidades estavam entre as 14 tabelas, as chaves tinham o formato previsto, os autores correspondiam a contas da carga e as datas tinham fuso. A tabela guarda `id`, `usuario_id`, `acao`, `entidade_tipo`, `entidade_id` e `ocorreu_em`. Não inclui valores anteriores, conteúdo das linhas ou arquivos. Os identificadores ainda permitem correlacionar operações e requerem acesso restrito.

- Em uma categoria fictícia, criação, edição e remoção produziram INSERT, UPDATE e DELETE, nessa ordem, com o mesmo autor e a mesma chave. E1 distinguiu a prefeitura da secretaria na atualização do chamado.
- `auditoria/contexto.py` → `autoria` define o autor na transação. `auditoria/migrations/0002_gatilhos.py` → `rua_auditar_v1` lê o contexto e grava a chave. Em `auditoria/tests.py`, `test_isolamento`, `test_institucional` e `test_operacoes_e_rollback` confirmaram a recusa sem autor, a separação de autor e alvo e a reversão conjunta.
- Em `notificacoes/tests.py`, `test_destinatarios_e_leitura` confirmou que a equipe responde pelo INSERT e o destinatário pelo UPDATE de leitura. Repetir a leitura não gerou outro evento.

## Ações e pendências

| Prioridade | Estado e impacto | Ação e critério de conclusão |
| --- | --- | --- |
| Alta | Divergência local confirmada por metadados. Pode afetar a confidencialidade ou a integridade em ambiente compartilhado. | Comunicar em privado ao responsável pelo ambiente. Revisar o acesso efetivo e repetir a conferência após o ajuste. Não há evidência de uso indevido nesta revisão. |
| Média | Sem verificação externa. A proteção da API não comprova isolamento na infraestrutura. | Em revisão autorizada separada, conferir permissões dos documentos e da mídia, visibilidade do repositório, retenção da auditoria e tratamento de logs no ambiente implantado. |
| Média | Cobertura de regressão. Parte da comparação entre perfis e recursos foi executada apenas em memória. | Em futura task de testes, automatizar M1–M14, incluindo o controle positivo na nova cidade e o uso da mesma sessão. Exigir igualdade dos IDs e totais em todas as páginas autorizadas. |

## Validação e limites

| Comando | Resultado |
| --- | --- |
| `uv run --locked ruff check .` | Aprovado |
| `uv run --locked ruff format --check .` | Aprovado |
| `uv run --locked python manage.py check` | Nenhum problema |
| `uv run --locked python manage.py makemigrations --check --dry-run` | Nenhuma alteração detectada |
| `uv run --locked python manage.py test -v 2` | 99 testes aprovados, sem falhas preexistentes na base analisada |
| `git diff --check` e `git diff --cached --check` | Sem erros de espaços em branco |

A primeira execução complementar foi interrompida porque o roteiro temporário fechou novamente uma resposta de imagem já consumida. Removido esse fechamento redundante, a matriz foi refeita integralmente e passou. A suíte do projeto não foi alterada.

A validação local usou PostgreSQL 17 em vez da versão 18 prevista na CI. Não foram utilizados serviços externos, contas reais, provedor Google real ou SMTP real. Esta entrega se restringe ao diagnóstico e ao controle de progresso. Não houve alteração de código, permissões, dependências ou migrações.
