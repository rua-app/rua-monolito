# 27 · OpenAPI e Swagger UI

## Objetivo e método

Eliminar a lacuna de documentação da integração (severidade média). Comparei URLs, views e serializers com o contrato estático em docs/openapi.json. O validador OpenAPI 3.0.3 e a comparação automática com o resolvedor Django cobrem 31 caminhos e 44 operações explícitas, incluindo saúde. HEAD e OPTIONS automáticos e as rotas da própria documentação ficam fora do inventário.

## Decisões e limitações

O contrato descreve JWT, perfis, filtros, paginação, erros, exemplos fictícios e multipart. A interface usa drf-spectacular-sidecar local sem validador externo. As rotas /docs/ e /docs/openapi.json dependem de DOCUMENTACAO_API=True, desativado por padrão. Teste dedicado confirmou entrega de HTML, CSS, JS e contrato e comparou a permissão pública por operação.

O JSON é mantido manualmente. O teste detecta deriva de rotas e autenticação, mas não prova conformidade de todos os campos, erros e exemplos. Adicionar validação das respostas reais contra o esquema e teste visual em navegador móvel. Datas canônicas e tolerância do parser registradas no README.

## Validação local e conclusão

PostgreSQL 18.7 isolado, Python 3.14.11. Sincronização com lock, Ruff (lint e formato), check do Django, detecção de migrações e 108 testes passaram. Sem migrações novas. Resultado limitado aos cenários descritos, sem serviços externos de produção.
