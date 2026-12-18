# RUA • Plano de implementação do backend

Siga o ciclo do AGENTS.md para todas as entregas. A ordem de execução é de #01 a #20. A lista de dependências de cada seção descreve os pré-requisitos funcionais. A base Git é sempre a ponta da entrega anterior, exceto na primeira entrega ou no caso de uma task já integrada antes deste plano.

## Índice de branches, bases dos PRs e commits

| Task | Branch de origem | Base inicial do PR | Mensagem do commit |
|---|---|---|---|
| 01 | `rua-01-base-django` | `main` | `feat(contas): iniciar API e configurar usuário personalizado (#01)` |
| 02 | `rua-02-perfis-municipais` | `rua-01-base-django` | `feat(contas): modelar perfis e vínculos municipais (#02)` |
| 03 | `rua-03-autenticacao-local` | `rua-02-perfis-municipais` | `feat(contas): autenticar contas e encerrar sessões (#03)` |
| 04 | `rua-04-cadastro-cidadao` | `rua-03-autenticacao-local` | `feat(contas): cadastrar cidadãos e atualizar residência (#04)` |
| 05 | `rua-05-encaminhamento` | `rua-04-cadastro-cidadao` | `feat(chamados): resolver secretaria por categoria e município (#05)` |
| 06 | `rua-06-abertura-chamado` | `rua-05-encaminhamento` | `feat(chamados): abrir chamado por endereço (#06)` |
| 07 | `rua-07-consulta-chamados` | `rua-06-abertura-chamado` | `feat(chamados): restringir consultas ao escopo municipal (#07)` |
| 08 | `rua-08-atendimento` | `rua-07-consulta-chamados` | `feat(chamados): registrar etapas e controlar o atendimento (#08)` |
| 09 | `rua-09-fotos` | `rua-08-atendimento` | `feat(anexos): proteger envio e leitura de imagens (#09)` |
| 10 | `rua-10-prefeituras` | `rua-09-fotos` | `feat(contas): gerenciar prefeituras e provisionar administrador (#10)` |
| 11 | `rua-11-secretarias` | `rua-10-prefeituras` | `feat(contas): gerenciar secretarias por prefeitura (#11)` |
| 12 | `rua-12-gestao-categorias` | `rua-11-secretarias` | `feat(chamados): configurar catálogo e cobertura municipal (#12)` |
| 13 | `rua-13-login-google` | `rua-12-gestao-categorias` | `feat(contas): autenticar cidadãos com Google (#13)` |
| 14 | `rua-14-indicadores-municipais` | `rua-13-login-google` | `feat(chamados): calcular indicadores municipais (#14)` |
| 15 | `rua-15-comentarios` | `rua-14-indicadores-municipais` | `feat(chamados): permitir comentários em chamados públicos (#15)` |
| 16 | `rua-16-auditoria` | `rua-15-comentarios` | `feat(auditoria): registrar operações com gatilhos no PostgreSQL (#16)` |
| 17 | `rua-17-indicadores-gerais` | `rua-16-auditoria` | `feat(chamados): consolidar indicadores da plataforma (#17)` |
| 18 | `rua-18-acompanhamento` | `rua-17-indicadores-gerais` | `feat(chamados): ativar e desativar acompanhamento (#18)` |
| 19 | `rua-19-notificacoes` | `rua-18-acompanhamento` | `feat(notificacoes): avisar autores e seguidores autorizados (#19)` |
| 20 | `rua-20-pontos-mapa` | `rua-19-notificacoes` | `feat(chamados): fornecer pontos autorizados para o mapa (#20)` |

## Como usar este arquivo

Cada task tem seu próprio PR. Siga a sequência de validação, commit e publicação individual do AGENTS.md. A base indicada é a prevista com todas as branches abertas. Adapte main ao nome real da principal. Quando a entrega anterior já estiver integrada, confira o histórico e compare com a principal. Não solicite um novo prompt entre as tasks. Execute os testes e as verificações comuns descritos no AGENTS.md em todas as entregas. Atualize PROGRESSO.md dentro de cada commit. As rotas são relativas a `/api/v1/`, exceto `/saude/`. Os IDs dos exemplos são fictícios.

### Marcos de validação

- #08 • Demonstrar o primeiro atendimento completo com moradores de duas cidades.
- #14 • Demonstrar a administração, o uso de imagens, a integração Google simulada e os indicadores locais.
- #16 • Conferir a auditoria das tabelas já criadas e o isolamento transacional.
- #20 • Repetir o fluxo completo com as regras de acesso em comentários, fotos, notificações, acompanhamento e mapa. Conferir o escopo individual e os links dos 20 PRs.

## Task #01 • Base do projeto e usuário personalizado

- **Branch** `rua-01-base-django`
- **Base inicial do PR** `main`
- **Título do PR** [RUA 01] Base do projeto e usuário personalizado
- **Base** `base inicial`
- **Commit** `feat(contas): iniciar API e configurar usuário personalizado (#01)`
- Dependências • nenhuma
- Módulo • configuração e contas
- Requisitos • RF001, RNF001, RNF003

**Objetivo** • Subir a API em ambiente local e criar o banco do zero com o modelo de usuário definitivo.

### Preparação e dependências

O projeto começou com README.md mínimo. Inspecione o backend na raiz e complete o que faltar. Crie os arquivos ausentes e preserve o conteúdo útil. Se a task já tiver sido iniciada, complete apenas o que falta. Não recrie o repositório nem apague migrações ou dados.

Para um projeto novo, use CPython 3.14 convencional, Django 5.2 LTS a partir de 5.2.8, DRF, PostgreSQL 18 e psycopg[binary] 3. Confira a estabilidade e a compatibilidade das versões antes de fixá-las. Para o DRF, verifique a série 3.18 e use a estável compatível disponível caso a série planejada não esteja publicada. Documente a escolha em PROGRESSO.md.

Crie .python-version e pyproject.toml com uv. Declare Django, djangorestframework e psycopg[binary] em project.dependencies e Ruff no grupo dev. Configure lint, imports e formatação com 100 colunas. Use os testes do Django e DRF. Não duplique dependências em requirements.txt.

Gere uv.lock com uv lock, execute uv sync --locked e inclua os três arquivos no commit. Se uv faltar, prepare a instalação no ambiente de desenvolvimento. Não escreva uv.lock à mão nem versione .venv.

### Projeto e configuração

Crie manage.py, configuracao com settings, urls, urls_v1, saude, ASGI e WSGI, e somente o app contas. Use pt-br, America/Sao_Paulo, USE_TZ e BigAutoField. Defina AUTH_USER_MODEL = "contas.Usuario" antes de gerar ou aplicar a primeira migração.

Leia segredo, hosts, DEBUG e conexão do banco pelo ambiente. Trate False corretamente, desative depuração por padrão e falhe com erro seguro se faltar chave obrigatória. Versione .env.exemplo com valores fictícios e ignore .env, .venv e caches.

### Usuário e primeira migração

Modele Usuario na tabela usuario com AbstractBaseUser, PermissionsMixin e BaseUserManager. Use id BigAutoField, nome obrigatório de até 150 caracteres, email único de até 254, google_sub opcional e único de até 255, criado_em, is_active e is_staff. Faça USERNAME_FIELD apontar para email e inclua nome em REQUIRED_FIELDS. Não crie username.

