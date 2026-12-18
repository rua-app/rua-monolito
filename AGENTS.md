# RUA • Instruções para o Codex

Este repositório contém o backend do Registro Urbano Aberto. Estas regras de execução em lote valem quando o usuário solicitar a execução ou retomada de TASKS.md. Para uma dúvida ou revisão isolada, responda apenas ao pedido.

## Contrato de execução

- Implemente as tasks #01 a #20 sequencialmente. Cada task tem **uma branch exclusiva, exatamente um commit próprio e um pull request individual no GitHub**. As branches posteriores herdam o histórico das anteriores. Trabalhe em uma task por vez.
- Após validar, registrar e abrir ou conferir o PR da task, continue automaticamente na próxima, sem solicitar outro prompt. Respeite as permissões da sessão. Se a sessão acabar, retome pela primeira task incompleta ao receber a instrução de retomada.
- Preserve a branch principal. O plano prevê 20 branches de trabalho, 20 commits próprios e 20 PRs separados. A autorização explícita no comando inicial para publicar todas as tasks abrange o push de cada branch e a criação do respectivo PR. Não faça merge nem habilite auto-merge. Não apague branches nem reescreva o histórico. Não use squash, amend, rebase, reset destrutivo, clean, checkout forçado, commits vazios ou bypass de hooks.
- Não crie commits intermediários de plano, configuração ou progresso. Cada commit inclui a implementação completa da task, testes, migrações aplicáveis, documentação e a atualização de PROGRESSO.md. Inclua os três arquivos de controle no primeiro commit de implementação disponível, preservando instruções preexistentes.
- Se existir um commit anterior à adoção deste guia, reconheça-o após verificar o conteúdo. Não duplique o trabalho para padronizar mensagens. Registre divergências históricas com precisão.

## Antes da primeira alteração e em cada retomada

1. Leia este arquivo e PROGRESSO.md. Localize a seção atual em TASKS.md. Confira instruções locais aplicáveis e o estado real do projeto. Use Git como fonte de verdade para commits e branches. Não dependa da memória da conversa.
2. Identifique a raiz, usuário e proprietários com `pwd`, `id` e `ls -ld . .git`. No Codespace anterior o terminal era root e o repositório pertencia ao UID 1000, sem conta correspondente. Verifique novamente. Se houver “dubious ownership”, não execute código do projeto como root para contornar a proteção. Prefira executar Git como o proprietário, sem privilégios, se o ambiente permitir. Não configure safe.directory global, não mude recursivamente as permissões, não desabilite o sandbox e não reconstrua o container durante a sessão. Se não houver acesso seguro de escrita, faça o diagnóstico possível e comunique o bloqueio antes de editar.
3. Confira `git status --short --branch`, `git branch -avv`, `git log --oneline --decorate --all -30`, `git diff --stat` e `git diff --cached --stat`. Identifique a base principal real (normalmente main) e seu SHA inicial. Não confunda uma branch de trabalho com a principal. Verifique se existe identidade de commit válida e respeite a configuração local. Não invente nome ou e-mail.
4. Há evidência de que a #01 já foi iniciada. No relato anterior, 18 testes individuais passaram, as migrações apareciam aplicadas e o Ruff passou. Isso não comprova um commit. Se houver mudanças da #01 ainda na principal, crie a branch da #01 a partir do HEAD atual antes de editar e preserve as mudanças. Só incorpore o que pertencer à entrega. Não descarte, guarde em stash ou inclua arquivos alheios. Se houver alterações misturadas que não possam ser isoladas com segurança, pare e explique quais são.
5. Se a branch esperada já existir, examine o histórico antes de trocá-la. Com zero commits próprios e base correta, retome o trabalho nela. Com um commit próprio, confira testes, diff e critérios. Se a entrega estiver completa, conte aquele commit, reconcilie o PR correspondente conforme o passo 9 e avance. Se a #01 já estiver completa em outro nome, identifique o commit exato e, se for inequívoco e o nome previsto estiver livre, crie apenas a referência local da #01 apontando para ele. Não mova a principal. Se já estiver integrada à principal, use a ponta atual da principal como base inicial da #02 e documente a exceção histórica. Nunca invente um commit para uma task já entregue.
6. Se a branch tiver histórico incompatível, alterações concorrentes ou um commit já feito que precise de outro para a mesma task, não force a regra reescrevendo histórico. Informe a divergência e solicite apenas a decisão necessária. Preserve a árvore de trabalho.

## Ciclo obrigatório por task

