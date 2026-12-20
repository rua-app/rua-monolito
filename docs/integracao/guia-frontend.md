# Integração do frontend com o RUA

## Ambientes e contrato

A base padrão no computador é `http://127.0.0.1:8000/api/v1/`. Substitua a porta se definir RUA_PORTA. Em homologação e produção use a origem HTTPS fornecida pela operação seguida de `/api/v1/`. Não há domínio implantado. Saúde fica em `/saude/`, fora do versionamento. Mantenha a barra final nas escritas.

Use [OpenAPI](../openapi.json) para propriedades, tipos, exemplos e respostas. Para experimentar localmente habilite DOCUMENTACAO_API no .env conforme o README. Use um proxy de desenvolvimento na mesma origem para encaminhar /api/v1/ e /saude/ ao Django com Host permitido. O backend não habilita CORS. Em um telefone, 127.0.0.1 aponta para o próprio dispositivo. A publicação Docker é restrita ao loopback do computador.

## Identidade e ciclo da sessão

1. Pesquise municípios ativos por `busca`. Cadastre nome, email, senha e prefeitura_id. Cadastro retorna conta, depois entre com email e senha. Alternativamente envie token_identidade Google e prefeitura_id no primeiro acesso, com cliente configurado no servidor.
2. Para JSON envie Content-Type e Accept application/json. A entrada devolve `{"acesso":"…","renovacao":"…"}`. Use Authorization Bearer com um espaço antes do token de acesso. Leia contas/eu/ para obter perfil e prefeitura, que pode ser nula.
3. Acesso dura 15 minutos e renovação sete dias por padrão. Em 401 de sessão, serialize uma única renovação com `{"renovacao":"…"}` e substitua o par atomicamente. Se falhar, solicite novo login. Evite repetir escritas após falha de rede com resultado desconhecido.
4. Envie a renovação corrente para sair. Descarte ambos os tokens e caches privados. O acesso anterior continua até vencer se a conta permanecer autorizada. Nunca inclua tokens em URLs ou telemetria.

## Perfis e visibilidade

- cidadao vê apenas a cidade de residência atual e, nela, os chamados públicos ou de sua autoria. Após alterar residência, invalide imediatamente listas, imagens, pontos, detalhes e avisos, inclusive de autoria própria.
- prefeitura vê a cidade inteira. secretaria vê a própria fila. Ambas registram etapas e alteram status dentro desse escopo.
- administrador gerencia órgãos, catálogo e indicadores. Não recebe chamados individuais. Não há acesso anônimo ao mapa ou a chamados públicos.
- A lista de operações indica os perfis elegíveis. “Todos” exige sessão e aplica o escopo acima. Um órgão sem autorização para um ID pode receber 404.

## Operações por funcionalidade

Os nomes de entrada e saída identificam schemas em components.schemas. Substitua pk pelo ID do recurso pai ou consultado. Os prefixos distinguem cada módulo.