Normalize todo o e-mail com trim e minúsculas também no login. Garanta unicidade canônica no banco. Preserve a caixa de google_sub e converta ausência em NULL. Implemente create_user e create_superuser. Rejeite privilégios indevidos e flags inválidas. O superusuário técnico deve estar ativo e ter senha, is_staff e is_superuser.

Use os validadores do Django, set_password() e check_password(). Reserve set_unusable_password() para conta externa com identificador válido. Documente password como senha_hash e is_active como ativo, sem duplicar colunas. Gere e confira contas.0001_initial com Usuario antes de migrate.

### Contrato da API

    GET /saude/   •   200   •   {"estado":"ok"}
    Reserve /api/v1/ e exija IsAuthenticated por padrão. Somente a saúde usa AllowAny, JSON e lista vazia de autenticadores. Garanta zero consultas SQL, inclusive com Accept de navegador. Retorne 405 para métodos de escrita e preserve HEAD e OPTIONS.

### Codespaces e ambiente local

Crie .devcontainer/devcontainer.json e compose.yaml com aplicacao e banco. Use Python, uv, Git, extensões Python e Ruff e o interpretador .venv/bin/python. Use pg_isready, volume nomeado em /var/lib/postgresql para a imagem oficial 18 e porta 8000 privada. Mantenha 5432 interna.

Prepare segredos locais antes de iniciar serviços dependentes. Nunca sobrescreva .env. Aguarde a prontidão do banco com tempo limite. Sincronize o lockfile, aplique migrações existentes em desenvolvimento e execute check. Reconstruir o contêiner deve preservar os dados.

Valide docker compose config --quiet e teste a inicialização se Docker estiver disponível.

### README.md em português brasileiro

Complete o README com objetivo do RUA, arquitetura, versões, pré-requisitos e estrutura de pastas. Inclua dois caminhos de instalação, no Codespaces e em ambiente local. Explique a preparação do uv, .env.exemplo, PostgreSQL, migrações, testes e Ruff.

Inclua comandos copiáveis na ordem de execução. No contêiner use uv run --locked python manage.py runserver 0.0.0.0:8000. Mostre como acessar /saude/ pela porta privada e o JSON esperado. Valide o roteiro em ambiente limpo e relate qualquer passo não testado.

### Testes de aceitação

Cubra nome vazio, e-mail inválido ou duplicado por caixa e espaços, restrição real do banco, senha fraca, hash, conta inativa, conta ativa sem credencial, vários google_sub nulos, duplicação externa e criação de superusuário.

Teste o JSON exato da saúde sem SQL e uma view protegida de teste com e sem autenticação. Verifique DEBUG=False e segredo ausente. Em banco descartável vazio, aplique as migrações duas vezes e confirme que a segunda execução não altera o esquema.

### Verificações da integração contínua

Em .github/workflows/qualidade.yml, execute a cada PR com PostgreSQL 18, segredos efêmeros e permissões mínimas. Rode a sequência abaixo apenas em banco isolado.

```bash
uv sync --locked
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked python manage.py check
uv run --locked python manage.py makemigrations --check --dry-run
uv run --locked python manage.py migrate --noinput
uv run --locked python manage.py test
git diff --check
```

### Revisão do ambiente já utilizado no RUA

Revise o Dev Container, o Dockerfile ou imagem de desenvolvimento e o Compose. Para o Codespace, configure um usuário de desenvolvimento sem privilégios compatível com a montagem. Verifique o UID e o GID antes de criar usuários ou grupos. Configure remoteUser para uma conta que exista na imagem. Valide a escrita em .venv e o acesso a Git e uv. Não dependa de ferramentas instaladas apenas em /root.

Inclua curl e certificados no ambiente de desenvolvimento. Disponibilize instalação opcional e reproduzível do Codex CLI para o usuário de desenvolvimento, sem credencial embutida. Documente a autenticação manual e a verificação do sandbox sem desativá-lo. Não imponha o Codex como dependência da aplicação. Preserve o volume do banco e adie o rebuild da sessão atual. Informe separadamente qualquer validação que exija um novo Codespace.

Confira README.md, pyproject.toml, .python-version, uv.lock, .env.exemplo, .gitignore e CI. Verifique se as 18 verificações anteriormente relatadas ainda existem ou foram substituídas por cobertura equivalente. A quantidade de testes pode crescer.

## Task #02 • Perfis de conta e vínculos municipais

- **Branch** `rua-02-perfis-municipais`
- **Base inicial do PR** `rua-01-base-django`
- **Título do PR** [RUA 02] Perfis de conta e vínculos municipais
- **Base** `rua-01-base-django`
- **Commit** `feat(contas): modelar perfis e vínculos municipais (#02)`
- Dependências • 01
- Módulo • contas
- Requisitos • RF001, RF002, RF003, RNF003, RNF006

**Objetivo** • Representar cidadão, administrador, prefeitura e secretaria sem contas individuais de servidores municipais.

### Implementação

Crie Cidadao, Administrador, Prefeitura e Secretaria com relação um para um com Usuario e chave compartilhada. Centralize a criação transacional da conta com exatamente um perfil. Aplique essa regra às contas de negócio.

Registre município e UF como par único em Prefeitura. Vincule a residência de Cidadao e a lotação de Secretaria a uma prefeitura. Separe o perfil Administrador das permissões técnicas do Django.

Prepare dados de teste e o comando carregar_demonstracao, exclusivo de desenvolvimento. Crie duas prefeituras, duas secretarias na primeira, uma na segunda, moradores e um administrador. Leia senhas de teste do ambiente.

Use OneToOneField com primary_key=True em usuario_id. Proteja os vínculos de residência e lotação. Valide município com até 120 caracteres e UF em duas letras maiúsculas. Normalize espaços antes da comparação.

Faça os caminhos de criação passarem por um serviço comum. Trave a linha de Usuario ao associar um perfil a uma conta existente. Diferencie contas técnicas sem perfil. Mantenha uma conta por órgão.

### Comando de desenvolvimento

    uv run --locked python manage.py carregar_demonstracao
    Não exponha rotas públicas de escrita nesta entrega.

### Testes de aceitação

Rodar a carga duas vezes mantém as quantidades. Um cidadão sem prefeitura, uma secretaria sem prefeitura e uma conta com dois perfis são recusados.

Uma falha ao criar o perfil desfaz a conta. Duas cidades com o mesmo nome e UFs distintas podem coexistir. Duplicar município e UF falha.

Use dados fictícios em Aparecida de Goiânia e Goiânia, com dois moradores na primeira e um na segunda. Confira que a carga falha de forma segura fora do desenvolvimento.

## Task #03 • Autenticação e encerramento de sessão

- **Branch** `rua-03-autenticacao-local`
- **Base inicial do PR** `rua-02-perfis-municipais`
- **Título do PR** [RUA 03] Autenticação e encerramento de sessão
- **Base** `rua-02-perfis-municipais`
- **Commit** `feat(contas): autenticar contas e encerrar sessões (#03)`
- Dependências • 02
- Módulo • contas
- Requisitos • RF001, RNF001, RNF006

**Objetivo** • Permitir que o aplicativo entre com e-mail e senha e reconheça o perfil conectado.