1. Leia a especificação, a branch e a mensagem no índice de TASKS.md. Confira as dependências. A base da #01 é o SHA inicial verificado. Para as demais, a base é o commit aprovado localmente da task imediatamente anterior, mesmo se a dependência funcional for mais antiga. Registre o SHA da base antes de editar.
2. Se a branch ainda não existir, use `git switch -c NOME_DA_BRANCH SHA_DA_BASE` com os valores verificados. Para uma já existente e compatível, use `git switch NOME_DA_BRANCH` se necessário. Confira `git branch --show-current` e `git rev-parse HEAD`. Nunca comece a próxima entrega na branch anterior.
3. Marque a linha como “Em andamento” no arquivo de trabalho. Implemente o escopo, atualize exemplos, mensagens de erro e testes. Não antecipe módulos futuros. Corrija falhas da task antes do commit. Atualize o uv.lock com uv lock somente quando houver alteração deliberada de dependências.
4. Execute cada comando abaixo na raiz. Verifique a saída e o código de retorno de cada um. Use PostgreSQL de teste separado e dados fictícios. Proibido usar banco de produção ou apagar dados para corrigir testes.

```bash
uv sync --locked
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked python manage.py check
uv run --locked python manage.py makemigrations --check --dry-run
uv run --locked python manage.py test -v 2
git diff --check
```

5. Exija suíte sem falhas, com testes efetivamente descobertos. Confira migrações novas em banco descartável e execute os cenários específicos da task. Se um teste obrigatório falhar, corrija e rode novamente. Se ferramentas opcionais como Docker não estiverem disponíveis, registre o limite real e prossiga com as verificações independentes. Não anuncie sucesso de teste não executado.
6. Registre em PROGRESSO.md a base, os resultados reais e as pendências. Marque “Validada” antes do commit. Essa marca vale somente com o respectivo commit confirmado. Não tente gravar o hash do próprio commit dentro dele. A ponta da branch é a referência verificável.
7. Selecione arquivos explicitamente com `git add -- CAMINHOS`. Evite inclusão indiscriminada. Inspecione `git diff --cached --stat`, `git diff --cached --check` e o conteúdo preparado. Confirme que nenhum segredo, .env real, .venv, mídia privada ou arquivo alheio está no índice. Não faça commit de uma linha de progresso sem implementação.
8. Execute um único `git commit -m "MENSAGEM_DO_INDICE"`. Verifique que o primeiro e único pai é o SHA de base, que `git rev-list --count SHA_DA_BASE..HEAD` retorna 1 e que a branch atual aponta para HEAD. Use `git status --short --branch` e confirme que não restam alterações da task. Se o commit falhar, verifique HEAD antes de qualquer tentativa adicional.
9. Execute a seção de publicação abaixo. Faça isso também na retomada de uma task já commitada cujo PR esteja pendente. Identifique cada PR por repositório e branch de origem. O número atribuído pelo GitHub pode ser diferente do número da task.
10. Informe o número da task, a branch, o SHA curto, os testes e a URL verificada do PR ou o bloqueio exato. Avance sem aguardar revisão ou merge. Se o contexto estiver acabando, registre o estado de retomada em PROGRESSO.md sem criar commit extra. Na retomada, confira se a última operação já criou o commit antes de repeti-la.

## Publicação de um PR por task

Use PRs encadeados para que cada comparação contenha apenas o commit da respectiva task. Não crie PR agregado. Na execução com autorização de publicação, envie cada branch e abra seu PR ao concluir a task. Não aguarde um novo prompt a cada publicação. Sem essa autorização, prepare localmente as entregas e liste a publicação pendente.

1. Verifique o destino de origin sem exibir dados sensíveis. Confirme que corresponde ao repositório rua-monolito do usuário, que há acesso de escrita e que o cliente GitHub está autenticado. Use o cliente disponível na sessão ou gh. Não altere o remoto nem solicite tokens no chat. Confira as regras do repositório. Se faltar permissão ou autenticação, registre o bloqueio de publicação, prossiga localmente quando seguro e tente novamente em ordem depois que o acesso for restabelecido.
2. Antes de criar qualquer PR, procure os existentes pela branch de origem, inclusive fechados e integrados. Reutilize o PR aberto que corresponda à entrega, conferindo destino, autor, base e SHA. Se estiver integrado, registre-o e não republique. Se houver um PR fechado sem merge, múltiplos candidatos ou histórico divergente, sinalize para revisão e não crie duplicatas. Não tente fabricar um PR retroativo para trabalho que já estava integrado à principal sem PR.
3. O PR da #01 aponta para a principal real, em geral main. Cada PR seguinte compara a branch atual com a da task anterior ainda não integrada. Se o commit anterior já estiver contido na principal, use a principal. Se uma branch anterior ainda não tiver sido publicada, mantenha o envio de PRs dependentes pendente e resolva primeiro a publicação anterior. Não use main como atalho para incluir várias tasks.
4. Verifique as referências atuais e o diff de três pontos em relação à base efetiva antes do push. Exija um commit exclusivo. O diff inclui somente arquivos da entrega, testes, documentação e controle de progresso pertinente. Não envie segredos, histórico alheio ou mudanças não revisadas. Se a origem remota divergiu, não force o envio. Se já apontar para o SHA esperado, dispense novo push.
5. Publique apenas a branch da task atual e crie o PR com base e origem explícitas. Use o título indicado em TASKS.md e escreva o corpo em português brasileiro com objetivo, mudanças, dependência do PR anterior por URL, como testar, resultados reais, migrações e limitações. Não configure revisores nem associe issues automaticamente. Exemplo para o GitHub CLI, com variáveis preenchidas após as verificações e o corpo preparado em arquivo temporário fora do repositório.

