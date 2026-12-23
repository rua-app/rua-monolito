# 28 · VS Code local e Dev Container

## Objetivo e diagnóstico

Reproduzir a inicialização pelo PowerShell 5.1 no Windows NT 10.0.26300. Host com cmd e lançador bash, Python 3.14.5, Git com identidade, Credential Manager e autocrlf ativo, Docker 29.7.2 e Compose 5.5.0. uv, psql e gh ausentes do PATH. Publicação pela API autenticada do GitHub. No contêiner, uv 0.14.0, Git 2.47.3, curl 8.14.1, certificados e psql 17.12. Use o cliente 18 do serviço banco para dumps.

## Evidências e decisões

- Alta para o fluxo local. Git recusou montagem 0:0 sob o usuário rua 1000:1000. Mantive o bloqueio do Git e separei preparo do backend de operações Git do proprietário no Windows. UID/GID de build configuráveis, ajuste de usuário do Dev Container e finais LF nos scripts. O README explica clones Linux, volumes e a execução pelo host.
- Inicializador Python criou .env separado e preservou seu hash na repetição. Compose passou em config. No projeto de teste com porta 8018 e imagem local prévia, preparo, reinício de banco, segundo preparo sem mudanças, 27 migrações preservadas e GET /saude/ com estado ok.
- Média. O diretório .local da imagem era de root e impedia instalar o CLI. Corrigi o proprietário na construção. Em imagem separada sem privilégios o instalador verificou e executou codex-cli 0.179.0. O teste sandbox linux falhou em bwrap e unshare -Ur foi recusado. Manter a extensão do host e não afrouxar o isolamento.

## Pendências

Validar a abertura gráfica pelo VS Code, Codespace novo, ARM e volume com UID alternativo. O teste de reinício não substitui recuperação de desastre. O contêiner da sessão principal não foi reconstruído.

## Validação local e conclusão

PostgreSQL 18.7 isolado, Python 3.14.11. Sincronização com lock, Ruff (lint e formato), check do Django, detecção de migrações e 108 testes passaram. Sem migrações novas. Resultado limitado aos cenários descritos, sem serviços externos de produção.
