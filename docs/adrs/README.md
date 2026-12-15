# Decisões arquiteturais da Horalis (2019 a 2025)

Esta pasta guarda as 12 ADRs reconstruídas a partir do código, do histórico do git e dos rastros (`contexto/`, `docs/ARQUITETURA.md` e `docs/postmortems/`). Nenhuma foi escrita na época da decisão: cada uma registra o que as fontes provam e marca o que elas não respondem.

## Como ler uma ADR desta pasta

- **Metadados**, logo abaixo do título: `Status`, `Data` (a da decisão), `Âncora da data` e as relações com outras ADRs, com link.
- **Status:** os do curso (Proposed, Accepted, Rejected, Deprecated, Superseded). Aqui só aparecem dois: Accepted, para a decisão que continua valendo, e Superseded, para a que foi substituída por outra ADR (só a ADR-002).
- **Âncora da data:** o commit ou o rastro que sustenta a data. Quando a discussão veio antes do código, a âncora é o rastro; se há commit do mesmo dia, ele aparece ao lado (ADR-003, ADR-004, ADR-008 e ADR-012).
- **`Needs Input`:** o motivo, a alternativa ou o fato que nenhuma fonte responde. A marcação diz o que falta saber e, quando dá para apontar, quem poderia responder. Não há palpite no lugar.
- **Evidências**, a última seção: os commits (hash, data e assunto), os arquivos e os rastros em que a ADR se apoia. No texto, `caminho:linha` aponta para o arquivo no HEAD, e o trecho entre aspas é cópia literal dessa linha.
- **Divergência:** só a ADR-011 tem fontes que discordam sobre o motivo; ela registra as duas versões e diz qual adotou.

Arquivos de apoio, que não são ADRs:

- [docs/adrs/mapeamento-decisoes.md](mapeamento-decisoes.md): o mapa do histórico, com os candidatos a ADR e os descartados;
- [docs/adrs/notas-fontes.md](notas-fontes.md): inventário das fontes e os pontos em que elas não batem;
- [docs/adrs/diario-processo.md](diario-processo.md): como o trabalho foi conduzido e os erros da IA que foram pegos;
- [docs/adrs/verifica-adrs.py](verifica-adrs.py): confere as ADRs e este índice contra o repositório (`python3 docs/adrs/verifica-adrs.py`, da raiz).

## Linha do tempo

Em ordem de data da decisão. Número, data, título e status são os do título e dos metadados de cada arquivo.

| Nº | Data | Decisão | Status |
|---|---|---|---|
| ADR-001 | 2019-04-01 | [Monólito Laravel com telas em Blade](ADR-001-monolito-laravel-com-telas-em-blade.md) | Accepted |
| ADR-002 | 2019-04-02 | [Isolamento por schema por clínica](ADR-002-isolamento-por-schema-por-clinica.md) | Superseded |
| ADR-003 | 2020-02-12 | [Fila Redis com worker dedicado para lembretes](ADR-003-fila-redis-com-worker-dedicado-para-lembretes.md) | Accepted |
| ADR-004 | 2020-03-10 | [SMS via Twilio com interface de canal de lembrete](ADR-004-sms-via-twilio-com-interface-de-canal-de-lembrete.md) | Accepted |
| ADR-005 | 2021-02-17 | [API REST versionada na URL dentro do monólito](ADR-005-api-rest-versionada-na-url-dentro-do-monolito.md) | Accepted |
| ADR-006 | 2021-02-17 | [Autenticação da API com Sanctum](ADR-006-autenticacao-da-api-com-sanctum.md) | Accepted |
| ADR-007 | 2021-06-07 | [Migração da VPS para a AWS](ADR-007-migracao-da-vps-para-a-aws.md) | Accepted |
| ADR-008 | 2021-08-10 | [Anexos no S3 com URL pré-assinada](ADR-008-anexos-no-s3-com-url-pre-assinada.md) | Accepted |
| ADR-009 | 2021-08-10 | [Sessões no Redis](ADR-009-sessoes-no-redis.md) | Accepted |
| ADR-010 | 2022-05-03 | [Criptografia de campo para CPF e notas clínicas](ADR-010-criptografia-de-campo-para-cpf-e-notas-clinicas.md) | Accepted |
| ADR-011 | 2022-05-20 | [Schema único com tenant_id e escopo global](ADR-011-schema-unico-com-tenant-id-e-escopo-global.md) | Accepted |
| ADR-012 | 2023-09-12 | [WhatsApp como canal principal com fallback para SMS](ADR-012-whatsapp-como-canal-principal-com-fallback-para-sms.md) | Accepted |