| Método e rota relativa | Perfil e ação | Entrada | Sucesso |
| --- | --- | --- | --- |
| GET `/saude/` | Público • Disponibilidade do processo | — | 200 Saude |
| POST `autenticacao/entrar/` | Público • Iniciar sessão local | Login | 200 Tokens |
| POST `autenticacao/google/` | Público • Enviar token Google de cidadão com prefeitura_id no primeiro acesso | Google | 200 Tokens |
| POST `autenticacao/renovar/` | Público • Consumir renovação uma vez e substituir os dois JWT | Renovar | 200 Tokens |
| POST `autenticacao/sair/` | Público • Revogar a renovação enviada, acesso válido até expirar | Renovar | 204 sem corpo |
| GET `municipios/` | Público • Pesquisar municípios ativos | — | 200 página de Municipio |
| POST `cidadaos/` | Público • Cadastrar cidadão, depois entrar | Cadastro | 201 Conta |
| GET `contas/eu/` | Todos • Consultar conta atual | — | 200 Conta |
| PATCH `contas/eu/` | Cidadão • Alterar nome ou residência com efeito imediato | Edicao | 200 Conta |
| GET `prefeituras/` | Administrador • Listar prefeituras | — | 200 página de Prefeitura |
| POST `prefeituras/` | Administrador • Criar prefeitura | NovaPrefeitura | 201 Prefeitura |
| GET `prefeituras/{pk}/` | Administrador • Consultar prefeitura | — | 200 Prefeitura |
| PATCH `prefeituras/{pk}/` | Administrador • Editar ou desativar prefeitura | EditarOrgao | 200 Prefeitura |
| GET `secretarias/` | Administrador ou prefeitura • Listar secretarias no escopo | — | 200 página de Secretaria |
| POST `secretarias/` | Administrador ou prefeitura • Criar secretaria, administrador deve informar prefeitura_id | NovaSecretaria | 201 Secretaria |
| GET `secretarias/{pk}/` | Administrador ou prefeitura • Consultar secretaria | — | 200 Secretaria |
| PATCH `secretarias/{pk}/` | Administrador ou prefeitura • Editar secretaria e conferir lacunas | EditarOrgao | 200 SecretariaEditada |
| GET `categorias/` | Cidadão • Listar categorias disponíveis na residência | — | 200 página de Categoria |
| POST `categorias/` | Administrador • Criar categoria global | CriarCategoria | 201 Catalogo |
| PATCH `categorias/{pk}/` | Administrador • Alterar categoria global | EditarCategoria | 200 Catalogo |
| GET `prefeituras/{cidade}/categorias/{categoria}/responsavel/` | Administrador ou prefeitura • Consultar cobertura | — | 200 Cobertura |
| PUT `prefeituras/{cidade}/categorias/{categoria}/responsavel/` | Administrador ou prefeitura • Substituir responsável local | Destino | 200 Destino |
| DELETE `prefeituras/{cidade}/categorias/{categoria}/responsavel/` | Administrador ou prefeitura • Remover cobertura | — | 204 sem corpo |
| GET `chamados/` | Todos • Listar chamados visíveis | — | 200 página de Resumo |
| POST `chamados/` | Cidadão • Abrir chamado na cidade de residência, coordenadas opcionais em par | Abertura | 201 Protocolo |
| GET `chamados/mapa/` | Todos • Listar pontos com GPS, enviar os quatro limites inclusivos ou nenhum | — | 200 página de Ponto |
| GET `chamados/{pk}/` | Todos • Consultar chamado visível | — | 200 Chamado |
| GET `chamados/{pk}/etapas/` | Todos • Listar histórico visível | — | 200 página de Etapa |
| POST `chamados/{pk}/etapas/` | Prefeitura ou secretaria responsável • Publicar etapa | Relato | 201 Etapa |
| GET `etapas/{pk}/` | Todos • Consultar etapa visível | — | 200 Etapa |
| PATCH `chamados/{pk}/status/` | Prefeitura ou secretaria responsável • Avançar EM_ANALISE → ABERTO → FECHADO | Situacao | 200 Protocolo |
| GET `chamados/{pk}/comentarios/` | Todos • Listar comentários de chamado público visível | — | 200 página de Comentario |
| POST `chamados/{pk}/comentarios/` | Cidadão • Comentar chamado público visível | Texto | 201 Comentario |
| PUT `chamados/{pk}/acompanhamento/` | Cidadão • Seguir chamado público visível | — | 204 sem corpo |
| DELETE `chamados/{pk}/acompanhamento/` | Cidadão • Deixar de seguir chamado público visível | — | 204 sem corpo |
| POST `chamados/{pk}/imagens/` | Autor • Anexar foto de abertura | Upload | 201 Imagem |
| POST `etapas/{pk}/imagens/` | Prefeitura ou secretaria responsável • Anexar foto à etapa | Upload | 201 Imagem |
| GET `imagens/{pk}/` | Todos • Baixar JPEG de origem visível sem cache | — | 200 JPEG |
| GET `notificacoes/` | Cidadão • Consultar caixa individual | — | 200 página de Aviso |
| GET `notificacoes/{pk}/` | Cidadão • Consultar aviso próprio | — | 200 Aviso |
| PATCH `notificacoes/{pk}/` | Cidadão • Marcar aviso próprio como lido | Leitura | 200 Aviso |
| GET `indicadores/municipio/` | Prefeitura • Consolidar dados municipais | — | 200 Indicadores |
| GET `indicadores/plataforma/` | Administrador • Consultar totais gerais e por cidade | — | 200 página de Cidade |
| GET `indicadores/municipios/{pk}/` | Administrador • Consolidar município selecionado | — | 200 Indicadores |