### Implementação

Implemente entrada, renovação e saída para o cliente móvel. Documente a duração das credenciais e o comportamento de uma sessão encerrada.

Retorne os dados essenciais da conta, o perfil e o vínculo municipal quando aplicável. Verifique a situação atual da conta no servidor. Não confie no município que venha em uma requisição ou em credenciais antigas.

Padronize respostas de erro em pt-BR. Aplique limite de tentativas de entrada e evite mensagens que revelem se um e-mail existe.

Para o MVP, adote JWT se houver biblioteca mantida compatível com o projeto. Verifique o suporte antes de fixar a versão no uv.lock. Configure validade por ambiente, rotação e revogação da renovação usada. Não implemente criptografia própria.

Use o gerenciador de Usuario para normalizar o e-mail. Leia perfil e is_active do banco. Contas técnicas sem perfil não recebem acesso ao domínio. Oculte segredos nos logs e documente o cabeçalho Authorization.

### Contrato da API   /api/v1/

    POST /autenticacao/entrar/   •   POST /autenticacao/renovar/
    POST /autenticacao/sair/   •   GET /contas/eu/
    Entrada com email e senha. Retorne acesso e renovacao ao autenticar.

### Testes de aceitação

Os quatro perfis conseguem entrar. Conta desativada, senha incorreta e credencial expirada não permitem acesso. Nenhuma resposta inclui senha ou google_sub.

A saída invalida a renovação utilizada. O teste demonstra o comportamento do token de acesso já emitido até o vencimento. Sem credencial, a rota de perfil falha.

Simule a reutilização da renovação após a rotação e a desativação após o login. Verifique o limite de tentativas e a mensagem genérica para e-mail inexistente ou senha incorreta.

## Task #04 • Cadastro e residência do cidadão

- **Branch** `rua-04-cadastro-cidadao`
- **Base inicial do PR** `rua-03-autenticacao-local`
- **Título do PR** [RUA 04] Cadastro e residência do cidadão
- **Base** `rua-03-autenticacao-local`
- **Commit** `feat(contas): cadastrar cidadãos e atualizar residência (#04)`
- Dependências • 03
- Módulo • contas
- Requisitos • RF001, RN001

**Objetivo** • Permitir que uma pessoa escolha seu município e crie a própria conta pelo celular.

### Implementação

Disponibilize uma busca pública paginada de municípios ativos contendo apenas identificador, município e UF. Permita autocadastro exclusivo de cidadão com nome, e-mail, senha e prefeitura_id.

Crie usuário e perfil em uma só transação. Permita ao cidadão editar apenas o próprio nome e a residência. Rejeite campos como perfil, ativo, is_staff, google_sub e usuario_id.

Após a mudança, devolva o vínculo atualizado. Na task #07, estenda o teste para conferir a perda de acesso aos chamados da cidade anterior.

Adote residência autodeclarada como proposta inicial. Explique no README que ela não comprova endereço. Use serializers distintos para entrada e saída, valide a senha pelo Django e persista pelo serviço de contas. Não aceite CPF ou documentos por iniciativa própria.

### Contrato da API   /api/v1/

    GET /municipios/?busca=Goi   •   POST /cidadaos/   •   PATCH /contas/eu/
    Exemplo de alteração de residência com ID fictício
    {"prefeitura_id": 2}

### Testes de aceitação

Um cadastro válido retorna 201 e permite autenticação. E-mail repetido, município inativo ou inexistente e tentativa de definir perfil privilegiado falham sem registros parciais.

Após mudar de cidade, GET /contas/eu/ reflete o novo vínculo na mesma sessão. Outro cidadão não consegue editar esse perfil.

Busque pela grafia parcial do município. Confira que a lista pública não retorna dados da conta institucional. Teste e-mail com espaços e variação de caixa.

## Task #05 • Categorias e encaminhamento automático

- **Branch** `rua-05-encaminhamento`
- **Base inicial do PR** `rua-04-cadastro-cidadao`
- **Título do PR** [RUA 05] Categorias e encaminhamento automático
- **Base** `rua-04-cadastro-cidadao`
- **Commit** `feat(chamados): resolver secretaria por categoria e município (#05)`
- Dependências • 02 e 04
- Módulo • chamados
- Requisitos • RF003, RF004, RF005

**Objetivo** • Encontrar uma única secretaria de atendimento para a categoria e o município informados.

### Implementação

Crie Categoria e SecretariaCategoria. O catálogo é compartilhado e não contém secretaria_id. Garanta unicidade do par secretaria e categoria.

Concentre o encaminhamento em um serviço. Na proposta inicial, limite a uma secretaria por categoria em cada município. Serialize alterações concorrentes da configuração e valide o destino ativo também na abertura.

Estenda a carga de demonstração com Pavimentação nas duas cidades e uma segunda categoria na primeira. Publique as opções disponíveis para o perfil cidadão.

Use nome único de até 100 caracteres, descricao opcional e criado_em. Descreva os problemas incluídos, como “Buracos na pista”. Mantenha prefeitura e secretaria fora de Categoria. Em SecretariaCategoria, identifique o par por secretaria_id e categoria_id.

Trave a mesma linha da prefeitura com select_for_update() em transaction.atomic() em todas as escritas que mudam a cobertura. Revalide categoria e órgãos ativos sob o bloqueio. Não use first() para esconder ambiguidade.

### Contrato da API   /api/v1/

    GET /categorias/   •   resolver_secretaria(prefeitura_id, categoria_id)
    Liste apenas destinos do município atual. A configuração via API fica na task #12.

### Testes de aceitação

Pavimentação aponta para secretarias diferentes nas duas cidades. Uma secretaria pode atender várias categorias. Uma combinação sem destino ativo não aparece no formulário.

Dois cadastros simultâneos não deixam dois destinos para a mesma cidade e categoria. Uma configuração ambígua produz erro explícito, sem escolha arbitrária.

Use TransactionTestCase e conexões independentes para reproduzir duas atribuições concorrentes. Verifique também a execução repetida da carga de demonstração.

## Task #06 • Abertura de chamado por endereço

- **Branch** `rua-06-abertura-chamado`
- **Base inicial do PR** `rua-05-encaminhamento`
- **Título do PR** [RUA 06] Abertura de chamado por endereço
- **Base** `rua-05-encaminhamento`
- **Commit** `feat(chamados): abrir chamado por endereço (#06)`
- Dependências • 04 e 05
- Módulo • chamados
- Requisitos • RF005, RNF003

**Objetivo** • Permitir ao cidadão relatar um problema pelo celular, sem mapa, GPS ou foto obrigatórios.

### Implementação

Crie Chamado e Localizacao com vínculo exclusivo. Receba título, descrição, categoria, visibilidade e endereço. Aceite bairro, referência, CEP de oito dígitos e coordenadas opcionais em par válido.

Obtenha o autor da sessão, use a regra de município de abertura escolhida e resolva a secretaria no servidor. Grave data e estado EM_ANALISE. Não permita que o cliente imponha autor, secretaria ou estado.

Salve localização e chamado dentro de transaction.atomic(). Retorne id, status e secretaria_id. A API deve aceitar fotos em outra requisição a partir da task #09.