## Relações entre as ADRs

Uma seta por par de ADRs com relação declarada nos metadados. A seta sai da ADR mais nova (ou dependente) e aponta para a que ela substitui, emenda ou de que depende; `relates to` vale nos dois sentidos e não tem ponta.

```mermaid
flowchart TD
    A001["ADR-001 Monólito Laravel com telas em Blade"]
    A002["ADR-002 Isolamento por schema por clínica"]
    A003["ADR-003 Fila Redis com worker dedicado para lembretes"]
    A004["ADR-004 SMS via Twilio com interface de canal de lembrete"]
    A005["ADR-005 API REST versionada na URL dentro do monólito"]
    A006["ADR-006 Autenticação da API com Sanctum"]
    A007["ADR-007 Migração da VPS para a AWS"]
    A008["ADR-008 Anexos no S3 com URL pré-assinada"]
    A009["ADR-009 Sessões no Redis"]
    A010["ADR-010 Criptografia de campo para CPF e notas clínicas"]
    A011["ADR-011 Schema único com tenant_id e escopo global"]
    A012["ADR-012 WhatsApp como canal principal com fallback para SMS"]
    A011 ==>|supersedes| A002
    A012 -->|amends| A004
    A004 -->|depends on| A003
    A006 -->|depends on| A005
    A008 -->|depends on| A007
    A009 -->|depends on| A007
    A011 -->|depends on| A010
    A001 -.-|relates to| A005
    A003 -.-|relates to| A009
    A006 -.-|relates to| A011
    A008 -.-|relates to| A009
```

| Termo | Linha | Significado |
|---|---|---|
| supersedes | grossa, com ponta | a ADR de origem substitui a de destino, que fica com status Superseded e traz `superseded by` |
| amends | contínua, com ponta | a ADR de origem altera parte da de destino, que continua valendo e traz `amended by` |
| depends on | contínua, com ponta | a ADR de origem só se sustenta com a de destino em vigor |
| relates to | pontilhada, sem ponta | as duas tratam de assuntos ligados, sem que uma mude a outra |

## Candidatos avaliados que não viraram ADR

O mapeamento do histórico levantou 34 candidatos; 12 viraram ADR e 22 ficaram de fora. A régua foi a regra dos 3 Es. O enunciado só nomeia os três termos, e o material do curso não está no repositório; a leitura abaixo é do autor, a mesma usada no mapeamento:

- **Estrutural:** muda a forma do sistema (contêineres, dados, integrações, fronteiras) e custa caro desfazer.
- **Evidente:** as fontes registram que houve uma escolha: um commit que a implementa e, de preferência, um rastro com a discussão.
- **Estável:** foi tomada para durar, não como teste, paliativo ou ajuste.

Para virar ADR o candidato precisa passar nos três. Duas regras de coerência saem daí e valem para a lista inteira:

1. **Faltar o porquê não tira ninguém; faltar o registro de que houve escolha, tira.** A ADR-007 não tem o motivo nas fontes e é ADR, porque a mudança de hospedagem está provada; o porquê fica como `Needs Input`. Já o banco e a VPS de 2019 (D2 e D3) aparecem nas fontes como coisa já pronta, sem escolha registrada.
2. **O que é parte de uma decisão registrada não vira outra ADR.** Opções recusadas, detalhes de implementação e correções ficam dentro da ADR da decisão a que pertencem (D11, D13, D14, D20, D22).

Pela regra 1, ter só commits, sem discussão em rastro, não faz ninguém falhar em evidente: o commit registra que a mudança foi feita. Quem falha em evidente é o que as fontes mostram como coisa já pronta, padrão do framework ou plano que não saiu do papel (D2 a D5).

Na tabela, **não** marca o E em que o candidato falha, com o motivo no item correspondente. As células com sim também são leitura do autor: dizem que o candidato não foi tirado por aquele E.