## Fluxo de atendimento

Consulte categorias como cidadão. Use o ID real da resposta. Envie em POST chamados/ um objeto como este.

```json
{"titulo":"Buraco na pista","descricao":"Perto da praça","categoria_id":1,"publico":true,"localizacao":{"endereco":"Rua Exemplo, 10","latitude":-16.5,"longitude":-49.5}}
```

O servidor define autoria, data e secretaria. Guarde id, secretaria_id e status EM_ANALISE. Use o detalhe para recuperar localização. Envie imagens separadamente. Um cidadão local pode seguir ou comentar chamados públicos. A equipe responsável avança por PATCH status/ com `{"status":"ABERTO"}`, publica POST etapas/ com `{"descricao":"Vistoria realizada"}` e encerra com FECHADO. As etapas não mudam o status por si. Releia o detalhe em conflito. Autores e seguidores elegíveis recebem avisos por etapa e mudança de status. Marque leitura com `{"lida":true}`. Não há push móvel, stream em tempo real ou retentativa de e-mail garantida.

## Listas, filtros e imagens

- Respostas paginadas têm count, next, previous e results. page começa em 1, tamanho padrão 20 e máximo 100. Não envie JWT para outra origem ao seguir links. Indicadores gerais acrescentam total_prefeituras e total_chamados.
- Em chamados use categoria e secretaria por ID, status, meus, acompanhados, inicio e fim. Use datas AAAA-MM-DD inclusivas em America/Sao_Paulo. Os painéis exigem ambas as datas. Grupos por dia, categoria e bairro dependem dos dados existentes.
- No mapa use categoria e, opcionalmente, sul, oeste, norte e leste juntos, com até seis casas decimais. A latitude varia de −90 a 90 e longitude de −180 a 180. Sem GPS, o chamado só aparece na lista. O mapa devolve números e o detalhe pode devolver coordenadas decimais em texto ou nulas.
- Envie multipart/form-data com um arquivo JPEG ou PNG estático em arquivo e legenda opcional de até 255 caracteres. Deixe o cliente definir o boundary. Padrões de 5 MiB, 12 milhões de pixels e cinco imagens por origem. Guarde o id retornado. O detalhe não lista os IDs de imagens. Para exibir, faça GET autenticado como blob, revogue a URL temporária e respeite private, no-store. A resposta é JPEG sem EXIF. Não existe URL pública.

## Falhas e demonstração

Consuma erro e, quando presente, campos (objeto ou lista). Em 400 destaque entradas inválidas, em 401 trate sessão ou credencial, em 403 explique restrição do perfil, em 404 retire o recurso indisponível, em 409 recarregue o status, em 415 revise o formato, em 429 aguarde antes de repetir e em 503 sinalize indisponibilidade da imagem. Respostas de proxy ou erros internos podem não ser JSON. Não leia corpo de 204.

Em banco exclusivo de desenvolvimento use carregar_demonstracao com DEBUG ativo apenas no comando e RUA_SENHA_DEMONSTRACAO definida no ambiente. Os logins fictícios usam @example.org com admin, aparecida, obras, limpeza, ana, bia, goiania, vias e caio. A carga preserva contas existentes. Não há senha pública padrão.
