# RUA — Registro Urbano Aberto

O backend do RUA oferece uma API para o registro de demandas urbanas. A primeira
etapa estabelece a identidade dos usuários e permite verificar a disponibilidade
da aplicação. O monólito modular usa Django REST Framework e PostgreSQL.

## Estrutura e versões

- `configuracao/` reúne as configurações, ASGI, WSGI, saúde e rotas. O prefixo
  `/api/v1/` está reservado. As views do DRF exigem autenticação por padrão.
- `contas/` contém o modelo de usuário, o gerenciador, testes e migrações.
- `.devcontainer/` e `compose.yaml` preparam o ambiente de desenvolvimento.
- `.github/workflows/qualidade.yml` valida cada PR em banco descartável.

Use CPython 3.14 convencional, uv 0.14.0 e PostgreSQL 18. O `uv.lock` fixa
Django 5.2.20 LTS, DRF 3.18.3, psycopg com binários 3.3.10 e Ruff 0.17.8.
A série 3.18 do DRF possui versão estável compatível com Python 3.14 e Django 5.2.

## Desenvolvimento principal no VS Code

Abra a raiz que contém manage.py no VS Code. No Windows use PowerShell,
Python 3 no PATH (para criar o .env), Git e Docker Desktop com contêineres
Linux. Django, uv e PostgreSQL rodam no Compose. Execute na raiz de um
clone local de desenvolvimento, com banco exclusivo para este projeto.

```powershell
python .devcontainer/ambiente.py
git status -sb
docker compose config --quiet
docker compose up -d
docker compose exec aplicacao sh .devcontainer/preparar.sh
docker compose exec aplicacao uv run --locked python manage.py runserver 0.0.0.0:8000
```

Confira http://127.0.0.1:8000/saude/ e use Ctrl+C para parar o servidor.
O script preserva qualquer .env existente. Substitua valores fictícios antes
de iniciar e mantenha credenciais compatíveis com o volume já inicializado.
A aplicação usa o host interno banco e a porta 5432. A porta do banco não
é publicada. Para outra cópia, escolha um nome de projeto Compose diferente
e defina `$env:RUA_PORTA="8018"` antes de iniciar. Use a porta escolhida na URL.

Após mudanças de dependências ou migrações, repita o preparo. Para parar
use `docker compose stop`. O volume dados permanece em /var/lib/postgresql.
Nunca use down -v para atualizar. O ambiente virtual Linux fica no volume
ambiente. Use a extensão Dev Containers para selecionar esse interpretador.
No VS Code local, use Git e a extensão Codex no host. Nenhum CLI é obrigatório.

### Dev Container opcional

Abra **Dev Containers: Reopen in Container**. O inicializador precisa do comando
python no host. Em Linux com identificadores diferentes, antes da primeira
criação configure RUA_UID e RUA_GID no .env com os resultados de id -u e id -g
do usuário comum. A imagem recusa UID zero e colisões. Confira a propriedade
do volume .venv antes de reutilizar um ambiente de outro usuário. No Docker
Desktop a montagem pode aparecer como root. Nesse caso faça operações Git
no host. Não configure confiança global nem use setpriv. Para Git dentro do
contêiner prefira um clone em sistema de arquivos Linux com UID compatível.
Um worktree vinculado também pode depender de caminhos exclusivos do host.

### GitHub Codespaces opcional

Com acesso ao repositório e ao Codespaces, abra **Code → Codespaces** e crie
um ambiente na branch do PR. Aguarde o término da preparação. O comando de
inicialização gera o arquivo local de segredos antes de subir os serviços.
O Compose aguarda a saúde de `banco`. Na criação de `aplicacao`, o script
sincroniza as dependências, verifica a prontidão com limite de 60 segundos,
aplica as migrações existentes e executa o check do Django.

No terminal do contêiner, execute na raiz do projeto:

```sh
uv run --locked python manage.py runserver 0.0.0.0:8000
```