| # | Candidato | Estrutural | Evidente | Estável |
|---|---|---|---|---|
| D1 | Lembrete síncrono por comando no cron | **não** | sim | **não** |
| D2 | Hospedagem numa VPS única | sim | **não** | sim |
| D3 | PostgreSQL como banco | sim | **não** | sim |
| D4 | Anexos em disco local e sessão em arquivo | sim | **não** | sim |
| D5 | App com API GraphQL e microsserviço de agenda | sim | **não** | **não** |
| D6 | Sentry para erros | **não** | sim | sim |
| D7 | Upgrades do framework e do PHP | **não** | sim | sim |
| D8 | Atualizações de dependências | **não** | sim | sim |
| D9 | Formatador de código | **não** | sim | sim |
| D10 | Busca com Scout e Meilisearch | sim | sim | **não** |
| D11 | Correção do fuso dos lembretes | **não** | sim | sim |
| D12 | Timeout, tentativas e backoff dos jobs | **não** | sim | **não** |
| D13 | Remoção do canal de e-mail | **não** | sim | sim |
| D14 | Tenant da API por header e depois pelo token | **não** | sim | sim |
| D15 | Scheduler em contêiner próprio e health check | **não** | sim | sim |
| D16 | Evento de mudança de status com listeners | **não** | sim | sim |
| D17 | Extração do serviço de disponibilidade | **não** | sim | sim |
| D18 | Funcionalidades de produto | **não** | sim | sim |
| D19 | Ajustes do ambiente de desenvolvimento | **não** | sim | **não** |
| D20 | Opções recusadas na reunião de tenancy | sim | sim | **não** |
| D21 | Regras de processo | **não** | sim | sim |
| D22 | Tempo por schema no log da migração | **não** | sim | **não** |

### D1 · Lembrete por e-mail enviado de forma síncrona por comando no cron (2019)

- **O que era:** o primeiro mecanismo de lembrete: um comando agendado que buscava as consultas das próximas 24 horas e enviava os e-mails na hora.
- **Evidência:** `2187466` (2019-06-04, lembrete de consulta por email); `contexto/atas/2019-04-02-kickoff-tecnico.md:50` — "Lembretes: comando agendado no cron"; `contexto/slack/arquitetura.md:8` — "por enquanto síncrono mesmo, são 3 clínicas".
- **3 Es:** falha em **estável** e em **estrutural**. A própria fonte o apresenta como provisório, e ele foi trocado pela fila em 2020-02-12, oito meses depois. E é um comando dentro do monólito, sem contêiner, banco ou integração a mais; quem mudou a forma do sistema foi a fila com worker da [ADR-003](ADR-003-fila-redis-com-worker-dedicado-para-lembretes.md), que conta esta história no contexto. Nenhuma fonte registra alternativa discutida em 2019.

### D2 · Hospedagem numa VPS única (2019)

- **O que era:** produção inteira num servidor só, com deploy por script.
- **Evidência:** `48fa4b5` (2019-06-25, script de deploy na vps); `contexto/atas/2019-04-02-kickoff-tecnico.md:48` — "uma VPS contratada pelo Rafael"; `docs/ARQUITETURA.md:63` — "Produção roda numa única VPS".
- **3 Es:** falha em **evidente**. É estrutural, mas a ata do kickoff anota a VPS como coisa já contratada, entre os outros pontos de stack, sem escolha nem alternativa; o histórico só tem o script de deploy. É o inverso da [ADR-007](ADR-007-migracao-da-vps-para-a-aws.md): lá falta o porquê, mas a mudança está provada; aqui não há registro de que algo foi escolhido. Fica como contexto da ADR-007.

### D3 · PostgreSQL como banco

- **O que era:** o banco de dados da aplicação desde o primeiro dia.
- **Evidência:** `contexto/atas/2019-04-02-kickoff-tecnico.md:47` — "Banco: Postgres (o Rafael já deixou configurado)"; `config/database.php`.
- **3 Es:** falha em **evidente**. É estrutural e estável, mas a ata o registra como já configurado antes da reunião, não como escolha feita ou discutida nela, e o histórico não tem commit que mostre uma troca de banco. Mesmo critério do D2: o que tira o item não é a falta do motivo, é a falta de registro de uma escolha.

### D4 · Anexos em disco local e sessão em arquivo (2019)

