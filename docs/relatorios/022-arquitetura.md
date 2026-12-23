# 022 · Arquitetura e qualidade do código

**O RUA continua organizado como monólito modular.** Uma aplicação Django publica a API, cinco apps dividem o domínio e o PostgreSQL permite gravar atendimento, notificações e auditoria na mesma transação. A primeira melhoria recomendada é reduzir a duplicação na troca de responsável. A mesma requisição valida a prefeitura e lê a cobertura duas vezes, enquanto mantém bloqueios no banco.

| Referência | Escopo |
| --- | --- |
| Código analisado | [81f975e8b8baf36743e071561d4f88c5abab4873](https://github.com/rua-app/rua-monolito/commit/81f975e8b8baf36743e071561d4f88c5abab4873) em `fix/estabilizacao-backend`, [PR #21](https://github.com/rua-app/rua-monolito/pull/21) aberto durante a revisão |
| Entrega | `docs/revisao-arquitetura`. Apenas este relatório e `PROGRESSO.md`. |
| Referências | `AGENTS.md`, `TASKS.md` (#01 a #20), `PROGRESSO.md`, `README.md`, código, migrações e testes da base |

## Dependências reais

As setas partem de quem depende. Linhas contínuas representam imports Python, pontilhadas representam vínculos de modelo e grossas representam chamadas durante a execução. O recorte mostra os cinco apps em produção. A composição das rotas fica em `configuracao/urls_v1.py` (`urlpatterns`). Os quatro apps HTTP usam utilitários de `configuracao/api.py`. Auditoria não publica rotas.

```mermaid
flowchart LR
    C[contas] -->|vinculo_local| H[chamados]
    H -->|perfis e prefeitura_ativa| C
    H -.->|autor, secretaria e cidadão| C
    C -->|nova_conta e autoria| A[auditoria]
    A -.->|AUTH_USER_MODEL| C
    H -->|servico e escrita| A
    X[anexos] -->|visiveis_para e exigir_equipe| H
    X -.->|Chamado ou Etapa| H
    X -->|autoria| A
    H -->|import de notificar| N[notificacoes]
    H ==>|etapa ou mudança de status| N
    N -->|visiveis_para| H
    N -.->|Chamado| H
    N -->|Cidadao e perfil_de| C
    N -.->|destinatário| C
    N -->|escrita| A
    C ==>|reativação de secretaria| H
    N ==>|revalidar acesso ao aviso| H
```

| Módulo | Responsabilidade e entradas públicas sob `/api/v1/` | Dependências e evidências por arquivo e símbolo |
| --- | --- | --- |
| Contas | Identidade, sessões, perfis, residência e gestão de órgãos. `autenticacao/*`, `contas/eu/`, `cidadaos/`, `municipios/`, `prefeituras/` e `secretarias/`. | `contas/autenticacao.py` → `AutenticacaoJWT`, `pode_entrar`. `contas/models.py` → `GerenciadorUsuario._criar` usa auditoria. `contas/secretarias.py` → `DetalheSecretaria.patch` chama `vinculo_local` de chamados. A carga de demonstração também usa `atribuir_categoria`. |
| Chamados | Catálogo, cobertura, localização, abertura, consulta, etapas, status, comentários, acompanhamento, mapa e indicadores. Rotas em `chamados/urls.py` → `urlpatterns`. | `chamados/models.py` → `Chamado` referencia `Cidadao` e `Secretaria`, sem FK para prefeitura. `Etapa.autor` referencia `Usuario`. `chamados/abertura.py` → `abrir_chamado` usa perfis e auditoria. `chamados/atendimento.py` → `registrar_etapa` e `alterar_status` chamam notificações. |
| Anexos | Recebe fotos em chamados ou etapas e serve `imagens/{id}/` com autenticação. | `anexos/models.py` → `Imagem` usa FKs por nome e a restrição `imagem_origem_exclusiva`. `anexos/views.py` → `Envio.post` e `Foto.get` consultam chamados. A escrita usa `autoria` e o armazenamento do Django. |
| Auditoria | Fornece contexto transacional e captura INSERT, UPDATE e DELETE por linha. Entradas internas `autoria`, `servico`, `escrita` e `nova_conta` em `auditoria/contexto.py`. | `auditoria/models.py` → `Auditoria.usuario` referencia a conta por configuração. `auditoria/migrations/0002_gatilhos.py` → `rua_auditar_v1` consulta a tabela de usuários. `auditoria/gatilhos.py` → `gatilho_v1` fornece SQL às migrações. |
| Notificações | Recebe eventos de atendimento, seleciona destinatários, gera avisos e envia e-mail opcional. GET em `notificacoes/` e GET/PATCH em `notificacoes/{id}/`. | `notificacoes/models.py` → `Notificacao` referencia cidadão e chamado. `notificacoes/servicos.py` → `destinatarios`, `avisos_para` e `enviar_email` consultam contas e chamados. `notificacoes/views.py` → `Detalhe.patch` usa auditoria. |

**Ciclos entre apps.** Contas usa chamados na reativação e chamados usa contas na resolução municipal. Assim, mudar a semântica de vínculo ambíguo afeta também a gestão de secretarias. Atendimento importa notificações, que volta a consultas de chamados. Uma mudança na visibilidade precisa ser conferida tanto na caixa quanto no envio. Os caminhos terminam em arquivos diferentes, sem falha de importação na inicialização ou recursão observada. A referência de auditoria à conta é uma FK configurada e uma consulta SQL. Não há import Python reverso do modelo de usuário nesse caminho.

## Escrita de ponta a ponta

Cenário da carga em `contas/management/commands/carregar_demonstracao.py` → `Command.carregar`. Pavimentação é uma categoria compartilhada. Em Aparecida de Goiânia o destino é Obras. Em Goiânia é Vias.

1. **Identidade.** A cada requisição, `AutenticacaoJWT.authenticate` valida o acesso, recarrega conta e vínculos e aplica `pode_entrar`. Uma secretaria depende também da prefeitura ativa. `contas/servicos.py` → `perfil_de` exige um único perfil de negócio.
2. **Abertura.** Ana envia `POST chamados/` com título, descrição, categoria, visibilidade e endereço. `chamados/views.py` → `Chamados.post` valida `AberturaEntrada`. O decorador `@servico` de `abrir_chamado` abre `autoria(usuario.pk)`, que inicia `transaction.atomic()`. O serviço exige cidadão e obtém a cidade da residência. GPS é opcional.
3. **Destino.** `chamados/encaminhamento.py` → `resolver_secretaria` usa uma transação aninhada, bloqueia a prefeitura e a categoria, valida atividade e exige um vínculo local inequívoco com equipe ativa. A abertura bloqueia e relê o cidadão para detectar mudança de residência. Grava localização e chamado juntos, retorna 201 com `EM_ANALISE` e o ID de Obras. Trocas futuras de cobertura preservam esse destino.
4. **Vistoria e encerramento.** Obras envia `PATCH chamados/{id}/status/` para `ABERTO`, depois `POST chamados/{id}/etapas/` com a vistoria. A prefeitura local encerra com PATCH para `FECHADO`. Cada requisição tem sua própria transação via `@servico`. `chamado_para_atendimento` bloqueia o chamado visível e `exigir_equipe` restringe a escrita à equipe responsável ou à prefeitura local. `PROXIMO_STATUS` impede saltos e repetições com 409. A etapa registra autor e descrição sem status próprio.
5. **Avisos.** Cada uma dessas três escritas chama `notificar`. A consulta de cidadãos reúne autor e, se público, seguidores ativos, com residência atual e conta elegível. Um autor que também segue recebe um aviso por evento. `bulk_create` participa da transação da equipe. O e-mail opcional usa `on_commit` e revalida o acesso. Uma falha do canal não desfaz a vistoria.
6. **Autoria.** Em cada transação, `auditoria/contexto.py` → `definir` usa `set_config` local à transação para `rua.usuario_id`. O gatilho lê esse valor, valida o usuário e extrai a chave de NEW ou OLD. Ana responde pela abertura, Obras pela vistoria e a prefeitura pelo encerramento, inclusive pelos avisos gerados em cada operação. Ao marcar o aviso como lido, `@escrita` identifica o destinatário. Uma reversão desfaz também a auditoria.

Evidências em `chamados/test_atendimento.py` → `test_fluxo_completo_em_duas_cidades_e_mudanca_do_autor`, `chamados/test_abertura.py` → `test_troca_de_cobertura_preserva_destino_original`, `notificacoes/tests.py` → `test_destinatarios_e_leitura` e `test_rollback_e_falha_do_canal`, `auditoria/tests.py` → `test_cobertura_e_carga` e `test_operacoes_e_rollback`.

## Leitura e isolamento

Bia, moradora da mesma cidade, consulta `GET chamados/?status=ABERTO`. Após autenticação, `Chamados.get_queryset` valida filtros com `parametros_paginados`. Em `chamados/consultas.py`, `filtrar_chamados` parte de `visiveis_para`. A subconsulta de residência exige **mesmo município da secretaria E (público OU autoria própria)**. A prefeitura vê a cidade, a secretaria vê sua fila e o administrador recebe um conjunto vazio. Só depois entram filtros, ordenação por criação e ID decrescentes, contagem, paginação e `ResumoChamado`. A categoria vem por `select_related`.

| Recurso | Aplicação da regra | Diferença observada |
| --- | --- | --- |
| Lista e detalhe | `chamados/views.py` → `Chamados.get_queryset`, `Detalhe.get_object` | O detalhe busca o ID no conjunto autorizado e inclui localização. Inexistente e fora do escopo recebem 404. |
| Etapas e fotos | `chamados/views.py` → `DetalheEtapa.get_queryset` e `anexos/views.py` → `Foto.get` | A imagem é filtrada pelo chamado direto ou pelo chamado da etapa antes de abrir o arquivo. Só o autor anexa à abertura e só a equipe autorizada anexa à etapa. |
| Comentários | `chamados/comentarios.py` → `Comentarios.chamado` e `post` | Exige também chamado público, inclusive para o autor. Só cidadão autorizado escreve. Restrição prevista na #15. |
| Mapa | `chamados/mapa.py` → `Mapa.get_queryset` | Limita coordenadas e categoria após a autorização. Ordena por ID crescente. Sem GPS o chamado continua na lista. |
| Acompanhamento e avisos | `chamados/views.py` → `Seguir.definir`, `notificacoes/servicos.py` → `avisos_para` | Seguir exige chamado público. DELETE preserva a linha com `ativo=False`. A caixa combina destinatário e chamado visível. |

Ao mudar para Goiânia, Bia perde o detalhe, a foto, os comentários, as etapas e os avisos anteriores. O mapa e a lista de acompanhados deixam de contá-los. O mesmo corte vale para chamados próprios de Ana. Ver `chamados/test_mapa.py` → `test_fluxo_e_perda_de_acesso` e `chamados/test_consulta.py` → `test_atualiza_residencia_ate_para_autor_e_consulta_ja_construida`.

A expressão municipal é compartilhada nesses caminhos. A repetição relevante está em `destinatarios`, que parte do chamado para selecionar pessoas em lote. A direção inversa evita uma consulta de autorização por seguidor, mas exige manter as regras equivalentes. Não foi constatada divergência de acesso nos casos testados.

### Indicadores administrativos

Em `chamados/indicadores.py`, `Municipais.get` usa o escopo da prefeitura. `Plataforma.get` e `PorMunicipio.get` exigem administrador. A primeira agrega por prefeitura, inclusive sem movimento. A segunda consulta diretamente os chamados da cidade, mas entrega somente o resultado de `indicadores`, agrupado por dia, categoria e bairro. O ID da plataforma identifica a prefeitura. Nenhuma dessas respostas entrega o ID do chamado, título, endereço ou autor.

Em cenário descartável com um chamado público, o administrador recebeu total 1 e os três agrupamentos, mas obteve 404 no detalhe e 403 na consulta de categorias para abertura. A suíte também verificou mapa vazio para administrador e equivalência entre o painel local e o agregado administrativo em `chamados/test_indicadores.py` → `test_plataforma`. Não foi observado acesso individual indevido.

## Contrato e custo de manutenção

### Comportamento frente à documentação

- **Formato de data mais permissivo.** O README orienta `AAAA-MM-DD`. O GET de chamados retornou 200 para `inicio=20260101`. `chamados/serializers.py` → `Periodo` usa o formato ISO aceito pelo DRF. A documentação não exige rejeição explícita da forma compacta. Restringir a entrada poderia afetar clientes atuais.
- **Decisão provisória preservada.** A edição do catálogo global cabe ao administrador e a cobertura à prefeitura. Essa diferença em relação ao RF004 já consta da #12 em `PROGRESSO.md`. Não foi tratada como defeito.
- **Contratos conferidos.** Endereço sem GPS, isolamento após mudança, transições, acompanhamento e avisos corresponderam aos cenários das tasks #06 a #08 e #18 a #20. Não foi confirmada quebra funcional nesses fluxos.

### Observações de implementação

- **Consultas repetidas.** Em banco isolado, com a carga de demonstração, JWT da prefeitura e PUT do responsável atual de Pavimentação, `CaptureQueriesContext` registrou 19 comandos SQL durante a requisição, incluindo controle transacional. Três consultas idênticas apareceram duas vezes cada, sobre prefeitura, usuário e vínculo. `Responsavel.validar` e `Responsavel.put` fazem leituras que `atribuir_categoria` repete. Há mais idas ao banco durante o bloqueio. O custo em milissegundos não foi medido. A lista e o painel já têm testes de quantidade constante de consultas em `test_ordem_estavel_e_quantidade_de_consultas_constante` e `test_plataforma`.
- **Regras nas views.** A troca do responsável e a remoção do vínculo antigo ficam em `chamados/catalogo.py` → `Responsavel.put`. Uma chamada direta a `atribuir_categoria` recusa substituição. Em `Seguir.definir`, permissão, bloqueio e idempotência também estão juntos. Uma segunda entrada de escrita teria de reproduzir essas garantias. Não foi encontrada outra entrada concorrente para acompanhamento.
- **Serializers.** Não foram encontradas escritas no banco, disparos de e-mail ou persistência de arquivos nos validadores examinados. Em `anexos/views.py`, `Entrada.validate_arquivo` decodifica e recodifica a foto em memória antes de `Envio.post` verificar a origem. Assim, até uma foto válida destinada a uma origem proibida consome processamento. A verificação final sob bloqueio é necessária para evitar usar uma permissão desatualizada.
- **Canal externo.** `notificacoes/servicos.py` → `notificar` registra um callback por destinatário quando o e-mail está habilitado. Cada callback recarrega dados e chama o canal de forma síncrona após o commit. O tempo da resposta pode crescer com o número de seguidores. O canal vem desligado e não houve medição com SMTP real.

## Plano de ação independente

A ordem considera alcance e custo de verificação. Esforço e risco são estimativas relativas. Cada proposta pode ser entregue separadamente.

| Ordem | Mudança proposta | Impacto | Esforço | Risco | Teste de eficácia |
| --- | --- | --- | --- | --- | --- |
| 1 | Concentrar a substituição no código existente de encaminhamento, reutilizando a prefeitura e a cobertura já validadas na transação. Preservar a recusa de substituição nas atribuições comuns. | Alto, menos leituras sob bloqueio e uma decisão de troca | Médio | Médio, concorrência | Repetir o PUT com captura de SQL, eliminar os três pares redundantes e manter idempotência, rollback e disputa de duas conexões em `test_catalogo.py` e `test_encaminhamento.py`. |
| 2 | Acrescentar uma matriz comum de testes entre `destinatarios` e `visiveis_para`, sem substituir a consulta em lote. | Alto, detecta desvio da RN001 | Baixo | Baixo | Comparar os IDs elegíveis com os moradores ativos que têm acesso e são autores ou seguidores ativos de chamado público. Incluir privado próprio, autor seguidor, inativo e mudança antes do envio. |
| 3 | Fixar em teste as chaves permitidas nos agregados administrativos, inclusive nos itens de cada grupo. | Alto, evita exposição futura ao alterar projeções | Baixo | Baixo | Criar um único chamado privado, conferir chaves exatas nos dois painéis, 404 no detalhe e nenhum ponto no mapa para o administrador. |
| 4 | Verificar permissão de envio antes da recodificação da foto, preservando a revalidação transacional antes de salvar. | Médio, evita trabalho em envios recusados | Médio | Médio, consulta adicional e ordem dos erros | Usar foto válida e monitorar a recodificação. Esperar zero conversões fora do escopo, uma no sucesso e nenhuma gravação se a residência mudar entre as verificações. |
| 5 | Documentar a forma canônica de data e a tolerância atual, sem restringir o parser. | Baixo, reduz dúvida de integração | Baixo | Baixo | Comparar os IDs retornados com a mesma data compacta e com hífens, incluindo meia-noite local e uma data impossível com 400. |

## Validação e limites

| Comando | Resultado na base analisada |
| --- | --- |
| `uv run --locked ruff check .` | Sem violações |
| `uv run --locked ruff format --check .` | Sem divergências de formatação |
| `uv run --locked python manage.py check` | Nenhum problema |
| `uv run --locked python manage.py makemigrations --check --dry-run` | Nenhuma mudança detectada |
| `uv run --locked python manage.py test -v 2` | 99 testes aprovados em 12,576 s |
| `git diff --check` e `git diff --cached --check` | Sem erros de espaços em branco |

A entrega #21 registrou seis regressões reproduzidas antes da correção e 99 testes aprovados depois. Não houve falha preexistente na suíte executada nesta revisão. O ambiente local usou PostgreSQL 17 descartável em socket privado, com dados fictícios. As verificações adicionais usaram o cliente de testes do DRF e reversão transacional. A versão 18 fica para a CI. Google e e-mail foram simulados. As propostas permanecem para avaliação posterior, sem alteração de código executável.