Em **Portas**, confirme a visibilidade **Privada** da porta 8000, abra o endereço
encaminhado e acrescente `/saude/`. A porta 5432 fica na rede interna.
O volume nomeado `dados` em `/var/lib/postgresql` mantém o banco ao reconstruir
o contêiner. Preserve o volume e o arquivo de segredos.

## Instalação nativa opcional em Linux

Use Linux com Git, curl e PostgreSQL 18 em execução, inclusive as ferramentas
`psql`, `createuser` e `createdb`. Os comandos pressupõem um clone aberto
na raiz, Bash e acesso administrativo local via `sudo -u postgres`.
Se precisar instalar o uv, execute:

```sh
curl -LsSf https://astral.sh/uv/0.14.0/install.sh | sh
export PATH="$HOME/.local/bin:$PATH"
```

Prepare o ambiente:

```sh
uv python install 3.14
uv sync --locked
sh .devcontainer/ambiente.sh
```

O script usa `.env.exemplo` como modelo, substitui a chave do Django e a senha
fictícia por valores aleatórios e preserva qualquer `.env` existente.
Confira os hosts permitidos, o endereço e as credenciais antes de continuar.
A depuração fica desativada por padrão. Mantenha o arquivo fora do Git.

Para um banco **novo** com os nomes padrão, informe a senha de
`POSTGRES_PASSWORD` quando solicitado. O Django precisa de permissão para
criar o banco de testes. Se já houver um banco de desenvolvimento configurado,
pule este bloco.

```sh
sudo -u postgres createuser --createdb --pwprompt rua
sudo -u postgres createdb --owner=rua rua
```

Carregue o arquivo gerado em cada terminal local. Use apenas arquivos confiáveis
com sintaxe de shell. No contêiner, o Compose já injeta as variáveis e define
o host como `banco`.

```sh
set -a
source .env
set +a
uv run --locked python manage.py migrate --noinput
uv run --locked python manage.py check
uv run --locked python manage.py runserver
```

Em outro terminal, verifique a resposta:

```sh
curl -fsS http://127.0.0.1:8000/saude/
```

Nos dois caminhos, espere HTTP 200 e `{"estado":"ok"}`. Essa rota pública
verifica a aplicação sem consultar o banco.

## Contas e qualidade

A migração `contas.0001_initial` cria a tabela `usuario` com o modelo
`contas.Usuario`. O login do Django usa o e-mail em minúsculas e sem espaços
nas pontas. O campo `password` representa `senha_hash` e `is_active` representa
`ativo`. Cada conceito ocupa uma única coluna. Use `create_user` ou
`create_superuser`. Apenas contas externas com `google_sub` podem dispensar
a senha. O identificador externo diferencia maiúsculas de minúsculas.

Em ambiente de desenvolvimento isolado, com as variáveis carregadas, execute:

```sh
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked python manage.py check
uv run --locked python manage.py makemigrations --check --dry-run
uv run --locked python manage.py migrate --noinput
uv run --locked python manage.py test
git diff --check
```

A CI compara o esquema antes e depois da segunda aplicação das migrações.
Ao alterar dependências em `pyproject.toml`, execute `uv lock` e versione
o arquivo gerado. Para aplicar a formatação de 100 colunas, use
`uv run --locked ruff format .`.

## Usuário do Codespace e Codex CLI opcional

A imagem cria a conta sem privilégios `rua` (UID e GID 1000 por padrão) e
confere os identificadores antes de usá-los. A criação verifica a disponibilidade do Git e a
escrita no volume do ambiente virtual. Para conferir uma nova montagem, use
`id`, `ls -ld . .git .venv`, `test -w .venv`, `git status` e `uv --version`.
Em caso de conflito, confira os argumentos de build `USUARIO_UID` e
`USUARIO_GID` e a propriedade da montagem antes de reconstruir. Preserve
o volume de dados e evite alterar permissões recursivamente.

Para usar o Codex CLI no contêiner Linux x86_64 ou aarch64, a instalação
opcional abaixo baixa a versão 0.179.0, confere SHA-512 e instala em
`~/.local` sem privilégios. A aplicação funciona sem essa ferramenta.