- **O que era:** os arquivos enviados pela recepção ficavam no disco do servidor, e a sessão do painel era a padrão do framework.
- **Evidência:** `33e9bfb` (2019-06-07, upload de anexos no agendamento); `docs/ARQUITETURA.md:55` — "ficam no disco local do servidor"; `docs/ARQUITETURA.md:59` — "A sessão é a padrão do Laravel, em arquivo".
- **3 Es:** falha em **evidente**, pelo mesmo critério do D2 e do D3: nada foi escolhido. A sessão em arquivo é o padrão do framework, e `33e9bfb` só acrescenta ao `config/filesystems.php` um disco `anexos` com o driver `local`, o mesmo dos discos que já vinham no arquivo. As decisões registradas são as que desfizeram os dois, com motivo nas fontes: [ADR-008](ADR-008-anexos-no-s3-com-url-pre-assinada.md) e [ADR-009](ADR-009-sessoes-no-redis.md), que contam o estado anterior no contexto.

### D5 · App em React Native com API GraphQL e microsserviço de agenda

- **O que era:** dois planos escritos em 2019 na seção de próximos passos do documento de arquitetura.
- **Evidência:** `docs/ARQUITETURA.md:69` — "App do paciente em React Native, consumindo uma API GraphQL."; `docs/ARQUITETURA.md:70` — "Separar a agenda num microsserviço em 2020"; `fd9a487` (2019-06-14, documentação da arquitetura), o único commit do histórico da aplicação cujo diff traz a palavra graphql (`git log -i -G graphql`).
- **3 Es:** falha em **evidente** e em **estável**. É uma intenção, não uma decisão: nunca foi implementada, e nenhum outro rastro a discute. Também não cabe como ADR com status Rejected, porque nenhuma fonte registra que alguém a rejeitou; em 2021 a API nasceu em REST sem que as fontes expliquem a mudança de plano, o que está como `Needs Input` na [ADR-005](ADR-005-api-rest-versionada-na-url-dentro-do-monolito.md). A agenda segue dentro do monólito (`app/Agenda/Disponibilidade.php`).

### D6 · Sentry para erros

- **O que era:** a integração que envia as exceções da aplicação para o Sentry.
- **Evidência:** `2bc64ae` (2019-09-10, sentry); `config/sentry.php`; `docs/postmortems/2022-04-12-deploy-travado.md:31` — "Sentry para erros."; menções de uso em `contexto/slack/arquitetura.md:140`, `contexto/slack/arquitetura.md:147`, `docs/postmortems/2022-04-12-deploy-travado.md:41`, `docs/postmortems/2022-04-12-deploy-travado.md:49`, `docs/postmortems/2022-04-12-deploy-travado.md:65` e `docs/postmortems/2022-04-12-deploy-travado.md:84`.
- **3 Es:** falha em **estrutural**. É uma integração externa, e por isso é o descartado mais perto da linha. Fica fora porque não custa caro desfazer: nenhum dado nem fluxo do produto passa por ela, e o commit são quatro arquivos, com quatro linhas em `app/Exceptions/Handler.php`. As fontes têm o commit e menções de uso; nenhuma dá motivo nem alternativa, o que não é o que tira o item (regra 1). A [ADR-004](ADR-004-sms-via-twilio-com-interface-de-canal-de-lembrete.md), que também é integração externa, está no fluxo principal do produto, o lembrete.

### D7 · Upgrades do framework e do PHP e `composer.lock` versionado

- **O que era:** as trocas de versão do Laravel (6, 8, 9 e 10) e do PHP ao longo dos anos.
- **Evidência:** `5f57d55` (2019-12-10, upgrade pro laravel 6 + php 7.4); `2069974` (2021-01-12, chore: upgrade para laravel 8 e php 8.0); `9cae2ef` (2022-09-13, chore: upgrade para laravel 9 e php 8.1); `40d1dc9` (2023-07-11, chore: upgrade para laravel 10 e php 8.2); `contexto/slack/arquitetura.md:156` — "nada, só dependência. e o composer.lock vai passar a ser versionado".
- **3 Es:** falha em **estrutural**. É manutenção de rotina: o framework e a linguagem continuam os mesmos da [ADR-001](ADR-001-monolito-laravel-com-telas-em-blade.md), só em versão mais nova, e a citação acima é a resposta do CTO à pergunta se a API mudava para fora.

### D8 · Atualizações de dependências

- **O que era:** commits que só sobem versões de pacotes.
- **Evidência:** `eb3dad3` (2020-06-10, atualiza dependencias); `70b1928` (2021-12-07, chore: atualiza dependências); `30f1859` (2022-12-06, chore: atualiza dependências); `4e03756` (2024-09-24, chore(deps): sentry-laravel 4).
- **3 Es:** falha em **estrutural**. Rotina, como o D7: nenhum deles troca um componente por outro.