Adote provisoriamente a residência como município de abertura e isole essa decisão em uma função. A RN001 trata da leitura. Derive a prefeitura pela secretaria, sem prefeitura_id em Chamado. Use OneToOneField para localizacao e proteja o histórico.

Limite título a 160, endereço e referência a 255 e bairro a 100 caracteres. Armazene CEP como texto. Use DecimalField(9, 6) para latitude de -90 a 90 e longitude de -180 a 180. Valide o par no serializer e no banco.

### Contrato da API   /api/v1/

    POST /chamados/   •   201 Created   •   Substitua o ID pelo da categoria local.
    {"titulo":"Buraco na pista","descricao":"Após a faixa de pedestres",
     "categoria_id":3,"publico":true,"localizacao":{"endereco":"Rua A, 120"}}

### Testes de aceitação

Um chamado sem coordenadas e sem imagem é criado na secretaria esperada. CEP com zero inicial é preservado. Coordenada isolada, endereço vazio e destino ausente são recusados.

Uma falha de encaminhamento não deixa localização órfã. Trocar a secretaria da categoria afeta apenas novos chamados.

Teste adulteração de status, cidadao_id e secretaria_id. Interrompa a gravação após inserir o endereço e confirme o rollback. Verifique que a categoria existe e atende a cidade.

## Task #07 • Consulta e isolamento por município

- **Branch** `rua-07-consulta-chamados`
- **Base inicial do PR** `rua-06-abertura-chamado`
- **Título do PR** [RUA 07] Consulta e isolamento por município
- **Base** `rua-06-abertura-chamado`
- **Commit** `feat(chamados): restringir consultas ao escopo municipal (#07)`
- Dependências • 06
- Módulo • chamados
- Requisitos • RF006, RF009, RN001, RNF001, RNF006

**Objetivo** • Exibir somente os chamados que o perfil autenticado pode consultar na lista e no detalhe.

### Implementação

Crie uma consulta reutilizável, como visiveis_para(usuario). Aplique a RN001 com a expressão município atual igual ao da secretaria E (público OU autoria própria). Busque a residência no banco a cada requisição.

Permita à prefeitura consultar todos os chamados locais e à secretaria somente os atribuídos a ela. Use a consulta também na busca por identificador e nos módulos futuros. Não libere leitura geral ao administrador apenas por ele consultar indicadores.

Pagine com ordem estável e permita filtros de autoria, categoria, secretaria, período e status. Calcule totais após limitar o acesso. Retorne um resumo leve na lista e a localização no detalhe, sem credenciais ou dados pessoais do autor.

Use Q com parênteses explícitos para a condição de autoria. Aplique o escopo no get_queryset() e use get_object_or_404 sobre ele. Evite consultas por item com select_related. Ordene por criado_em e id decrescentes.

### Contrato da API   /api/v1/

    GET /chamados/   •   GET /chamados/{id}/
    GET /chamados/?meus=true&status=EM_ANALISE
    Os filtros devem restringir o conjunto já autorizado.

### Testes de aceitação

Cubra a matriz de acesso descrita acima. Alterar filtros, página ou identificador não revela registros nem totais externos. O detalhe fora do escopo retorna 404.

Depois de trocar de residência, o cidadão perde acesso até aos próprios chamados antigos. Os registros permanecem no município original. A secretaria vizinha não vê a fila de outra equipe.

Crie um chamado público e um privado de Ana em Aparecida. Ana vê dois, outro morador local vê um e um morador de Goiânia vê zero. Prefeitura local vê dois. Secretaria responsável vê dois e outra da mesma cidade vê zero. Teste também acesso anônimo.

## Task #08 • Etapas e status do atendimento

- **Branch** `rua-08-atendimento`
- **Base inicial do PR** `rua-07-consulta-chamados`
- **Título do PR** [RUA 08] Etapas e status do atendimento
- **Base** `rua-07-consulta-chamados`
- **Commit** `feat(chamados): registrar etapas e controlar o atendimento (#08)`
- Dependências • 07
- Módulo • chamados
- Requisitos • RF007, RF009, RN001

**Objetivo** • Completar o primeiro fluxo de atendimento, desde a abertura até o encerramento.

RN001 • Para um cidadão, exija (mesmo município da secretaria) E (chamado público OU de autoria própria). Use a residência atual, inclusive para o autor.

### Implementação

Crie Etapa com chamado, autor institucional, descrição e data. Exiba a linha do tempo ordenada aos usuários autorizados. Uma etapa não precisa alterar o status.

Autorize a prefeitura local e a secretaria responsável a registrar etapas e alterar o status. Valide no servidor a transição a partir do estado efetivo do chamado.

Adicione teste integrado do fluxo completo com duas cidades. Documente a sequência de chamadas usando os dados fictícios do comando de demonstração.

Comece em EM_ANALISE, passe para ABERTO e encerre em FECHADO. Trate essa sequência como proposta inicial. Mantenha o status só em Chamado, sem coluna em Etapa nem tabela de histórico. Trave o chamado antes de validar e gravar. Para transição em conflito, devolva 409 com mensagem em pt-BR.

Leia o autor institucional da sessão. Exija descrição após remover espaços. Ordene as etapas por criado_em e id. Reutilize a política de leitura da task #07 em cada acesso.

### Contrato da API   /api/v1/

    GET e POST /chamados/{id}/etapas/   •   PATCH /chamados/{id}/status/
    Envie {"status":"ABERTO"} e depois {"descricao":"Vistoria realizada"} na rota de etapas.
    Encerre com {"status":"FECHADO"} na rota de status.

### Testes de aceitação

A equipe registra uma vistoria, passa de EM_ANALISE para ABERTO e depois FECHADO. O autor acompanha a mudança e outro morador só vê o chamado se ele for público.

Cidadão, secretaria não responsável e prefeitura de outro município não alteram o atendimento. Transição inválida não muda o registro. Acesso direto a uma etapa respeita a RN001.

Abra “Buraco na pista” em Aparecida e confirme 404 para um morador de Goiânia. Após o encerramento, mude o autor para Goiânia. A prefeitura de origem continua vendo o chamado e o antigo morador perde acesso.

## Task #09 • Envio e consulta de imagens

- **Branch** `rua-09-fotos`
- **Base inicial do PR** `rua-08-atendimento`
- **Título do PR** [RUA 09] Envio e consulta de imagens
- **Base** `rua-08-atendimento`
- **Commit** `feat(anexos): proteger envio e leitura de imagens (#09)`
- Dependências • 08
- Módulo • anexos
- Requisitos • RF005, RF006, RF007, RN001

**Objetivo** • Anexar várias imagens ao registro inicial e às etapas sem tornar o armazenamento publicamente acessível.

RN001 • Para um cidadão, exija (mesmo município da secretaria) E (chamado público OU de autoria própria). Use a residência atual, inclusive para o autor.

### Implementação

Crie Imagem com chave privada no campo url, legenda opcional e referência a chamado ou etapa. Exija exatamente uma origem no banco. O vínculo com comentário só entra com o respectivo modelo, se aprovado.

Receba upload multipart separado da criação. Valide conteúdo decodificável, formato, quantidade e tamanho. Permita foto de abertura ao autor autorizado e foto de atendimento à equipe autorizada.

