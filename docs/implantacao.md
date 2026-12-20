# Instalação, atualização e recuperação

## Preparar uma versão isolada

Use Linux, Python 3.14, uv 0.14.0 e PostgreSQL 18. Faça checkout de um SHA revisado com a cadeia completa. Não use o Compose de desenvolvimento como instalação pública. Crie um usuário de serviço sem privilégios, banco e diretório de mídia dedicados. Separe o papel proprietário de migrações do papel de execução, com privilégios mínimos e acesso aos gatilhos. Teste os dois papéis antes de liberar tráfego. Não conceda superusuário à API.

Injete pelo gerenciador de segredos do ambiente. Não copie .env de desenvolvimento. Mantenha permissões de leitura apenas para o serviço.

| Variável | Uso |
| --- | --- |
| DJANGO_SETTINGS_MODULE | configuracao.producao |
| DEBUG, DOCUMENTACAO_API | False |
| SECRET_KEY | Segredo aleatório exclusivo, por exemplo 64 caracteres hexadecimais. Rotação invalida os JWT assinados com a chave antiga. |
| ALLOWED_HOSTS | Nomes DNS exatos separados por vírgula, sem portas ou curingas |
| POSTGRES_DB, POSTGRES_USER, POSTGRES_PASSWORD, POSTGRES_HOST, POSTGRES_PORT | Banco, usuário e senha exclusivos, DNS conforme certificado e porta |
| POSTGRES_CA | Caminho absoluto legível do certificado da autoridade do banco |
| POSTGRES_CONEXAO_SEGUNDOS | 60 por padrão. Reserve conexões para workers, migrações e operação. Monitore saturação e ajuste com carga real. |
| RUA_MIDIA | Volume persistente privado, absoluto, fora da árvore de código, gravável pelo serviço |
| RUA_HSTS_SEGUNDOS | 300 por padrão. Amplie somente após testar HTTPS e renovação de certificados. |
| GOOGLE_CLIENT_IDS | Lista de clientes separados por vírgula. Vazio desativa o fluxo Google. |
| NOTIFICAR_EMAIL | False até validar relay, URL_PUBLICA HTTPS, EMAIL_HOST, EMAIL_PORT e DEFAULT_FROM_EMAIL |

Execute em diretório de versão novo, com as variáveis acima já exportadas.

```sh
uv sync --locked --no-dev
uv run --locked --no-dev python manage.py check --deploy
uv run --locked --no-dev python manage.py migrate --plan
uv run --locked --no-dev python manage.py migrate --noinput
uv run --locked --no-dev gunicorn --bind 127.0.0.1:8099 --workers 1 configuracao.wsgi:application
```

Provisione o administrador inicial uma vez em terminal protegido com `uv run --locked --no-dev python manage.py criar_administrador`. O comando solicita nome, e-mail e senha sem gravá-la no histórico. Nunca use a carga de demonstração nesse perfil.

## Rede, logs e arquivos

Termine TLS no proxy local e substitua cabeçalhos encaminhados pelo cliente. Encaminhe Host validado e X-Forwarded-Proto de acordo com a conexão real. Gunicorn deve aceitar indicação de HTTPS exclusivamente do proxy confiável. Confirme 301 em HTTP, 200 HTTPS em /saude/, conexão de banco em /api/v1/municipios/ e 404 em /docs/. Saúde sozinha não verifica dependências. Não ative HSTS de subdomínios nem solicite preload sem auditar todo o domínio. Registre a decisão dos avisos W005 e W021 antes de liberar.

Mantenha frontend e API na mesma origem. Não há liberação CORS. Middleware CSRF ativo, sem origens adicionais confiáveis. A API DRF autentica por Bearer, sem sessão por cookie. Uma mudança para autenticação por cookie exige revisão própria de CSRF. Não exponha a pasta de mídia via proxy. A API JSON não usa django.contrib.staticfiles nem precisa de collectstatic. Os arquivos do Swagger são servidos apenas quando a documentação está habilitada em desenvolvimento.

Limite corpo no proxy considerando 5 MiB por arquivo mais o envelope multipart. Defina limites por IP na borda antes de produção. O throttle atual usa endereço remoto com NUM_PROXIES zero e cache por processo. Atrás de proxy, clientes podem compartilhar o limite. Resolva a identificação de cliente e o cache compartilhado antes de escalar. O formato Django registra nível, origem e código, sem conteúdo da exceção. Revise também logs do proxy e Gunicorn. Não registre corpos, consultas, tokens ou cabeçalhos de autenticação. Defina retenção, alertas de falhas, latência, espaço, erros de e-mail e trilha de acesso.

## Cópia consistente e restauração

Defina responsáveis, periodicidade e objetivos de perda e tempo de recuperação. Use clientes PostgreSQL 18 com PGHOST, PGPORT, PGUSER, PGDATABASE, PGSSLMODE=verify-full e PGSSLROOTCERT. Forneça credenciais por mecanismo protegido. Escolha um diretório novo de backup fora do servidor web. Suspenda escritas e aguarde requisições em curso para obter o mesmo ponto de banco e mídia.

```sh
set -eu
umask 077
mkdir "$COPIA"
pg_dump -Fc -f "$COPIA/rua.dump" "$PGDATABASE"
tar -C "$RUA_MIDIA" -cf "$COPIA/fotos.tar" .
(cd "$COPIA" && sha256sum rua.dump fotos.tar > somas)
```

Proteja as cópias com criptografia, retenção e acesso restrito em outro local. Guarde separadamente chaves, papéis e configuração. Após verificar a cópia retome as escritas. Para ensaiar recuperação, use rede isolada sem envios externos, destino novo e papéis equivalentes previamente configurados.

```sh
set -eu
(cd "$COPIA" && sha256sum -c somas)
createdb "$BANCO_NOVO"
pg_restore --exit-on-error -d "$BANCO_NOVO" "$COPIA/rua.dump"
mkdir -m 700 "$MIDIA_NOVA"
tar -C "$MIDIA_NOVA" -xf "$COPIA/fotos.tar"
```

Inicie uma instância de verificação com POSTGRES_DB e RUA_MIDIA apontando para a restauração. Compare contagens, gatilhos, hash dos arquivos, migrações e leitura de foto com titular e outra cidade. Registre duração e discrepâncias. Não promova uma cópia com integridade incerta.

## Atualização e retorno

Revise o plano de migrações e compatibilidade com a versão anterior, teste em cópia isolada e faça backup coordenado antes de alterar o ambiente. Prepare a nova versão lado a lado. Aplique migrações uma vez, confirme segunda execução sem mudanças, execute testes de fumaça e só então altere o tráfego. Em falha interrompa escritas e retorne ao artefato anterior apenas se o esquema for compatível. Se necessário restaure em destinos novos e reconcilie alterações posteriores antes de trocar as referências. Preserve o estado original para análise.