### D9 · Formatador de código: php-cs-fixer e depois Pint

- **O que era:** a ferramenta que padroniza o estilo do código, trocada em 2023.
- **Evidência:** `d747518` (2019-04-25, php-cs-fixer no projeto); `d179407` (2023-01-10, chore: troca php-cs-fixer pelo pint); `97ab0bf` (2023-01-10, style: aplica o pint em todo o código); `contexto/slack/geral.md:49` — "troquei o php-cs-fixer pelo Pint".
- **3 Es:** falha em **estrutural**. É o candidato mais bem documentado dos que ficaram de fora, com aviso no Slack e commit grande, e por isso mesmo serve de teste da régua: estar registrado não basta. A troca muda como o código é formatado, não como o sistema é montado nem como roda.

### D10 · Busca com Laravel Scout e Meilisearch (prova de conceito)

- **O que era:** um buscador em contêiner próprio para a busca de pacientes por nome, testado em 2023 e retirado.
- **Evidência:** `a08461f` (2023-05-16, feat: busca de pacientes com scout (poc)); `0494bd3` (2023-05-16, chore: meilisearch no compose); `8629f57` (2023-05-18, feat: indexa pacientes no meilisearch); os três reverts `a9de541`, `307e564` e `c99efbb`, de 2023-06-06; `contexto/slack/geral.md:71` — "ok, mas é teste. duas semanas e a gente decide"; `contexto/slack/geral.md:76` — "resultado do teste da busca: não compensou"; `contexto/slack/geral.md:77` — "é mais um serviço pra manter".
- **3 Es:** falha em **estável**. Seria estrutural (um buscador com índice próprio, mais um serviço para manter) e é evidente (há discussão, motivo e reverts), mas foi anunciado como teste com prazo e desfeito três semanas depois; o HEAD não guarda nada dele. Uma ADR com status Rejected foi considerada e recusada: o que as fontes registram é o resultado de um experimento, e o enunciado veta ADR, em qualquer status, para o que não é matéria de ADR. Este índice é o lugar onde o teste fica registrado.

### D11 · Correção do fuso dos lembretes

- **O que era:** os lembretes saíam três horas adiantados porque a comparação de horário era feita em UTC.
- **Evidência:** `81c9949` (2022-11-08, fix: lembretes saindo 3h adiantados); `contexto/slack/geral.md:30` — "a comparação de horário tá sendo feita em UTC".
- **3 Es:** falha em **estrutural**. É correção de bug: devolve o comportamento que já era o esperado, sem escolha entre opções. O bug veio da reescrita do comando na unificação dos schemas (pergunta em `contexto/slack/geral.md:32`, confirmação em `contexto/slack/geral.md:33`) e por isso aparece como consequência negativa da [ADR-011](ADR-011-schema-unico-com-tenant-id-e-escopo-global.md).

### D12 · Ajuste de timeout, tentativas e backoff dos jobs

- **O que era:** novos valores para os parâmetros do job de lembrete e do worker, depois de uma instabilidade do provedor de SMS.
- **Evidência:** `83763e2` (2024-03-12, chore: ajusta timeout, tries e backoff dos jobs); `contexto/slack/arquitetura.md:164` — "vou ajustar no `EnviarLembreteAgendamento`".
- **3 Es:** falha em **estrutural** e em **estável**. Está bem registrado, mas é ajuste de valores, o que a própria definição de estável exclui: o commit mexe em seis linhas de um job e uma do compose, e se desfaz do mesmo jeito. A fila e o worker continuam os da [ADR-003](ADR-003-fila-redis-com-worker-dedicado-para-lembretes.md), que cita o episódio como fato posterior.

### D13 · Remoção do canal de e-mail dos lembretes

- **O que era:** o arquivo do canal de e-mail foi apagado em 2023.
- **Evidência:** `5b4aca3` (2023-12-05, chore: remove canal de e-mail dos lembretes); `16d93d2` (2023-09-12, feat: whatsapp como canal principal com fallback para sms).
- **3 Es:** falha em **estrutural**. É limpeza de código que já não era usado: desde `16d93d2` a fábrica de canais (`app/Lembretes/FabricaDeCanais.php`) só monta WhatsApp e SMS, e `5b4aca3` apaga um arquivo de 31 linhas. Nenhum rastro comenta a remoção. Fica como consequência na [ADR-004](ADR-004-sms-via-twilio-com-interface-de-canal-de-lembrete.md) e na [ADR-012](ADR-012-whatsapp-como-canal-principal-com-fallback-para-sms.md), com `Needs Input` (regra 2).

