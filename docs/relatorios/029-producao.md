# 29 · Preparação de produção e recuperação

## Objetivo, escopo e decisões

Ensaiar uma instalação e uma atualização reversíveis sem publicar serviços externos. Adicionei configuracao.producao, Gunicorn, testes de configuração e verificação de implantação na CI. Veja o [procedimento operacional](../implantacao.md) para variáveis, proteção dos logs, atualização, retorno e recuperação.

## Evidências e severidade

- Alta. O perfil comum emitia W004, W008, W012 e W016. O perfil explícito exige domínio DNS sem curinga, segredo distinto, DEBUG e documentação desativados, mídia externa e CA para PostgreSQL. Configura HTTPS, cookies seguros, HSTS inicial de 300 segundos e oculta detalhes no log Django. check --deploy agora emite W005 e W021. Incluir subdomínios e preload exige decisão de infraestrutura. Os avisos permanecem visíveis.
- Média. Conexões persistentes de 60 segundos, verificação de saúde e timeout de conexão de 5 segundos. Em banco isolado, certificado temporário com DNS correspondente e pg_stat_ssl confirmaram TLS com verify-full. Nenhuma origem CORS adicional. CSRF mantido. Arquivos de mídia continuam privados. Sem estáticos públicos da aplicação.
- Alta antes de tráfego real. Identificação de IP atrás do proxy, limite compartilhado, retenção e tratamento de falhas nos serviços externos ainda precisam de ensaio. O filtro de logs reduz o diagnóstico disponível. Implementar correlação sem dados pessoais.

## Ensaio local

1. Migrações limpas na #24 e reaplicação sem alterações. Carga de demonstração isolada no perfil de desenvolvimento, autenticação, abertura privada e upload PNG com 201. Sem dados reais.
2. pg_dump em formato custom e tar do diretório privado sem escritas concorrentes. pg_restore em banco novo e extração em pasta nova. Origem e destino com 9 usuários, 1 chamado, 1 imagem, 26 eventos e 14 gatilhos. SHA-256 da imagem conferido. Acesso ao JPEG recuperado com 200 para autora e 404 para outra cidade. Documentação desativada com 404.
3. Instalação separada com uv sync --locked --no-dev, migrate --plan vazio e gunicorn --check-config. WSGI em loopback do contêiner contra banco restaurado. HTTP 301 e, simulando o encaminhamento HTTPS do proxy, saúde 200 com HSTS e consulta de dois municípios. Sem teste de certificado HTTPS externo.
4. Cobertura combinada de 96,57% e 110 testes. GitHub Actions dos PRs #25 a #29 aprovadas na consulta anterior ao commit. O resultado remoto desta alteração só existe após publicação.

## Limites

Ensaio com papel privilegiado no banco descartável. Validar papéis mínimos, isolamento de mídia e segredos, retenção, TLS na borda, restauração de volume representativo, RPO/RTO, monitoramento e integrações antes da liberação. Nenhum deploy realizado.

## Validação local e conclusão

PostgreSQL 18.7 isolado, Python 3.14.11. Sincronização com lock, Ruff (lint e formato), check do Django, detecção de migrações e 110 testes passaram. Sem migrações novas. Resultado limitado aos cenários descritos, sem serviços externos de produção.