```bash
gh pr list --repo "$REPO" --head "$BRANCH" --state all --json number,url,state,headRefOid,baseRefName
git rev-list --count "origin/$BASE..$BRANCH"
git diff --stat "origin/$BASE...$BRANCH"
# Execute o push se a branch precisar ser publicada e o histórico for compatível.
git push -u origin "$BRANCH"
# Execute a criação apenas se a consulta anterior tiver confirmado a ausência de PR.
gh pr create --repo "$REPO" --head "$BRANCH" --base "$BASE" --title "$TITULO" --body-file "$CORPO"
```

6. Após a publicação, confira URL, estado, base, branch e commit no GitHub. Em caso de timeout, consulte novamente antes de repetir. Registre o link no relatório da sessão. Para evitar commit extra, preencha a linha da task anterior em PROGRESSO.md no commit seguinte. Para a última, informe o link no relatório final e mantenha a consulta por branch como referência. A publicação só está confirmada quando existir um PR verificável. Se a CI estiver em andamento, informe isso.
7. Confira os PRs na retomada e tente reconciliar as publicações pendentes em ordem sem recriar commits. Se a revisão humana integrar um PR, confira se o próximo passou a apontar para a principal e ainda possui só um commit exclusivo. Se precisar ajustar a base de PR publicado, informe o ajuste ao responsável pela revisão. Evite integrar uma task na branch de outra. A integração é reservada ao usuário.

## Regras do produto

- Monólito modular com Django REST Framework e PostgreSQL. Apps contas, chamados, anexos, auditoria e notificacoes entram conforme o escopo. Use pt-BR em domínio, mensagens próprias, documentação, testes e commits. Preserve identificadores técnicos exigidos. Use snake_case sem acentos e PascalCase nas classes.
- Priorize o uso pelo celular. Sem frontend, microsserviços, contas individuais de funcionários, PERMISSAO_USUARIO, IDENTIDADE_EXTERNA ou HISTORICO_STATUS. Mantenha a conta institucional por órgão. Separe administrador de negócio de superusuário técnico.
- RN001 exige, para o cidadão, mesmo município da secretaria E (chamado público OU autoria própria). Busque a residência atual no servidor. Depois da mudança de município, até chamados próprios antigos ficam inacessíveis. Aplique antes de paginar, contar ou servir recursos relacionados.
- Use a proposta de MVP de cada seção quando o documento a identificar como provisória. Registre a premissa e preserve a possibilidade de revisão. Se uma decisão ausente afetar acesso, integridade ou o contrato público e não houver proposta segura, pare apenas no ponto bloqueado. Não enfraqueça a RN001.
- A auditoria começa na #16. Cada tabela de negócio posterior precisa de gatilho e testes. Não exponha dados pessoais ou segredos em logs, commits ou relatórios.

## Encerramento do lote

Confira as 20 pontas de branch e seus pais, o histórico linear desde a base registrada, a suíte final e o diff acumulado. Para uma execução nova, espere 20 commits exclusivos no intervalo entre a base inicial e a última branch. Separe entregas herdadas já integradas e qualquer desvio constatado. Confira se a principal local permaneceu intacta. Se ela avançou externamente, reporte a divergência sem reescrever a cadeia.

Deixe a última branch ativa. Entregue uma tabela por task com branch, base real do PR, SHA, testes, estado da CI e link do GitHub. Confira se as URLs são distintas. Informe a contagem de PRs abertos, integrados e pendentes, separando tarefas locais de PRs efetivamente publicados. A meta é um PR por task. Não declare 20 PRs criados sem verificar os 20 registros. Não faça merge.