### D14 · Tenant da API pelo header `X-Clinica`, depois pelo dono do token

- **O que era:** como a API descobre de qual clínica é a requisição: primeiro por um header com o slug da clínica, depois pelo paciente dono do token.
- **Evidência:** `e75f608` (2021-03-04, feat(api): login do paciente por token); `827b1b7` (2022-06-28, refactor: remove schema por clínica); `9356b12` (2022-07-12, fix(api): tenant identificado pelo dono do token); `contexto/slack/arquitetura.md:95`.
- **3 Es:** falha em **estrutural**, tomado como decisão à parte. É o mecanismo de duas decisões já registradas (regra 2): o header saiu da conversa da [ADR-006](ADR-006-autenticacao-da-api-com-sanctum.md), e a troca pelo dono do token é efeito da [ADR-011](ADR-011-schema-unico-com-tenant-id-e-escopo-global.md), entregue num commit de correção. As duas ADRs contam essa história; uma terceira repetiria as duas.

### D15 · Scheduler em contêiner próprio e rota de health check

- **O que era:** um serviço de agendador separado no compose e uma rota para verificação de saúde.
- **Evidência:** `d93c79b` (2021-06-15, feat(infra): scheduler em contêiner próprio); `3f8c39d` (2021-06-22, feat: rota de health check); no HEAD, `docker-compose.yml:45` e `docker-compose.yml:46` — "command: php artisan schedule:work".
- **3 Es:** falha em **estrutural**. `d93c79b` acrescenta um serviço que sobe a mesma imagem da aplicação com outro comando, o agendador do framework: não entra tecnologia, banco nem integração nova. É a diferença para a [ADR-003](ADR-003-fila-redis-com-worker-dedicado-para-lembretes.md), que trouxe o Redis junto com o worker, e para o D10, que trouxe um buscador. `3f8c39d` é uma rota em `routes/web.php`. Nenhum rastro comenta os dois commits; a [ADR-007](ADR-007-migracao-da-vps-para-a-aws.md) deixa como `Needs Input` se eles têm ligação com a migração.

### D16 · Evento de mudança de status com listeners

- **O que era:** o agendamento passou a disparar um evento quando muda de status, e listeners reagem a ele (registro em log, aviso da lista de espera).
- **Evidência:** `8aad4ed` (2022-10-04, feat: evento de mudança de status do agendamento); `9c5c3ab` (2022-10-06, feat: listener registra mudanças de status no log); `3f24942` (2023-11-14, feat: avisa a lista de espera quando um agendamento é cancelado).
- **3 Es:** falha em **estrutural**. É desenho interno de uma funcionalidade, dentro do monólito: não cria contêiner, dado compartilhado nem fronteira. Nenhum rastro o discute.

### D17 · Extração do serviço de disponibilidade

- **O que era:** o cálculo dos horários livres saiu dos controllers para uma classe própria, usada pelo painel e pela API.
- **Evidência:** `e3b2252` (2025-01-21, refactor: extrai disponibilidade da agenda para um serviço); `a09664a` (2025-01-23, test: serviço de disponibilidade); `8cd4f7d` (2025-02-18, refactor(api): horários livres usam o serviço de disponibilidade).
- **3 Es:** falha em **estrutural**. É refatoração interna, como os próprios commits se chamam: o código mudou de lugar dentro do mesmo contêiner. Nenhum rastro registra discussão. Mesmo critério do D16.

### D18 · Funcionalidades de produto

- **O que era:** teleconsulta, status faltou e realizado, convênio, lista de espera, reagendamento pelo app e relatório de faltas.
- **Evidência:** `e28ebbc` (2020-03-24, teleconsulta: link no agendamento); `fc66a73` (2020-10-07, status faltou e realizado); `bc6e413` (2022-04-11, feat: convênio no agendamento); `7af58ab` (2023-08-08, feat: lista de espera); `09c6423` (2024-01-16, feat(api): reagendamento pelo app); `da7e7f6` (2024-02-06, feat: comando de relatório de faltas).
- **3 Es:** falha em **estrutural**. São funcionalidades: cada commit acrescenta coluna, tela, rota ou comando dentro da estrutura que já existia. Dizem o que o sistema faz, não como ele é montado.