Derive o chamado pela origem ao servir o arquivo. Valide o acesso a cada leitura, trate falhas de armazenamento e permita novo envio sem recriar o chamado.

Use o armazenamento privado do Django e Pillow compatível com o projeto. Gere chaves aleatórias, verifique os bytes e as dimensões, descarte metadados de localização ao recodificar. Proponha limites configuráveis e documente formatos, bytes, pixels e quantidade.

Imponha uma CheckConstraint exclusiva entre chamado_id e etapa_id. Derive a origem da rota. Proteja a contagem contra envios simultâneos e remova o arquivo gravado se a persistência falhar. Não exponha a chave interna na API.

### Contrato da API   /api/v1/

    POST /chamados/{id}/imagens/   •   POST /etapas/{id}/imagens/
    GET /imagens/{id}/   •   Um arquivo por POST multipart/form-data.
    Use arquivo e legenda opcional de até 255 caracteres. Retorne 201 e um ID.

### Testes de aceitação

Testar duas fotos na abertura, uma foto em etapa, arquivo inválido e origens simultâneas ou ausentes. Um upload malsucedido não apaga o chamado nem deixa um registro de imagem inválido.

Um link de foto copiado para outro município não entrega o arquivo. O antigo morador também perde acesso após mudar de residência.

Forje o MIME e envie uma foto grande demais. Simule falha do armazenamento, falha do banco e nova tentativa. Garanta que uma etapa de outra secretaria não recebe anexos.

## Task #10 • Prefeituras e primeiro administrador

- **Branch** `rua-10-prefeituras`
- **Base inicial do PR** `rua-09-fotos`
- **Título do PR** [RUA 10] Prefeituras e primeiro administrador
- **Base** `rua-09-fotos`
- **Commit** `feat(contas): gerenciar prefeituras e provisionar administrador (#10)`
- Dependências • 03 e 04
- Módulo • contas
- Requisitos • RF002, RNF002, RNF006

**Objetivo** • Habilitar novos municípios sem depender da carga de demonstração.

### Implementação

Crie um comando local para provisionar o primeiro administrador com senha solicitada de forma protegida. Restrinja a gestão de prefeituras ao administrador da plataforma.

Crie conta institucional e prefeitura juntas. Edite dados de identificação sem transferir o histórico a outro município. Permita ativação e desativação sem exclusão física.

Aplique o estado da prefeitura ao acesso institucional, à lista de municípios de cadastro e ao encaminhamento de novos chamados. Preserve vínculos e registros antigos.

Reutilize a criação transacional da task #02 e os validadores do Django. Prefira getpass no comando e impeça elevação silenciosa de contas existentes. A execução repetida não deve redefinir credenciais. Evite dados sensíveis em argumentos ou logs.

Torne município e UF imutáveis na edição comum. Bloqueie o acesso institucional de órgãos subordinados à prefeitura inativa, inclusive para sessões existentes. Mantenha os cidadãos vinculados e o histórico consultável conforme a RN001.

### Contrato da API   /api/v1/

    uv run --locked python manage.py criar_administrador
    GET e POST /prefeituras/   •   GET e PATCH /prefeituras/{id}/
    Para desativar, envie {"ativo":false}. Não implemente DELETE.

### Testes de aceitação

O administrador cadastra duas cidades, desativa uma e a reativa. O par município e UF é único. A outra prefeitura continua funcionando.

Uma prefeitura inativa não aceita novos cadastros ou encaminhamentos. A desativação preserva registros. Os demais perfis não gerenciam prefeituras.

Verifique que uma conta com is_staff sem perfil Administrador não ganha acesso. Teste a criação do primeiro administrador com entrada simulada e a ausência de senha na saída.

## Task #11 • Gestão municipal de secretarias

- **Branch** `rua-11-secretarias`
- **Base inicial do PR** `rua-10-prefeituras`
- **Título do PR** [RUA 11] Gestão municipal de secretarias
- **Base** `rua-10-prefeituras`
- **Commit** `feat(contas): gerenciar secretarias por prefeitura (#11)`
- Dependências • 10
- Módulo • contas
- Requisitos • RF003, RNF006

**Objetivo** • Permitir que a prefeitura organize suas equipes com uma conta institucional por secretaria.

### Implementação

Crie, consulte, edite, ative e desative secretarias. Permita ao administrador escolher a prefeitura. Para o perfil prefeitura, obtenha o município da conta conectada.

Impeça transferência de uma secretaria para outro município por alteração de identificador. Exiba apenas dados institucionais necessários na resposta.

Ao desativar uma secretaria, bloqueie novos encaminhamentos a ela e mantenha a consulta histórica pela prefeitura. Informe se existem categorias sem cobertura.

Compartilhe o serviço transacional de perfis da task #02. Relacione a secretaria com a prefeitura pelo perfil, sem conta por funcionário. Rejeite prefeitura_id conflitante no corpo. Ao mudar a cobertura, aplique o bloqueio da task #05 e valide a reativação.

Reaproveite a política de órgão ativo no login e nas requisições da sessão atual. Preserve os chamados atribuídos, mesmo quando uma nova secretaria assumir a categoria.

### Contrato da API   /api/v1/

    GET e POST /secretarias/   •   GET e PATCH /secretarias/{id}/
    Exemplo de resposta parcial após desativação
    {"ativo":false,"categorias_sem_cobertura":["Pavimentação"]}

### Testes de aceitação

Uma prefeitura cria duas secretarias e não consegue editar outra cidade por link direto. Uma secretaria inativa não recebe novos chamados.

Uma falha ao criar a conta não deixa secretaria incompleta. O administrador pode gerenciar municípios diferentes sem violar a associação original.

Teste a desativação com um chamado anterior e uma categoria em uso. A API informa a lacuna, mantém o histórico e bloqueia uma nova abertura até existir cobertura válida.

## Task #12 • Catálogo e responsáveis por categoria

- **Branch** `rua-12-gestao-categorias`
- **Base inicial do PR** `rua-11-secretarias`
- **Título do PR** [RUA 12] Catálogo e responsáveis por categoria
- **Base** `rua-11-secretarias`
- **Commit** `feat(chamados): configurar catálogo e cobertura municipal (#12)`
- Dependências • 05 e 11
- Módulo • chamados
- Requisitos • RF003, RF004

**Objetivo** • Disponibilizar pela API a configuração que, até aqui, dependia de dados de demonstração.

### Implementação

Implemente criação e edição do catálogo global com nome único e descrição dos problemas incluídos. Aplique a política de edição definida para o RF004.

Permita à prefeitura configurar associações locais e ao administrador escolher o município. Reutilize o serviço da task #05 para trocar responsáveis na mesma transação.

Documente como localizar e corrigir uma categoria sem destino ativo. Preserve o destino original dos chamados existentes e a consulta de categorias do cidadão.

Há uma decisão em aberto no RF004. Como proposta conservadora, reserve as alterações do catálogo global ao Administrador. A prefeitura configura o atendimento local. Documente em PROGRESSO.md a diferença em relação à edição de categorias pela prefeitura prevista no requisito.

Valide o vínculo do novo responsável com a cidade, bloqueie a prefeitura e trate PUT idêntico como operação sem alteração. Se a substituição falhar, preserve o vínculo anterior.