```sh
python .devcontainer/instalar_codex.py
codex --version
codex sandbox linux -- pwd
codex login --device-auth
codex login status
```

O teste de isolamento deve exibir o diretório de trabalho. Se o host bloquear
a criação de namespaces, interrompa o uso do CLI e verifique o suporte do
ambiente com o responsável, mantendo o sandbox ativo. Para autenticar, siga
as instruções no terminal em uma conta com login por dispositivo habilitado.
Guarde credenciais fora do repositório. Consulte a [referência do CLI](https://developers.openai.com/codex/cli/reference/)
e o [guia de autenticação](https://developers.openai.com/codex/auth/).

## Perfis e demonstração local

Crie contas de negócio por `contas.servicos.criar_conta`. A conta e seu único
perfil compartilham a chave `usuario_id` e são gravados juntos. A associação
a uma conta existente usa `associar_perfil` e trava o usuário durante a
verificação. Evite inserções em lote de perfis, que pulam a validação do
modelo. O administrador de negócio não recebe privilégios técnicos.
Uma prefeitura identifica o par município e UF. Cada secretaria tem uma
conta institucional e cada cidadão possui uma prefeitura de residência.

Em banco exclusivo de desenvolvimento, após migrar, use Bash para ler uma
senha fictícia forte sem exibi-la. A carga pode ser repetida, preserva as
credenciais existentes e falha se houver vínculos conflitantes.

```bash
read -rs -p 'Senha fictícia da demonstração ' RUA_SENHA_DEMONSTRACAO
export RUA_SENHA_DEMONSTRACAO
DEBUG=True uv run --locked python manage.py carregar_demonstracao
unset RUA_SENHA_DEMONSTRACAO
```

Os logins abaixo usam o sufixo `@example.org`. A conta `admin` administra a
plataforma. Em Aparecida de Goiânia (GO), use `aparecida`, `obras`, `limpeza`,
`ana` e `bia`. Em Goiânia (GO), use `goiania`, `vias` e `caio`. A carga não
habilita depuração nas demais execuções.

## Sessões no celular

Use HTTPS fora do ambiente local. As rotas abaixo são relativas a
`/api/v1/`. Envie JSON e guarde as credenciais no armazenamento seguro do
dispositivo. Não as coloque em URLs ou logs.

| Método e rota | Corpo ou cabeçalho | Sucesso |
|---|---|---|
| POST `autenticacao/entrar/` | `{"email":"ana@example.org","senha":"<senha da demonstração>"}` | 200 com `acesso` e `renovacao` |
| GET `contas/eu/` | `Authorization: Bearer <acesso>` | 200 com id, nome, email, perfil e prefeitura ou null |
| POST `autenticacao/renovar/` | `{"renovacao":"<valor atual>"}` | 200 com novo par |
| POST `autenticacao/sair/` | `{"renovacao":"<valor atual>"}` | 204 sem corpo |

O [PyJWT](https://pyjwt.readthedocs.io/en/stable/api.html) assina os JWT com
HS256. Use uma `SECRET_KEY` aleatória com pelo menos 32 bytes. O prazo padrão
do acesso é de 15 minutos (`ACESSO_MINUTOS`) e o da renovação é de sete dias
(`RENOVACAO_DIAS`). Cada renovação consome o identificador anterior e reinicia
o prazo. O banco armazena só o identificador da renovação, o usuário e a
expiração. A saída impede reutilizar aquela renovação. Descarte ambos os
tokens no celular. Um acesso emitido continua válido até vencer, sujeito a
nova consulta à conta ativa e ao perfil em cada requisição.

Credenciais inválidas retornam 401 com `{"erro":"E-mail ou senha inválidos."}`
na entrada. Dados malformados retornam 400 com `erro` e `campos`. A entrada
limita dez tentativas por minuto por endereço remoto e responde 429 no
excesso. O cache padrão é local a cada processo. Em implantação com múltiplas
instâncias, configure cache compartilhado e limites no proxy confiável.

## Cadastro e residência

A residência no MVP é autodeclarada e não comprova endereço. O cadastro
público cria exclusivamente um cidadão. Descubra o ID com
`GET /api/v1/municipios/?busca=Goi`. A lista pública contém só municípios
ativos com `id`, `municipio` e `uf`. As listas paginadas usam `count`, `next`,
`previous` e `results`. Use `page=2&tamanho=20` para navegar, com 20 registros
por padrão e teto de 100.

Envie `POST /api/v1/cidadaos/` com os dados abaixo, substituindo os valores
de exemplo. O retorno 201 traz o perfil. Use a rota de entrada para iniciar
a sessão.

```json
{"nome":"Célia","email":"celia@example.org","senha":"<senha forte>","prefeitura_id":1}
```

Com o token de acesso, envie `PATCH /api/v1/contas/eu/` com
`{"prefeitura_id":2}`, `{"nome":"Célia Silva"}` ou ambos. A resposta 200
já reflete o vínculo atual. Campos extras, senha fraca e prefeitura
indisponível retornam 400. Outros perfis recebem 403 na edição.

## Categorias disponíveis

Com o acesso de cidadão, consulte `GET /api/v1/categorias/`. A lista
paginada contém `id`, `nome` e `descricao` das opções com atendimento ativo
na residência atual. A demonstração encaminha Pavimentação para Obras em
Aparecida e para Vias em Goiânia. Limpeza urbana está disponível em Aparecida.

O catálogo é compartilhado. No MVP, cada cidade tem um único responsável
por categoria. As escritas de cobertura passam por `atribuir_categoria`,
que trava a prefeitura e valida os vínculos. Use
`resolver_secretaria(prefeitura_id, categoria_id)` para resolver o destino
na transação da operação. Se houver ambiguidade ou ausência de atendimento,
a resolução falha. Não insira associações diretamente pelo ORM.

## Abrir um chamado

Use o acesso de cidadão e o ID de uma categoria disponível. Envie JSON em
`POST /api/v1/chamados/`. A cidade de abertura é, provisoriamente, a de
residência atual. A API define autor, secretaria e situação inicial.

```json
{
  "titulo": "Buraco na pista",
  "descricao": "Após a faixa de pedestres",
  "categoria_id": 3,
  "publico": true,
  "localizacao": {"endereco": "Rua A, 120", "cep": "01234567"}
}
```

A resposta 201 contém, por exemplo,
`{"id":9,"status":"EM_ANALISE","secretaria_id":4}`. O endereço é obrigatório.
Inclua opcionalmente `bairro`, `referencia`, `cep` com oito dígitos ou o par
`latitude`, `longitude` com até seis casas decimais. Os limites são ±90 e
±180, respectivamente. Não é preciso GPS ou foto. Uma categoria sem
cobertura, um endereço inválido ou a tentativa de impor o destino retorna
400. O endereço e o chamado são gravados em uma só transação.

## Consultar chamados e aplicar a RN001

Em `GET /api/v1/chamados/`, a secretaria do chamado precisa estar
no município de residência atual do cidadão. Dentro dessa cidade, ele vê
os chamados públicos e os de sua autoria. Uma mudança de
residência retira também o acesso aos registros próprios da cidade anterior.
A prefeitura consulta a cidade inteira e a secretaria consulta apenas os
chamados atribuídos a ela. O administrador de negócio não recebe acesso ao
conteúdo dos chamados. A mesma regra precede os filtros, a contagem e a
paginação.

A lista ordena por data de criação e ID decrescentes. Por exemplo, use
`GET /api/v1/chamados/?meus=true&status=EM_ANALISE`. Outros filtros
disponíveis são `categoria` e `secretaria` por ID, `inicio` e `fim` em
AAAA-MM-DD. As duas datas incluem o dia completo em America/Sao_Paulo.
O detalhe `GET /api/v1/chamados/9/` inclui descrição e localização e omite
a identificação do cidadão. Fora do escopo ou sem registro, retorna 404.

## Demonstrar o atendimento de ponta a ponta

Carregue a demonstração e autentique cada conta indicada com o sufixo
`@example.org`. Use o token de acesso correspondente em cada passo. Todas
as rotas estão sob `/api/v1/`. Troque `{id}` pelo identificador recebido.

1. Como `ana`, consulte `GET categorias/`, escolha Pavimentação e abra
   “Buraco na pista” com o exemplo anterior em `POST chamados/`. Confira
   `EM_ANALISE`.
2. Como `caio` em Goiânia, consulte `GET chamados/{id}/`. Espere 404.
   Como `bia` em Aparecida, o chamado público está disponível.
3. Como `obras`, faça `PATCH chamados/{id}/status/` com
   `{"status":"ABERTO"}`. Depois envie `POST chamados/{id}/etapas/`
   com `{"descricao":"Vistoria realizada"}`. A etapa retorna 201 e
   mantém o status. Consulte a linha do tempo em `GET chamados/{id}/etapas/`
   ou a etapa em `GET etapas/{id_da_etapa}/`.
4. Como `aparecida`, envie `{"status":"FECHADO"}` à mesma rota de status.
   Confira a situação final com o acesso de Ana.
5. Como Ana, consulte `GET municipios/?busca=Goiânia` e use o ID de
   Goiânia em `PATCH contas/eu/`. Agora o detalhe, as etapas e o link
   individual de etapa retornam 404 para Ana. A prefeitura de Aparecida
   mantém o acesso. Para repetir o cenário, restaure a residência de Ana.

A sequência proposta é `EM_ANALISE → ABERTO → FECHADO`. Uma transição
incompatível com o estado atual recebe 409. Recarregue o detalhe antes de
tentar outra ação. Somente a prefeitura local e a secretaria responsável
registram atendimentos. A linha do tempo é paginada da etapa mais antiga
para a mais recente, com desempate pelo ID.

## Fotos privadas

Com o token do autor, envie um POST multipart para
`/api/v1/chamados/9/imagens/`. A equipe responsável usa
`/api/v1/etapas/3/imagens/`. Envie um campo `arquivo` JPEG ou PNG estático
por vez e, opcionalmente, `legenda` com até 255 caracteres. A resposta 201
inclui o ID para consultar `GET /api/v1/imagens/8/` com autenticação.
A API confere a residência atual e devolve JPEG sem metadados de origem.
Em caso de 503, tente novamente sem recriar o chamado.

Mantenha `midia_privada/` em volume persistente fora das rotas públicas.
Os limites propostos por arquivo são 5 MiB (`IMAGEM_BYTES=5242880`) e
12 milhões de pixels (`IMAGEM_PIXELS=12000000`). Cada chamado ou etapa
aceita cinco fotos (`IMAGENS_POR_ORIGEM=5`). Limite também o tamanho da
requisição no proxy, considerando o envelope multipart.

## Prefeituras

Execute `uv run --locked python manage.py criar_administrador` em terminal
privado. Informe nome, e-mail e senha com confirmação. Repetir o comando
preserva a conta. O administrador de negócio usa GET e POST em
`/api/v1/prefeituras/` com nome, email, senha, municipio e uf na criação.
Use GET ou PATCH em `/api/v1/prefeituras/3/`. Edite apenas nome, email e
ativo. Enviar `{"ativo":false}` suspende a prefeitura e suas equipes,
inclusive em sessões abertas. Cidadãos mantêm acesso ao histórico pela RN001.
Reativar com `{"ativo":true}` permite novamente o uso de tokens ainda válidos.

## Secretarias

A prefeitura usa GET e POST em `/api/v1/secretarias/` com nome, email e
senha na criação. O administrador também informa prefeitura_id. Consulte
ou edite em `/api/v1/secretarias/7/` com GET ou PATCH. Nome, email e ativo
são editáveis. Ao enviar `{"ativo":false}`, confira categorias_sem_cobertura.
A prefeitura conserva o histórico. A reativação verifica as associações.

## Catálogo e cobertura

O administrador cadastra com POST em `/api/v1/categorias/` usando nome e
descricao. PATCH em `/api/v1/categorias/3/` aceita também ativo. Para
diagnosticar falta de cobertura, a prefeitura ou o administrador consulta
`GET /api/v1/prefeituras/2/categorias/3/responsavel/`. Se disponivel for
falso, confira a ativação da categoria e use PUT com `{"secretaria_id":7}`
para atribuir uma equipe ativa local. DELETE remove a associação. A mudança
vale para novos chamados e preserva a equipe dos antigos.

## Login Google

Configure `GOOGLE_CLIENT_IDS` com os IDs de cliente autorizados, separados
por vírgulas. A lista vazia bloqueia a entrada. Em HTTPS, envie
`POST /api/v1/autenticacao/google/` com
`{"token_identidade":"<ID_TOKEN>","prefeitura_id":2}`. Use um ID token
do Google. A primeira entrada exige e-mail verificado e residência ativa.
O identificador verificado distingue maiúsculas. Entradas seguintes ignoram
a cidade enviada e retornam acesso e renovacao. Não há vínculo automático
por e-mail com contas existentes. A suíte simula o provedor.

## Indicadores municipais

A prefeitura consulta `GET /api/v1/indicadores/municipio/?inicio=2026-12-01&fim=2026-12-31`.
As duas datas são obrigatórias e inclusivas em America/Sao_Paulo.
O painel conta chamados públicos e privados pela data de criação e apresenta
total, por_dia, por_categoria e por_bairro. Bairros ausentes entram em
“Não informado”. Para repetir o marco com administração, fotos, Google
simulado e painel, execute `uv run --locked python manage.py test contas anexos chamados`.

## Comentários

Em chamados públicos visíveis, consulte a lista paginada por GET em
`/api/v1/chamados/9/comentarios/`. Apenas cidadãos locais podem enviar
POST com `{"texto":"O buraco aumentou."}`. A resposta 201 omite os dados
pessoais do autor. Fotos em comentários ficam pendentes e exigirão ampliar
a restrição de origem única de Imagem e os testes de acesso da #09.

## Auditoria

O histórico inicia com a aplicação de auditoria.0002. Cada linha gravada
gera um evento na mesma transação, com autor, operação, tabela, chave e hora.
A chave de secretaria_categoria é `secretaria_id:categoria_id`. Perfis usam
usuario_id. O evento não guarda os valores alterados.

Nas escritas autenticadas, use `@escrita` após a autenticação do DRF ou
`with autoria(usuario.pk):` com a conta validada na rotina interna.
Serviços com usuário como primeiro parâmetro podem usar `@servico`.
O contexto restaura a configuração local e recusa troca aninhada de autor.
O cadastro local, Google e o primeiro administrador reservam a sequência
do usuário. Na demonstração o administrador responde pelas demais escritas.
Não há admin Django habilitado. Não habilite escrita sem contexto.

As 14 tabelas de negócio incluem acompanhamento (cidadao_id:chamado_id) e notificacao (id).
Para novas tabelas, adicione uma migração dependente
de auditoria.0002 com `migrations.RunSQL(*gatilho_v1(tabela, "id"))`,
ajuste a chave conforme o modelo e teste a cobertura e a reversão.

## Indicadores da plataforma

Apenas administrador de negócio. Use `?inicio=2026-12-01&fim=2026-12-31` nas duas rotas, com os mesmos limites locais do painel municipal.

- `GET /api/v1/indicadores/plataforma/` retorna total_prefeituras (cadastro completo), total_chamados no período e results paginados por UF, município e ID. Cada item contém id, municipio, uf, ativa e total, inclusive zero. Os totais independem da página.
- `GET /api/v1/indicadores/municipios/{id}/` retorna total e agrupamentos por dia, categoria e bairro, inclusive para prefeitura inativa. O administrador continua sem acesso individual.

## Acompanhamento

O cidadão usa `PUT /api/v1/chamados/{id}/acompanhamento/` para seguir um chamado público da cidade atual e DELETE na mesma URL para deixar de seguir. Ambos retornam 204, mesmo em repetições. Outra cidade ou registro privado retorna 404. O vínculo único permanece após desativação, auditado por cidadão e chamado nessa ordem.

`GET /api/v1/chamados/?acompanhados=true` pagina os vínculos ativos ainda visíveis. O filtro `meus=true` consulta autoria independentemente da inscrição. Juntos, os filtros retornam a interseção.

## Notificações

Ao publicar uma etapa ou mudar o status, a equipe gera um aviso por cidadão elegível na mesma transação. O autor não precisa seguir. Somente seguidores ativos recebem novos avisos de chamados públicos. A residência atual vale também para o autor.

- `GET /api/v1/notificacoes/` lista avisos do cidadão em ordem decrescente de data e ID, com paginação. Campos id, chamado_id, mensagem, lida (inicialmente false) e criado_em.
- `GET /api/v1/notificacoes/{id}/` consulta um aviso ainda acessível. `PATCH` na mesma rota aceita somente `{"lida":true}` e retorna o aviso atualizado. A repetição não gera nova escrita. Avisos alheios ou fora da cidade retornam 404.
- Proposta de MVP com e-mail opcional após commit. Para ativar, configure NOTIFICAR_EMAIL=True, URL_PUBLICA com a origem HTTPS confiável, DEFAULT_FROM_EMAIL e um relay SMTP local confiável via EMAIL_HOST e EMAIL_PORT. O link para o detalhe exige autenticação e não contém credenciais. O envio revalida residência, conta e inscrição. Falhas não desfazem o atendimento. Sem fila de retentativas ou push móvel. Os testes usam caixa em memória.

A migração notificacoes 0001 instala o gatilho de auditoria. A conta que publicou o evento responde pelo INSERT e o destinatário pelo UPDATE de leitura.

## Pontos do mapa

`GET /api/v1/chamados/mapa/?sul=-17&oeste=-50&norte=-16&leste=-49` usa o escopo da consulta de chamados antes da contagem. Informe os quatro limites ou nenhum. Latitude de -90 a 90, longitude de -180 a 180, até seis casas decimais, sul ≤ norte e oeste ≤ leste. Bordas inclusivas. Área parcial, invertida ou inválida retorna 400.

O filtro opcional `categoria` recebe o ID. A ordem é por ID crescente, com `page` e `tamanho` (20 por padrão, máximo 100). Exemplo de item de results em ordem latitude, longitude:

```json
{"id":42,"latitude":-16.5,"longitude":-49.5,"categoria":"Pavimentação","status":"ABERTO"}
```

Use `GET /api/v1/chamados/42/` para consultar o detalhe. Uma mudança de município pode tornar o ponto e o detalhe inacessíveis mesmo ao autor. Chamados sem GPS continuam na lista normal. A renderização cabe ao cliente.

## Swagger UI e OpenAPI

Contrato versionado em [docs/openapi.json](docs/openapi.json). Ative
`DOCUMENTACAO_API=True` apenas no ambiente local e recrie o serviço de
aplicação para recarregar o arquivo de ambiente. Acesse [/docs/](/docs/)
e [/docs/openapi.json](/docs/openapi.json) no mesmo servidor. Não há login
nessas rotas quando habilitadas. O navegador carrega os arquivos locais do
Swagger UI. Use dados de teste, entre em autenticacao/entrar e cole apenas
o token de acesso em Authorize. A execução altera o banco conectado.

Atualize o JSON ao mudar serializers, códigos ou URLs. Rode
`uv run --locked python manage.py test configuracao.test_openapi`.
Datas usam AAAA-MM-DD. O parser também tolera datas compactas ISO como
20261201. Envie a forma com hífens para interoperabilidade.

## Integração e operação

Consulte o [guia do frontend](docs/integracao/guia-frontend.md), o
[procedimento de implantação e recuperação](docs/implantacao.md)
e o [parecer consolidado](docs/relatorios/relatorio-final-backend.md).
O perfil de produção exige DJANGO_SETTINGS_MODULE=configuracao.producao
e configuração de infraestrutura separada.