### D19 · Ajustes do ambiente de desenvolvimento

- **O que era:** mudanças no compose e no Docker de desenvolvimento: versões do Postgres e do Redis, saída do mailhog, entrypoint que espera o banco, S3Mock no lugar do MinIO, banco de testes e imagens com tag fixa.
- **Evidência:** `ea99585` (2022-01-18, chore(infra): postgres 13 no compose); `3962b4f` (2023-04-11, chore(infra): redis 7 e postgres 15); `c83bd4a` (2024-05-14, chore(infra): postgres 16); `9ca4b39` (2024-06-11, chore: remove mailhog do compose); `eff7ee9` (2025-03-11, chore(infra): entrypoint aguarda o postgres e roda migrations); `23ac85a` (2025-07-08, chore(infra): bucket criado na subida do s3 local); `5bedfc9` (2025-10-14, chore: testes usam o banco horalis_test); `989d7cc` (2025-11-18, chore: imagens do compose com tag fixa).
- **3 Es:** falha em **estrutural** e em **estável**. São ajustes, o que a definição de estável exclui, e nenhum acrescenta tecnologia, dado ou integração: trocam versão, imagem ou script de subida de serviços que já existiam, e `9ca4b39` tira o mailhog do compose e manda o e-mail local para o log. A troca do MinIO pelo S3Mock, por exemplo, mantém o mesmo armazenamento S3 da [ADR-008](ADR-008-anexos-no-s3-com-url-pre-assinada.md).

### D20 · Opções recusadas na reunião de tenancy

- **O que era:** as três saídas que a reunião de 2022-05-20 avaliou e recusou: migrations em paralelo por schema, um banco por clínica e schema único com Row Level Security.
- **Evidência:** `contexto/atas/2022-05-20-reuniao-tenancy.md:23` — "Manter um schema por clínica, rodando as migrations em paralelo por schema"; `contexto/atas/2022-05-20-reuniao-tenancy.md:29` — "Um banco por clínica"; `contexto/atas/2022-05-20-reuniao-tenancy.md:35` — "Schema único com Row Level Security (RLS) do Postgres".
- **3 Es:** falha em **estável**. Um banco por clínica ou RLS seriam estruturais, mas nenhuma das três opções chegou a valer nem tem commit que a implemente. São as opções consideradas de uma decisão só (regra 2), a [ADR-011](ADR-011-schema-unico-com-tenant-id-e-escopo-global.md), onde estão com o motivo de cada recusa. Uma ADR para cada uma partiria uma decisão em quatro.

### D21 · Regras de processo

- **O que era:** combinados de trabalho do time: deploy fora do horário comercial, nada de deploy na sexta à tarde, prefixo no nome das branches e revisão de código.
- **Evidência:** `docs/postmortems/2022-04-12-deploy-travado.md:81` — "Janela de deploy fora do horário comercial"; `contexto/slack/arquitetura.md:40` — "sexta 15h30? nem pensar"; `contexto/slack/arquitetura.md:109`; `contexto/atas/2019-04-02-kickoff-tecnico.md:51` — "revisão de código entre Rafael e Juliana".
- **3 Es:** falha em **estrutural**. São regras sobre como o time trabalha, não sobre a forma do sistema: nenhuma delas tem commit, porque nenhuma muda o código.

### D22 · Tempo de cada schema no log da migração

- **O que era:** uma das ações do postmortem de 2022: o comando que migrava schema por schema passou a registrar quanto tempo cada um levava.
- **Evidência:** `d2bbdab` (2022-04-20, chore: tenants:migrate registra no log o tempo de cada schema); `docs/postmortems/2022-04-12-deploy-travado.md:82` — "Registrar o tempo de cada schema no log do `tenants:migrate`".
- **3 Es:** falha em **estrutural** e em **estável**. É um paliativo de nove linhas de log, e perdeu o objeto dois meses depois, quando `827b1b7` (2022-06-28, refactor: remove schema por clínica) apagou o comando (`app/Console/Commands/TenantsMigrate.php`, só no histórico). A resposta estrutural ao mesmo incidente é a [ADR-011](ADR-011-schema-unico-com-tenant-id-e-escopo-global.md).