### Contrato da API   /api/v1/

    POST /categorias/   •   PATCH /categorias/{id}/
    GET, PUT e DELETE /prefeituras/{id}/categorias/{categoria_id}/responsavel/
    O PUT recebe {"secretaria_id":7}. DELETE remove apenas a associação.

### Testes de aceitação

Vincular Pavimentação em duas cidades não duplica a categoria. Repetir a mesma atribuição não cria outro vínculo. Outra prefeitura não consegue alterar a configuração.

Trocar a secretaria muda o destino do próximo chamado sem mover registros anteriores. Remover o vínculo impede novo encaminhamento até surgir outro responsável.

Recuse secretaria de outro município ou inativa. Force falha após remover o vínculo anterior e confira o rollback. Teste também uma prefeitura tentando renomear o catálogo global.

## Task #13 • Login com Google

- **Branch** `rua-13-login-google`
- **Base inicial do PR** `rua-12-gestao-categorias`
- **Título do PR** [RUA 13] Login com Google
- **Base** `rua-12-gestao-categorias`
- **Commit** `feat(contas): autenticar cidadãos com Google (#13)`
- Dependências • 03 e 04
- Módulo • contas
- Requisitos • RF001, RNF001, RN001

**Objetivo** • Oferecer ao cidadão uma alternativa ao login por senha, com as mesmas regras de residência.

### Implementação

Valide no servidor a assinatura, o emissor, a audiência e a validade do token de identidade do Google. Mantenha identificadores dos clientes autorizados na configuração.

Use google_sub como identificador único. Para a primeira entrada, exija município válido antes de criar o cidadão. Permita conta sem senha local. Não associe automaticamente contas existentes apenas por coincidência de e-mail.

Emita as mesmas credenciais da autenticação local e reutilize o serviço de cadastro. Use respostas simuladas do provedor nos testes, sem credenciais reais na integração contínua.

Prefira a biblioteca oficial google-auth, compatível com o ambiente. Use o sub verificado, preserve maiúsculas e minúsculas e exija e-mail verificado para criar a conta. Não aceite identidade enviada em campos soltos ou um access token no lugar do ID token.

Use set_unusable_password() no cadastro exclusivo pelo Google. Trate concorrência pela unicidade de google_sub e e-mail. Restrinja essa entrada a cidadãos e não crie uma tabela de identidades externas. Não registre tokens nos logs.

### Contrato da API   /api/v1/

    POST /autenticacao/google/   •   Entrada inicial
    {"token_identidade":"<ID_TOKEN>","prefeitura_id":2}
    Nas próximas entradas, somente token_identidade é necessário.

### Testes de aceitação

Uma segunda entrada com o mesmo identificador utiliza a conta original e não troca a residência. Cadastro incompleto não concede acesso a chamados.

Token expirado, audiência inválida, duplicidade indevida, colisão com conta institucional e conta desativada são recusados.

Simule assinatura inválida, emissor incorreto, e-mail sem verificação e colisão de e-mail com senha local. Nenhum erro deve criar conta incompleta nem vincular uma identidade existente.

## Task #14 • Indicadores municipais

- **Branch** `rua-14-indicadores-municipais`
- **Base inicial do PR** `rua-13-login-google`
- **Título do PR** [RUA 14] Indicadores municipais
- **Base** `rua-13-login-google`
- **Commit** `feat(chamados): calcular indicadores municipais (#14)`
- Dependências • 07 e 10
- Módulo • chamados
- Requisitos • RF010

**Objetivo** • Alimentar o painel da prefeitura sem expor registros individuais de outros municípios.

RN001 • Para um cidadão, exija (mesmo município da secretaria) E (chamado público OU de autoria própria). Use a residência atual, inclusive para o autor.

### Implementação

Calcule total e distribuição por período, categoria e bairro usando as consultas municipais. Agrupe endereços sem bairro em “Não informado”.

Defina datas inicial e final, referência de fuso e critério de inclusão das datas. Valide intervalos e devolva zero quando não houver dados.

Use a prefeitura da sessão. Crie funções de agregação reutilizáveis pelo painel geral na task #17, sem duplicar consultas em outro módulo.

Use criado_em e datas locais de America/Sao_Paulo. Inclua os dois dias com intervalo de meia-noite inicial até o início exclusivo do dia seguinte ao fim. Valide datas no serializer. Agrupe por dia local, categoria e bairro com o ORM.

Inclua chamados públicos e restritos da prefeitura autenticada. Não aceite prefeitura_id na consulta. Retorne totais e agrupamentos sem título, endereço, nome ou identificadores pessoais. Evite carregar objetos individuais para somar em Python.

### Contrato da API   /api/v1/

    GET /indicadores/municipio/?inicio=2026-12-01&fim=2026-12-31
    Retorne total, por_dia, por_categoria e por_bairro. Responda 400 para intervalo inválido.

### Testes de aceitação

Com duas cidades e três categorias, conferir os totais manualmente com dados conhecidos. A soma por bairro inclui chamados sem bairro e coincide com o total.

O painel não aceita troca de município por parâmetro. Testar período sem ocorrências, datas invertidas e registros nos limites do intervalo.

Crie quatro chamados em Aparecida, um deles sem bairro, e dois em Goiânia. Espere total quatro na primeira cidade e um na faixa “Não informado”. Confira as três somas e o limite de meia-noite local.

## Task #15 • Comentários em chamados públicos

- **Branch** `rua-15-comentarios`
- **Base inicial do PR** `rua-14-indicadores-municipais`
- **Título do PR** [RUA 15] Comentários em chamados públicos
- **Base** `rua-14-indicadores-municipais`
- **Commit** `feat(chamados): permitir comentários em chamados públicos (#15)`
- Dependências • 07 e 09
- Módulo • chamados
- Requisitos • RF008, RN001

**Objetivo** • Permitir que moradores complementem informações de um chamado público do próprio município.

RN001 • Para um cidadão, exija (mesmo município da secretaria) E (chamado público OU de autoria própria). Use a residência atual, inclusive para o autor.

### Implementação

Crie Comentario com texto, data e autor obtido da sessão. Valide visibilidade pública e residência, inclusive para o autor do chamado.

Liste comentários em ordem estável e paginada. Não exponha e-mail ou residência de quem comentou. Reutilize a consulta de visibilidade antes de listar ou contar.

Comece com texto. Fotos em comentários são uma extensão pendente. Deixe comentario_id fora desta migração. Documente que a extensão exigirá ampliar a restrição de origem única em Imagem e os testes de acesso da task #09.

Use chamado_id, cidadao_id, texto e criado_em. Obtenha o chamado da rota e o cidadão da sessão. Rejeite tentativa de injetar autoria ou imagem. Defina leitura para quem já pode consultar o chamado público e escrita exclusiva de cidadão autorizado.

Processe a lista em ordem de criado_em e id. Carregue só o necessário do autor e use um serializer de resposta enxuto. Evite incluir a lista inteira na página de chamados.

### Contrato da API   /api/v1/

    GET e POST /chamados/{id}/comentarios/   •   201 na criação
    {"texto":"O buraco aumentou depois da chuva de ontem."}

### Testes de aceitação

Um morador comenta em chamado público local. Texto vazio, autor forjado e tentativa em chamado restrito ou externo são recusados.

Após mudar de município, o cidadão não consulta os comentários antigos nem por link direto. A prefeitura de outra cidade também não obtém esse conteúdo.

Confirme que dois moradores locais podem comentar e ler na ordem esperada. Teste empate de datas, paginação, sessão anônima e tentativa de escrita por secretaria. Confira que o autor de chamado privado também não pode comentá-lo.

## Task #16 • Auditoria com gatilhos no PostgreSQL

- **Branch** `rua-16-auditoria`
- **Base inicial do PR** `rua-15-comentarios`
- **Título do PR** [RUA 16] Auditoria com gatilhos no PostgreSQL
- **Base** `rua-15-comentarios`
- **Commit** `feat(auditoria): registrar operações com gatilhos no PostgreSQL (#16)`
- Dependências • 01 a 15
- Módulo • auditoria
- Requisitos • RNF002, RNF003

**Objetivo** • Saber qual conta alterou qual registro e quando, inclusive em operações institucionais.

### Modelo de auditoria

Crie o app auditoria e a tabela auditoria com id, usuario_id, acao de até 6 caracteres, entidade_tipo de até 60, entidade_id textual e ocorreu_em com fuso. Valide no banco as ações INSERT, UPDATE e DELETE. Proteja o vínculo com o usuário e prefira desativação de contas.

Não adicione detalhes, valores anteriores, conteúdo das linhas, senhas, tokens ou imagens. O frontend poderá montar uma descrição a partir dos campos registrados. Uma operação UPDATE não informa o campo que mudou. Não crie endpoints de escrita nem uma tabela de histórico de status.

### Gatilhos e tabelas cobertas

Inspecione os nomes físicos e as chaves nas migrações. Crie uma função de gatilho compartilhada em PL/pgSQL e um gatilho AFTER INSERT OR UPDATE OR DELETE FOR EACH ROW em cada tabela de negócio já existente. Use TG_OP e TG_TABLE_NAME. Leia OLD no DELETE e NEW nas demais operações.

Inclua Usuario, Cidadao, Administrador, Prefeitura, Secretaria, Categoria, SecretariaCategoria, Localizacao, Chamado, Etapa, Comentario e Imagem. Confira as 12 tabelas por introspecção. Exclua a própria auditoria e tabelas técnicas de sessões, permissões, tokens e migrações.

Defina uma representação estável para id simples, usuario_id nos perfis e o par secretaria_id e categoria_id nessa ordem. Passe os nomes das colunas de chave como argumentos do gatilho, se útil. Registre apenas a chave lógica, inclusive quando existir chave técnica.

### Migração reversível

Crie primeiro o modelo e depois a migração que instala a função e os gatilhos. Declare dependências das migrações mais recentes de contas, chamados e anexos. Use RunSQL com reversão explícita ou equivalente. Qualifique identificadores com segurança e remova os gatilhos antes da função ao reverter.

A gravação do evento deve ocorrer na mesma transação da mudança. Evite dupla gravação por signals ou serviços. Não invente eventos retroativos. Deixe explícito que o histórico começa quando os gatilhos entram em vigor.

### Autoria na conexão do banco

Implemente um contexto de escrita que abra transaction.atomic() e configure o ID validado após a autenticação do DRF e antes do primeiro SQL de negócio. Use a conexão da escrita e passe o ID como parâmetro.

SELECT set_config('rua.usuario_id', %s, true)

No gatilho, consulte current_setting('rua.usuario_id', true). Trate ausência e valor vazio de forma segura. Recuse escritas de negócio sem autor válido. Nunca use o corpo da requisição, cabeçalhos do cliente ou o usuário técnico do PostgreSQL como autor.

O valor local dura até o fim da transação externa. Evite alternar autores numa transação. Se houver contextos aninhados, previna a troca indevida e teste a restauração. Cubra serviços, comandos, cargas e eventuais escritas do admin Django.

### Fluxos em que o usuário ainda não existe

No autocadastro local ou Google, uma opção é reservar o próximo ID pela sequência real de Usuario na mesma conexão, definir o contexto e inserir a conta com esse ID. A referência ao autor deve ser válida ao gravar o evento. Nunca use MAX(id) + 1. Teste contas concorrentes.

Aplique uma estratégia explícita ao primeiro administrador criado pelo comando local. Na carga, crie o administrador primeiro e atribua a ele as demais operações. Diferencie criação pelo próprio titular de criação feita por outra conta. Documente o autor das rotinas internas.

### Testes de aceitação

Teste no PostgreSQL as três ações e uma ação inválida. Desative uma prefeitura como administrador e confirme autor e alvo distintos. Valide as chaves dos perfis e do vínculo de categoria. Uma atualização em lote de três linhas gera três eventos.

Force rollback e confirme zero eventos persistidos. Reutilize a conexão para dois autores e para uma operação sem contexto. Confira ausência de vazamento de identidade. Teste cadastro local, Google, comando inicial, dados de demonstração e ações institucionais.

Em banco descartável, migre a partir da task #15, verifique a cobertura, reverta e reaplique. Documente como adicionar Acompanhamento na #18 e Notificacao na #19. Atualize fábricas de testes afetadas sem desligar os gatilhos.

## Task #17 • Indicadores gerais da plataforma

- **Branch** `rua-17-indicadores-gerais`
- **Base inicial do PR** `rua-16-auditoria`
- **Título do PR** [RUA 17] Indicadores gerais da plataforma
- **Base** `rua-16-auditoria`
- **Commit** `feat(chamados): consolidar indicadores da plataforma (#17)`
- Dependências • 14 e 16
- Módulo • chamados e contas
- Requisitos • RF011, RNF006

**Objetivo** • Permitir ao administrador acompanhar a utilização do RUA por município.

### Implementação

Calcule total de prefeituras cadastradas, total de chamados e distribuição por município. Inclua cidades sem chamados e indique o estado ativo de cada prefeitura.

Ofereça o detalhamento agregado de cada cidade reutilizando o cálculo da task #14. Adote o mesmo critério de período e mantenha as respostas sem dados pessoais.

Restrinja as rotas ao administrador da plataforma. Separe o acesso a indicadores globais da permissão de consultar conteúdo individual.

Parta de Prefeitura e anote as contagens com agregação filtrada. Mantenha as cidades sem movimento, inclusive quando houver filtro de datas. Defina o total de prefeituras como o cadastro completo e aplique o período às ocorrências.

Evite uma consulta extra por cidade. Ordene por UF, município e identificador. Separe o total geral da página atual. Não amplie a consulta de chamados individuais para o Administrador.

### Contrato da API   /api/v1/

    GET /indicadores/plataforma/   •   GET /indicadores/municipios/{id}/
    Use inicio e fim como na task #14. Os resultados trazem somente agregados.

### Testes de aceitação

Para o mesmo período, a soma municipal coincide com o total geral. O detalhamento de uma cidade corresponde aos indicadores do respectivo painel municipal.

Cidadãos, prefeituras e secretarias não obtêm indicadores gerais por link direto. Cidade sem chamados aparece com total zero.

Use três municípios com 4, 2 e 0 chamados no período. Espere três prefeituras e seis chamados. Desative uma cidade e confira que ela continua identificada e contabilizada. Compare a quantidade de consultas com poucas e muitas cidades.

## Task #18 • Acompanhamento de chamados

- **Branch** `rua-18-acompanhamento`
- **Base inicial do PR** `rua-17-indicadores-gerais`
- **Título do PR** [RUA 18] Acompanhamento de chamados
- **Base** `rua-17-indicadores-gerais`
- **Commit** `feat(chamados): ativar e desativar acompanhamento (#18)`
- Dependências • 07 e 16
- Módulo • chamados
- Requisitos • RF006, RF013, RN001

**Objetivo** • Registrar quais chamados públicos o cidadão deseja acompanhar, sem alterar a autoria.

RN001 • Para um cidadão, exija (mesmo município da secretaria) E (chamado público OU de autoria própria). Use a residência atual, inclusive para o autor.

### Implementação

Crie Acompanhamento com chave única formada por cidadão e chamado e o campo ativo. Obtenha o cidadão pela sessão e valide a RN001 antes de criar ou reativar.

Use a mesma linha para ativar, desativar e voltar a seguir. Ofereça o filtro de acompanhamentos ativos sobre a consulta de visibilidade da task #07.

Mantenha a consulta de chamados próprios independente da inscrição. O autor não precisa seguir o próprio registro para receber atualizações.

Aplique unicidade no PostgreSQL. Bloqueie o chamado antes de mudar o vínculo. Em um PUT já ativo ou DELETE já inativo, evite gravar novamente. Mantenha somente cidadao_id, chamado_id e ativo, sem criado_em.

Inclua o gatilho da task #16 em migração reversível. Registre a chave composta em ordem fixa, o autor autenticado e o tipo de operação física. Desativar produz UPDATE. Não envie notificações nesta task.

### Contrato da API   /api/v1/

    PUT e DELETE /chamados/{id}/acompanhamento/   •   Resposta 204
    GET /chamados/?acompanhados=true   •   Retorne a lista paginada.

### Testes de aceitação

Repetir a operação não duplica o vínculo. Deixar de seguir grava ativo igual a falso. Reativar preserva a chave original.

Chamados privados ou de outra cidade não podem receber novos seguidores. A lista oculta registros inacessíveis mesmo quando o vínculo antigo permanece ativo.

Simule dois PUT simultâneos, uma desativação e uma reativação. Espere uma linha, um INSERT e dois UPDATE de acompanhamento. Teste que o filtro meus=true continua refletindo apenas autoria.

## Task #19 • Notificações para autores e seguidores

- **Branch** `rua-19-notificacoes`
- **Base inicial do PR** `rua-18-acompanhamento`
- **Título do PR** [RUA 19] Notificações para autores e seguidores
- **Base** `rua-18-acompanhamento`
- **Commit** `feat(notificacoes): avisar autores e seguidores autorizados (#19)`
- Dependências • 08 e 18
- Módulo • notificacoes
- Requisitos • RF013, RN001

**Objetivo** • Avisar o cidadão quando houver uma mudança relevante sem exigir que ele consulte a lista de chamados.

RN001 • Para um cidadão, exija (mesmo município da secretaria) E (chamado público OU de autoria própria). Use a residência atual, inclusive para o autor.

### Implementação

Crie Notificacao com destinatario_id, chamado_id, mensagem, lida e criado_em. Na publicação de etapa ou mudança de status, reúna autor e seguidores ativos sem duplicação. Exclua perfis institucionais.

Revalide a RN001 ao gerar, listar, abrir e enviar avisos. Ofereça marcação como lida exclusivamente ao destinatário.

Como primeiro canal externo, adote como proposta o e-mail após confirmação da transação, com mensagem mínima e link autenticado. Use caixa de saída de teste. Uma falha do canal não deve desfazer o atendimento. Deixe push para a decisão sobre o cliente móvel.

Crie os avisos internos na transação do atendimento. Use transaction.on_commit() para o envio externo, configurável e desligado por padrão. No envio, recarregue o aviso e confira acesso, situação da conta e autoria ou vínculo ativo. Trate falhas sem registrar conteúdo sensível.

Adicione a migração reversível com o gatilho da task #16. No INSERT preserve como autor da operação a conta que publicou o evento. Na leitura marcada pelo cidadão, registre o próprio destinatário. Evite UPDATE repetido.

### Contrato da API   /api/v1/

    GET /notificacoes/   •   PATCH /notificacoes/{id}/ com {"lida":true}
    Liste da mais recente para a mais antiga, com paginação. Inicie lida em false.

### Testes de aceitação

Autor que também segue recebe apenas um aviso por evento. Ex-seguidor sem autoria, moradores de outra cidade, prefeitura e secretaria não recebem o aviso.

Uma transação revertida não envia e-mail. Mudança de residência bloqueia avisos antigos e pendentes da cidade anterior. Um cidadão não lê nem marca avisos alheios.

Use caixa de e-mail em memória e execute os callbacks nos testes. Simule falha de envio, destinatário que muda de município antes do envio e tentativa de atualizar mensagem ou destinatario_id.

## Task #20 • Pontos para o mapa da cidade

- **Branch** `rua-20-pontos-mapa`
- **Base inicial do PR** `rua-19-notificacoes`
- **Título do PR** [RUA 20] Pontos para o mapa da cidade
- **Base** `rua-19-notificacoes`
- **Commit** `feat(chamados): fornecer pontos autorizados para o mapa (#20)`
- Dependências • 07
- Módulo • chamados
- Requisitos • RF012, RN001

**Objetivo** • Entregar somente os dados de que o cliente precisa para desenhar o mapa desejável.

RN001 • Para um cidadão, exija (mesmo município da secretaria) E (chamado público OU de autoria própria). Use a residência atual, inclusive para o autor.

### Implementação

Reutilize a consulta de chamados visíveis da task #07. Selecione apenas registros com latitude e longitude válidas. Mantenha a abertura por endereço sem GPS ou mapa obrigatório.

Retorne identificador, coordenadas, categoria e status. Aplique paginação ou limite por área visível e valide os limites informados.

Documente a ordem das coordenadas e o acesso ao detalhe. A renderização do mapa pertence aos clientes móvel e web.

Separe os campos latitude e longitude para evitar inversão. Aceite a caixa completa com sul, oeste, norte e leste ou nenhum limite. Valide intervalos e ordenação, incluindo os pontos da borda. Recuse parâmetros parciais e valores inválidos com 400.

Declare a rota mapa antes de uma rota dinâmica que possa capturá-la. Use paginação com teto explícito e ordem estável. Evite dados de autor e endereço. Mantenha o banco atual, sem serviço de geocodificação ou dependência de mapas.

### Contrato da API   /api/v1/

    GET /chamados/mapa/?sul=-17&oeste=-50&norte=-16&leste=-49
    Aceite categoria como filtro opcional. Use o id retornado em GET /chamados/{id}/.

### Testes de aceitação

Um registro sem coordenadas aparece na lista normal e fica fora do mapa. Os pontos de outra cidade ou de chamado privado alheio não são entregues.

Modificar os limites da área não amplia o acesso. O link de cada ponto usa a mesma regra do detalhe, inclusive depois de uma mudança de residência.

Teste pontos dentro, fora e na borda, coordenadas iguais a zero e categoria inexistente. Um filtro de área cobrindo duas cidades preserva a RN001 também no total da paginação.
