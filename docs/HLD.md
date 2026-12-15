# HLD da Horalis: o sistema como está no HEAD

Retrato da arquitetura no HEAD do repositório, conferido no código. Não é histórico: o que mudou e por quê está nas ADRs, em [adrs/README.md](adrs/README.md).

Como ler:

- `caminho:linha` aponta para o arquivo no HEAD, onde a afirmação pode ser conferida.
- O repositório só contém o ambiente de desenvolvimento. O que se sabe da produção vem dos rastros e fica separado, na subseção [Produção: o que só os rastros dizem](#produção-o-que-só-os-rastros-dizem).
- O documento saiu da leitura do código e foi conferido com a aplicação rodando no ambiente de desenvolvimento em 2026-12-15 (PHP 8.2.34 no contêiner `app`): suíte de testes, `php artisan route:list`, `php artisan schedule:list` e chamadas HTTP sem autenticação. O que foi e o que não foi exercitado está no último item de [Riscos](#riscos).

## Objetivo técnico

A Horalis é um SaaS de agendamento para clínicas com três frentes, todas no mesmo código:

- um painel web para a equipe da clínica, com agenda, agendamentos, pacientes, anexos, profissionais e lista de espera (`routes/web.php:21`);
- uma API REST para o app do paciente, que consulta horários, marca, reagenda e cancela (`routes/api.php:8`). O app não está no repositório; aqui ele é só o cliente da API;
- lembretes automáticos de consulta, enfileirados por um comando agendado (`app/Console/Kernel.php:15`).

O que o código mostra como objetivo técnico:

- atender várias clínicas (tenants) num banco só, sem que uma veja os dados da outra: [ADR-011](adrs/ADR-011-schema-unico-com-tenant-id-e-escopo-global.md);
- guardar CPF e notas clínicas criptografados no banco: [ADR-010](adrs/ADR-010-criptografia-de-campo-para-cpf-e-notas-clinicas.md);
- enviar os lembretes fora da requisição, com um segundo canal quando o primeiro falha: [ADR-003](adrs/ADR-003-fila-redis-com-worker-dedicado-para-lembretes.md) e [ADR-012](adrs/ADR-012-whatsapp-como-canal-principal-com-fallback-para-sms.md);
- não depender do disco nem da memória de uma instância da aplicação: anexos no S3 ([ADR-008](adrs/ADR-008-anexos-no-s3-com-url-pre-assinada.md)) e sessões no Redis ([ADR-009](adrs/ADR-009-sessoes-no-redis.md)).

## Arquitetura geral

Um monólito em PHP 8.2 com Laravel 10 (`composer.json:7`, `composer.json:9`), com telas renderizadas no servidor em Blade (`resources/views/layouts/painel.blade.php:1`) e a API no mesmo código: [ADR-001](adrs/ADR-001-monolito-laravel-com-telas-em-blade.md) e [ADR-005](adrs/ADR-005-api-rest-versionada-na-url-dentro-do-monolito.md). A mesma imagem (`docker/Dockerfile:3`) roda em três papéis: servidor web (PHP-FPM), worker da fila e agendador.

### Ambiente de desenvolvimento (o que está no repositório)

O `docker-compose.yml` define sete serviços. Não há outro arquivo de orquestração no HEAD.

| Serviço | Imagem | Papel | Fala com |
|---|---|---|---|
| `nginx` | `nginx:1.27.5-alpine` (`docker-compose.yml:12`) | Entrada HTTP, porta 8080 do host (`docker-compose.yml:14`). Serve os arquivos de `public/` (`docker-compose.yml:16`) e repassa o resto ao PHP (`docker/nginx/default.conf:14`) | `app`, por FastCGI na porta 9000 (`docker/nginx/default.conf:21`) |
| `app` | `horalis-app:dev`, construída de `docker/Dockerfile` (`docker-compose.yml:25`) sobre `php:8.2.34-fpm-bookworm` | PHP-FPM com o painel e a API (`docker/Dockerfile:26`). Na subida espera o banco e roda `migrate` e `db:seed` (`docker/entrypoint.sh:12`, `docker/entrypoint.sh:13`) | `postgres`, `redis` e `s3` (`docker-compose.yml:28`, `docker-compose.yml:30`, `docker-compose.yml:32`) |
| `worker` | a mesma do `app` (`docker-compose.yml:2`) | Consome as filas `notificacoes` e `default` com `php artisan queue:work` (`docker-compose.yml:42`) e envia os lembretes | `redis` (fila), `postgres` e, quando os drivers reais estão ligados, WhatsApp Cloud API e Twilio |
| `scheduler` | a mesma do `app` | Roda `php artisan schedule:work` (`docker-compose.yml:46`), que dispara o comando dos lembretes a cada 10 minutos | `postgres` (leitura), `redis` (trava e fila) |
| `postgres` | `postgres:16.15-alpine` (`docker-compose.yml:49`) | Banco `horalis` (`docker-compose.yml:51`), com volume nomeado (`docker-compose.yml:55`). Um script de inicialização cria o banco `horalis_test` (`docker/postgres/criar-banco-testes.sql:1`) | ninguém; é acessado por `app`, `worker` e `scheduler` |
| `redis` | `redis:7.2.16-alpine` (`docker-compose.yml:64`) | Fila, cache e sessões (`.env.example:19`, `.env.example:21`, `.env.example:22`). Sem volume (`docker-compose.yml:63`) | ninguém; é acessado por `app`, `worker` e `scheduler` |
| `s3` | `adobe/s3mock:4.7.0` (`docker-compose.yml:72`) | Faz o papel do S3 no desenvolvimento, com o bucket `horalis-anexos` criado na subida (`docker-compose.yml:74`) e a porta 9090 no host (`docker-compose.yml:76`) | ninguém; recebe o upload do `app` (`.env.example:38`) e o download direto do navegador (`.env.example:39`) |

`worker` e `scheduler` só sobem depois que o `app` fica saudável (`docker-compose.yml:8`), ou seja, depois das migrations. Os três leem o mesmo `.env`, montado como volume (`docker-compose.yml:5`).

```mermaid
flowchart LR
    recepcao["Equipe da clínica (navegador)"]
    paciente["App do paciente (cliente da API, fora do repositório)"]
    subgraph dev["docker-compose.yml (desenvolvimento)"]
        nginx["nginx"]
        app["app (PHP-FPM, Laravel)"]
        worker["worker (queue:work)"]
        scheduler["scheduler (schedule:work)"]
        postgres[("postgres")]
        redis[("redis")]
        s3[("s3 (S3Mock)")]
    end
    whatsapp["WhatsApp Cloud API"]
    twilio["Twilio (SMS)"]
    sentry["Sentry"]
    recepcao -->|"HTTP, porta 8080"| nginx
    paciente -->|"HTTP, /api/v1"| nginx
    nginx -->|"FastCGI, porta 9000"| app
    app -->|"SQL"| postgres
    app -->|"sessão, cache"| redis
    app -->|"upload, API S3"| s3
    recepcao -->|"download por URL temporária, porta 9090"| s3
    scheduler -->|"SQL"| postgres
    scheduler -->|"trava e fila"| redis
    worker -->|"fila"| redis
    worker -->|"SQL"| postgres
    worker -.->|"HTTPS, desligado por padrão"| whatsapp
    worker -.->|"HTTPS, desligado por padrão"| twilio
    app -.->|"HTTPS, sem DSN por padrão"| sentry
    worker -.->|"HTTPS, sem DSN por padrão"| sentry
    scheduler -.->|"HTTPS, sem DSN por padrão"| sentry
```

As linhas pontilhadas são integrações que o código tem, mas que o `.env.example` deixa desligadas.

### Sistemas externos, como o código os integra

| Sistema | Onde está no código | Estado com o `.env.example` |
|---|---|---|
| WhatsApp Cloud API (Meta) | Chamada HTTP a `graph.facebook.com` em `app/Lembretes/Canais/WhatsAppCloud.php:27`; configuração em `config/lembretes.php:9` | Desligado: `LEMBRETES_WHATSAPP_DRIVER=log` (`.env.example:45`) faz o lembrete ir para o log (`app/Lembretes/FabricaDeCanais.php:29`) |
| Twilio (SMS) | Chamada HTTP a `api.twilio.com` em `app/Lembretes/Canais/SmsTwilio.php:31`; configuração em `config/lembretes.php:17` | Desligado: `LEMBRETES_SMS_DRIVER=log` (`.env.example:50`) |
| Armazenamento S3 | Disco `s3` em `config/filesystems.php:47`, fixo no código dos anexos (`app/Anexos/ArmazenamentoAnexos.php:14`, `app/Anexos/ArmazenamentoAnexos.php:28`, `app/Anexos/ArmazenamentoAnexos.php:54`); pacote `league/flysystem-aws-s3-v3` (`composer.json:12`). O disco padrão do framework continua `local` (`.env.example:20`, `config/filesystems.php:16`), mas nenhum código da aplicação o usa | Aponta para o serviço `s3` do compose (`.env.example:38`), não para a AWS |
| Sentry | Pacote `sentry/sentry-laravel` (`composer.json:14`); captura de exceções em `app/Exceptions/Handler.php:28`; `config/sentry.php:11` | Desligado: DSN vazio (`.env.example:55`) |
| App do paciente | Cliente de `routes/api.php`; o código do app não está no repositório | Não se aplica |

O que não existe no código: envio de e-mail (nenhum uso de `Mail` nem classe de e-mail em `app/`; `MAIL_MAILER=log` em `.env.example:30`), broadcast (o provider está comentado em `config/app.php:174`), busca externa e webhooks de entrada (`routes/api.php` e `routes/web.php` não têm rota para isso).

### Produção: o que só os rastros dizem

O HEAD não tem script de deploy, pipeline, nem definição de infraestrutura (Terraform, CloudFormation, manifestos ou compose de produção). Os scripts de deploy que o histórico teve foram removidos em `cad4e26`, e a mudança de hospedagem está na [ADR-007](adrs/ADR-007-migracao-da-vps-para-a-aws.md). Nada desta subseção pode ser conferido no código; cada linha é o que um rastro afirmou na data indicada, e nenhum rastro posterior a março de 2024 fala da infraestrutura de produção.

| O que o rastro afirma | Rastro e data |
|---|---|
| Aplicação e worker rodam na AWS, com RDS e ElastiCache | `contexto/slack/arquitetura.md:105` (2021-06-07) |
| Duas instâncias da aplicação atrás de um balanceador | `contexto/slack/arquitetura.md:131` (2021-08-18) e `docs/postmortems/2022-04-12-deploy-travado.md:28`, em documento datado em `docs/postmortems/2022-04-12-deploy-travado.md:4` (2022-04-14) |
| Bucket S3 com bloqueio de acesso público e criptografia, e uma role da aplicação só com put e get | `contexto/slack/arquitetura.md:123` (2021-08-10), pronto em produção em `contexto/slack/arquitetura.md:127` (2021-08-12) |
| Postgres gerenciado (RDS), uma instância | `docs/postmortems/2022-04-12-deploy-travado.md:27`, mesmo documento de 2022-04-14 |
| Um contêiner de worker para as filas | `docs/postmortems/2022-04-12-deploy-travado.md:29`, mesmo documento |
| Redis gerenciado (ElastiCache) para fila e sessões | `docs/postmortems/2022-04-12-deploy-travado.md:30`, mesmo documento |
| Sentry em uso para erros | `docs/postmortems/2022-04-12-deploy-travado.md:31`, mesmo documento |
| Existe um ambiente de staging | `contexto/slack/arquitetura.md:154` (2023-07-05) |
| O RDS continuava em uso | `contexto/slack/arquitetura.md:159` (2024-02-07) |
| O Twilio estava em uso em produção | `contexto/slack/arquitetura.md:162` (2024-03-12) |
| O WhatsApp é o canal principal em todas as clínicas | `contexto/slack/geral.md:85` (2023-09-12) |
| 380 clínicas em abril de 2022 | `docs/postmortems/2022-04-12-deploy-travado.md:18`, mesmo documento de 2022-04-14 |
| 900 clínicas ativas | `contexto/slack/geral.md:125` (2025-02-03) |

No desenvolvimento, o S3Mock, o Postgres e o Redis em contêiner e os drivers `log` ficam no lugar desses serviços. Não são a produção, e a produção acima não está no repositório.

## Componentes

Todos dentro do monólito, em `app/`.

| Componente | Onde | O que faz |
|---|---|---|
| Painel web | `app/Http/Controllers/AgendaController.php`, `app/Http/Controllers/AgendamentoController.php`, `app/Http/Controllers/PacienteController.php`, `app/Http/Controllers/AnexoController.php`, `app/Http/Controllers/ProfissionalController.php`, `app/Http/Controllers/ListaEsperaController.php`, `app/Http/Controllers/Auth/LoginController.php`; telas em `resources/views/` | Telas da equipe da clínica, com login por sessão |
| API v1 | `app/Http/Controllers/Api/V1/AuthController.php`, `app/Http/Controllers/Api/V1/HorarioController.php`, `app/Http/Controllers/Api/V1/AgendamentoController.php`; formato de saída em `app/Http/Resources/AgendamentoResource.php` | API JSON do app do paciente, versionada na URL: [ADR-005](adrs/ADR-005-api-rest-versionada-na-url-dentro-do-monolito.md). Autenticação por token: [ADR-006](adrs/ADR-006-autenticacao-da-api-com-sanctum.md) |
| Tenancy | `app/Tenancy/TenantContext.php`, `app/Tenancy/TenantScope.php`, `app/Tenancy/BelongsToTenant.php`, `app/Http/Middleware/IdentificarTenant.php` | Guarda a clínica da requisição e filtra as consultas por `tenant_id`: [ADR-011](adrs/ADR-011-schema-unico-com-tenant-id-e-escopo-global.md) |
| Agenda | `app/Agenda/Disponibilidade.php` | Horários livres (`app/Agenda/Disponibilidade.php:17`), conflito de horário (`app/Agenda/Disponibilidade.php:61`) e dia bloqueado por feriado ou bloqueio (`app/Agenda/Disponibilidade.php:72`). Usado pelo painel e pela API |
| Lembretes | `app/Console/Commands/EnfileirarLembretes.php`, `app/Jobs/EnviarLembreteAgendamento.php`, `app/Lembretes/CanalLembrete.php`, `app/Lembretes/CanalComFallback.php`, `app/Lembretes/FabricaDeCanais.php`, `app/Lembretes/Canais/WhatsAppCloud.php`, `app/Lembretes/Canais/SmsTwilio.php`, `app/Lembretes/Canais/LogCanal.php` | Enfileira e envia os lembretes. A interface de canal vem da [ADR-004](adrs/ADR-004-sms-via-twilio-com-interface-de-canal-de-lembrete.md); a ordem WhatsApp e depois SMS, da [ADR-012](adrs/ADR-012-whatsapp-como-canal-principal-com-fallback-para-sms.md); a fila e o worker, da [ADR-003](adrs/ADR-003-fila-redis-com-worker-dedicado-para-lembretes.md) |
| Anexos | `app/Anexos/ArmazenamentoAnexos.php` | Grava o arquivo no disco `s3` e gera a URL temporária de download: [ADR-008](adrs/ADR-008-anexos-no-s3-com-url-pre-assinada.md) |
| Criptografia | casts em `app/Models/Paciente.php:36` e `app/Models/Agendamento.php:52`; `app/Criptografia/HashCpf.php` | Criptografia de campo e hash de busca do CPF: [ADR-010](adrs/ADR-010-criptografia-de-campo-para-cpf-e-notas-clinicas.md) |
| Evento de status | `app/Events/AgendamentoStatusAlterado.php`, `app/Listeners/RegistrarMudancaDeStatus.php`, `app/Listeners/AvisarListaEspera.php`, registrados em `app/Providers/EventServiceProvider.php:24` | As trocas de status do painel e da API passam por `app/Models/Agendamento.php:75` e disparam o evento (`app/Models/Agendamento.php:86`). Os dois listeners rodam na própria requisição (nenhum implementa `ShouldQueue`). Um registra a mudança no log. O outro só age quando o novo status é cancelado (`app/Listeners/AvisarListaEspera.php:16`): marca todas as entradas ainda não avisadas da lista de espera daquele dia, do mesmo profissional ou sem profissional definido, e escreve no log (`app/Listeners/AvisarListaEspera.php:32`, `app/Listeners/AvisarListaEspera.php:34`) |
| Comandos de console | `app/Console/Commands/` | Ver [Interfaces públicas](#interfaces-públicas) |

Testes automatizados (`tests/`): 60 testes, de feature e de unidade, que cobrem painel, API, isolamento entre clínicas, criptografia, agenda, lembretes e relatório de faltas. Rodam com fila síncrona e o banco `horalis_test` (`phpunit.xml:24`, `phpunit.xml:26`), sem chamar o WhatsApp, o Twilio ou um S3 de verdade (`phpunit.xml:30`, `phpunit.xml:31`, `tests/Feature/Painel/AnexoTest.php:18`). Em 2026-12-15 os 60 passaram (161 asserções) no contêiner `app`, com `docker compose exec -T app php artisan test`.

## Fluxo de requisição

### Requisição do painel

1. O navegador chega ao `nginx`, que entrega os arquivos estáticos e manda o resto para `public/index.php` no `app` (`docker/nginx/default.conf:14`, `docker/nginx/default.conf:21`).
2. O grupo de middlewares `web` (`app/Http/Kernel.php:56`, aplicado em `app/Providers/RouteServiceProvider.php:36`) abre a sessão (`app/Http/Kernel.php:59`), que fica no Redis (`config/session.php:21`), e confere o token CSRF (`app/Http/Kernel.php:61`).
3. O middleware `auth` (`routes/web.php:21`) exige usuário na sessão; sem ele, redireciona para o login (`app/Http/Middleware/Authenticate.php:15`). O login confere e-mail e senha (`app/Http/Controllers/Auth/LoginController.php:26`) e regenera a sessão (`app/Http/Controllers/Auth/LoginController.php:32`). O guard é o `web`, por sessão, sobre o model `User` (`config/auth.php:42`, `config/auth.php:67`).
4. O middleware `tenant` (`app/Http/Kernel.php:91`) lê o `tenant_id` do usuário logado, carrega a clínica e a guarda no contexto da requisição (`app/Http/Middleware/IdentificarTenant.php:21`, `app/Http/Middleware/IdentificarTenant.php:25`). Sem usuário responde 401; sem clínica, 403 (`app/Http/Middleware/IdentificarTenant.php:19`, `app/Http/Middleware/IdentificarTenant.php:23`). O contexto é um singleton do contêiner da aplicação (`app/Providers/AppServiceProvider.php:17`).
5. O controller consulta os models. Todo model com a trait `BelongsToTenant` recebe o escopo global (`app/Tenancy/BelongsToTenant.php:13`), que acrescenta o filtro por `tenant_id` quando há clínica no contexto (`app/Tenancy/TenantScope.php:15`, `app/Tenancy/TenantScope.php:16`). Exemplo: a consulta da agenda em `app/Http/Controllers/AgendaController.php:24` não cita a clínica e sai filtrada. Na criação, a trait preenche o `tenant_id` (`app/Tenancy/BelongsToTenant.php:19`).
6. A resposta é uma tela Blade (`app/Http/Controllers/AgendaController.php:30`) ou um redirecionamento.

Anexo: o upload passa pelo `app`, que grava no disco `s3` (`app/Anexos/ArmazenamentoAnexos.php:28`). O download não passa: o `app` responde com um redirecionamento para uma URL temporária de 10 minutos (`app/Http/Controllers/AnexoController.php:30`, `app/Anexos/ArmazenamentoAnexos.php:16`), e o navegador baixa direto do armazenamento.

### Requisição da API v1

1. Login: `POST /api/v1/auth/token` (`routes/api.php:9`) recebe e-mail, senha e o slug da clínica (`app/Http/Controllers/Api/V1/AuthController.php:20`). O controller acha a clínica pelo slug (`app/Http/Controllers/Api/V1/AuthController.php:24`), define o contexto (`app/Http/Controllers/Api/V1/AuthController.php:27`), procura o paciente por e-mail já dentro do escopo (`app/Http/Controllers/Api/V1/AuthController.php:30`), confere a senha (`app/Http/Controllers/Api/V1/AuthController.php:32`) e emite um token do Sanctum (`app/Http/Controllers/Api/V1/AuthController.php:36`). Quem autentica aqui é o model `Paciente` (`app/Models/Paciente.php:13`), não o `User`.
2. Demais chamadas: o app manda o token no cabeçalho `Authorization`, tipo Bearer (`app/Http/Controllers/Api/V1/AuthController.php:40`). O grupo `api` aplica o limite de requisições descrito em [Escalabilidade](#escalabilidade); as rotas exigem `auth:sanctum` e `tenant` (`routes/api.php:11`).
3. A clínica vem do dono do token: o mesmo middleware `tenant` lê o `tenant_id` do paciente autenticado (`app/Http/Middleware/IdentificarTenant.php:21`). O app não informa a clínica nessas chamadas. Coberto por `tests/Feature/Tenancy/IdentificarTenantTest.php:32`.
4. Os controllers trabalham a partir do paciente do token (`app/Http/Controllers/Api/V1/AgendamentoController.php:22`, `app/Http/Controllers/Api/V1/AgendamentoController.php:85`) e dentro do escopo da clínica.
5. Na marcação (`POST /api/v1/agendamentos`), o controller abre uma transação e trava a linha do profissional (`app/Http/Controllers/Api/V1/AgendamentoController.php:51`, `app/Http/Controllers/Api/V1/AgendamentoController.php:52`), recusa o horário ocupado ou fora da agenda, cria o agendamento (`app/Http/Controllers/Api/V1/AgendamentoController.php:65`) e, num reagendamento, cancela o anterior (`app/Http/Controllers/Api/V1/AgendamentoController.php:75`).

### Lembretes

```mermaid
sequenceDiagram
    participant S as scheduler
    participant C as lembretes:enfileirar
    participant P as postgres
    participant R as redis
    participant W as worker
    participant J as EnviarLembreteAgendamento
    participant F as CanalComFallback
    participant X as WhatsApp ou SMS
    S->>C: a cada 10 minutos
    C->>P: clínicas e agendamentos das próximas 24 horas sem lembrete
    C->>R: trava por agendamento (1 hora)
    C->>R: job na fila notificacoes
    W->>R: retira o job
    W->>J: executa
    J->>P: carrega o agendamento
    J->>F: enviar
    F->>X: WhatsApp, se o paciente aceita
    F->>X: SMS, se o WhatsApp falhou ou não se aplica
    J->>P: grava lembrete_enviado_em
```

1. O `scheduler` dispara `lembretes:enfileirar` a cada 10 minutos, sem sobreposição (`app/Console/Kernel.php:15`).
2. O comando percorre as clínicas (`app/Console/Commands/EnfileirarLembretes.php:21`) e, para cada uma, calcula a janela de 24 horas no fuso da clínica (`app/Console/Commands/EnfileirarLembretes.php:22`, `config/lembretes.php:5`). Seleciona os agendamentos da clínica com status agendado ou confirmado, sem lembrete enviado e dentro da janela (`app/Console/Commands/EnfileirarLembretes.php:26`, `app/Console/Commands/EnfileirarLembretes.php:27`, `app/Console/Commands/EnfileirarLembretes.php:28`, `app/Console/Commands/EnfileirarLembretes.php:29`).
3. Para cada um, grava uma chave no cache com validade de 1 hora; só despacha o job se a chave ainda não existia (`app/Console/Commands/EnfileirarLembretes.php:33`, `app/Console/Commands/EnfileirarLembretes.php:34`).
4. O job vai para a fila `notificacoes` (`app/Jobs/EnviarLembreteAgendamento.php:25`) na conexão Redis (`config/queue.php:16`).
5. O `worker` consome a fila (`docker-compose.yml:42`). Um job que falha é tentado até 3 vezes (`app/Jobs/EnviarLembreteAgendamento.php:17`) e depois vai para a tabela `failed_jobs`.
6. O job carrega o agendamento pelo id (`app/Jobs/EnviarLembreteAgendamento.php:30`), sai sem fazer nada se ele não está mais ativo ou já tem lembrete (`app/Jobs/EnviarLembreteAgendamento.php:32`), envia (`app/Jobs/EnviarLembreteAgendamento.php:36`) e grava `lembrete_enviado_em` (`app/Jobs/EnviarLembreteAgendamento.php:38`).
7. O canal que o job recebe é a cadeia montada pela fábrica (`app/Providers/AppServiceProvider.php:19`, `app/Lembretes/FabricaDeCanais.php:14`) na ordem de `config/lembretes.php:7`: WhatsApp e depois SMS. A cadeia pula o canal que não aceita o paciente (`app/Lembretes/CanalComFallback.php:37`): o WhatsApp exige o aceite e um telefone (`app/Lembretes/Canais/WhatsAppCloud.php:21`), o SMS só o telefone (`app/Lembretes/Canais/SmsTwilio.php:21`). Se o envio lança exceção, registra um aviso no log e tenta o próximo (`app/Lembretes/CanalComFallback.php:48`). Se nenhum canal envia, lança exceção (`app/Lembretes/CanalComFallback.php:55`) e o job falha, para ser tentado de novo.
8. Com o driver `log`, o canal é embrulhado e só escreve no log (`app/Lembretes/FabricaDeCanais.php:30`, `app/Lembretes/Canais/LogCanal.php:25`).

Este fluxo foi observado no ambiente de desenvolvimento em 2026-12-15, sem intervenção: às 08:10 o `scheduler` rodou o comando, o `worker` executou cinco jobs das duas clínicas do seed, os cinco lembretes saíram pelo driver `log` (três como WhatsApp, dois como SMS) e os cinco agendamentos ficaram com `lembrete_enviado_em`; `failed_jobs` continuou vazia.

## Modelo de dados

Um banco PostgreSQL (`config/database.php:18`), com todas as tabelas no mesmo schema (`config/database.php:77`). O schema atual é o resultado das 26 migrations de `database/migrations/`. Cada clínica é uma linha de `tenants`; as tabelas da clínica apontam para ela por `tenant_id`: [ADR-011](adrs/ADR-011-schema-unico-com-tenant-id-e-escopo-global.md).

| Tabela | Colunas principais | Chaves e índices |
|---|---|---|
| `tenants` | nome, slug, timezone (`database/migrations/2019_05_06_140000_create_tenants_table.php:16`) | slug único (`database/migrations/2019_05_06_140000_create_tenants_table.php:19`) |
| `users` | tenant_id, name, email, password, papel (`database/migrations/2014_10_12_000000_create_users_table.php:16`) | e-mail único no banco inteiro (`database/migrations/2014_10_12_000000_create_users_table.php:20`); `tenant_id` com índice e sem chave estrangeira (`database/migrations/2014_10_12_000000_create_users_table.php:18`) |
| `profissionais` | tenant_id, nome, especialidade, registro, email, ativo (`database/migrations/2019_04_10_103000_create_profissionais_table.php:16`) | FK e índice em `tenant_id` |
| `servicos` | tenant_id, nome, duracao_minutos (`database/migrations/2019_04_10_103100_create_servicos_table.php:16`) | FK e índice em `tenant_id` |
| `disponibilidades` | tenant_id, profissional_id, dia_semana, hora_inicio, hora_fim (`database/migrations/2019_04_12_164500_create_disponibilidades_table.php:16`) | FK para `profissionais` com exclusão em cascata (`database/migrations/2019_04_12_164500_create_disponibilidades_table.php:24`) |
| `bloqueios` | tenant_id, profissional_id (nulo: vale para a clínica toda, `app/Agenda/Disponibilidade.php:80`), data, data_fim, motivo (`database/migrations/2019_05_28_104000_create_bloqueios_table.php:16`, `database/migrations/2020_05_20_114000_add_data_fim_to_bloqueios_table.php:17`) | FK para `profissionais` com exclusão em cascata |
| `pacientes` | tenant_id, nome, cpf (criptografado), cpf_hash, telefone, email, data_nascimento, senha, aceita_whatsapp (`database/migrations/2019_04_16_095000_create_pacientes_table.php:16`, `database/migrations/2021_03_04_111500_add_senha_to_pacientes_table.php:17`, `database/migrations/2023_09_06_104000_add_aceita_whatsapp_to_pacientes_table.php:12`) | único por (`tenant_id`, `email`) (`database/migrations/2022_06_09_162000_add_tenant_id_to_tabelas_da_clinica.php:29`); índice em `cpf_hash`, não único (`database/migrations/2022_05_12_110000_add_cpf_hash_to_pacientes_table.php:12`) |
| `agendamentos` | tenant_id, paciente_id, profissional_id, servico_id, inicio, fim, status, notas_clinicas (criptografado), lembrete_enviado_em, link_teleconsulta, convenio (`database/migrations/2019_04_18_171000_create_agendamentos_table.php:16`) | FKs para `pacientes`, `profissionais` e `servicos`; índice em (`profissional_id`, `inicio`) (`database/migrations/2019_04_18_171000_create_agendamentos_table.php:30`); índice em `convenio` (`database/migrations/2022_04_11_162000_add_convenio_to_agendamentos_table.php:12`) |
| `anexos` | tenant_id, agendamento_id, caminho, nome_original, tipo, tamanho (`database/migrations/2019_06_07_110000_create_anexos_table.php:16`) | FK para `agendamentos` com exclusão em cascata (`database/migrations/2019_06_07_110000_create_anexos_table.php:25`) |
| `lista_espera` | tenant_id, paciente_id, profissional_id, servico_id, data_desejada, observacao, avisado_em (`database/migrations/2023_08_08_152000_create_lista_espera_table.php:11`, `database/migrations/2023_11_14_103000_add_avisado_em_to_lista_espera_table.php:12`) | FKs; índice em (`tenant_id`, `data_desejada`) (`database/migrations/2023_08_08_152000_create_lista_espera_table.php:21`) |
| `personal_access_tokens` | dono do token (polimórfico), name, token, abilities, last_used_at, expires_at (`database/migrations/2019_12_14_000001_create_personal_access_tokens_table.php:16`, `database/migrations/2023_07_11_140500_add_expires_at_to_personal_access_tokens_table.php:12`) | token único. Tabela do Sanctum: [ADR-006](adrs/ADR-006-autenticacao-da-api-com-sanctum.md) |
| `failed_jobs` | uuid, connection, queue, payload, exception, failed_at (`database/migrations/2019_08_19_000000_create_failed_jobs_table.php:16`) | uuid único |
| `password_resets` | email, token, created_at (`database/migrations/2014_10_12_100000_create_password_resets_table.php:16`) | sem uso por rota; ver [Riscos](#riscos) |

Pontos do modelo:

- **`tenant_id`.** Sete tabelas o ganharam numa migration só, como chave estrangeira para `tenants`, com índice e aceitando nulo (`database/migrations/2022_06_09_162000_add_tenant_id_to_tabelas_da_clinica.php:9`, `database/migrations/2022_06_09_162000_add_tenant_id_to_tabelas_da_clinica.php:23`). Em `lista_espera` a coluna é obrigatória (`database/migrations/2023_08_08_152000_create_lista_espera_table.php:13`). Os models com a trait são Agendamento, Anexo, Bloqueio, Disponibilidade, ListaEspera, Paciente, Profissional, Servico e User (por exemplo `app/Models/Agendamento.php:13` e `app/Models/User.php:12`); `Tenant` não tem.
- **Colunas criptografadas.** `pacientes.cpf` (`app/Models/Paciente.php:36`), que virou `text` para caber o valor cifrado (`database/migrations/2022_05_10_142000_altera_cpf_para_text_em_pacientes.php:10`), e `agendamentos.notas_clinicas` (`app/Models/Agendamento.php:52`). A chave é a `APP_KEY`, com AES-256-CBC (`config/app.php:129`, `config/app.php:131`). A busca por CPF usa `cpf_hash`, um HMAC-SHA256 dos dígitos com a chave `CPF_HASH_KEY` (`app/Criptografia/HashCpf.php:15`, `config/app.php:133`), recalculado quando o CPF muda (`app/Models/Paciente.php:46`). Detalhes na [ADR-010](adrs/ADR-010-criptografia-de-campo-para-cpf-e-notas-clinicas.md).
- **Senhas.** `users.password` e `pacientes.senha` são gravadas com hash (`app/Models/User.php:35`, `app/Models/Paciente.php:38`).
- **Status do agendamento.** Cinco valores: agendado, confirmado, cancelado, faltou e realizado (`app/Models/Agendamento.php:25`). A coluna é texto livre com padrão agendado (`database/migrations/2019_04_18_171000_create_agendamentos_table.php:23`); a lista é validada na aplicação (`app/Http/Controllers/AgendamentoController.php:79`).
- **Datas e fuso.** `inicio` e `fim` são data e hora sem fuso (`database/migrations/2019_04_18_171000_create_agendamentos_table.php:21`). O fuso da aplicação é fixo (`config/app.php:77`) e cada clínica tem o seu (`app/Models/Tenant.php:27`).
- **Fora do banco.** Os arquivos dos anexos ficam no armazenamento S3, numa chave montada com o id da clínica, o id do agendamento e um UUID (`app/Anexos/ArmazenamentoAnexos.php:21`); o banco guarda o caminho (`app/Anexos/ArmazenamentoAnexos.php:34`). No Redis ficam as sessões, a fila, o cache (banco lógico 1, `config/database.php:146`) e as travas dos lembretes.
- **Feriados.** Não estão no banco: são uma lista em `config/feriados.php:5` (fixos) e `config/feriados.php:16` (móveis).
- **Dados de desenvolvimento.** O seed cria duas clínicas e só roda com o banco vazio (`database/seeders/DatabaseSeeder.php:12`, `database/seeders/DatabaseSeeder.php:19`).

## Interfaces públicas

### Painel web (`routes/web.php`)

Rotas HTML, com sessão e CSRF. As protegidas exigem login e clínica identificada (`routes/web.php:21`).

| Método e caminho | Autenticação | O que faz | Linha |
|---|---|---|---|
| `GET /health` | nenhuma | responde JSON fixo com status ok | `routes/web.php:12` |
| `GET /login` | só visitante | tela de login | `routes/web.php:15` |
| `POST /login` | só visitante | autentica por e-mail e senha | `routes/web.php:16` |
| `POST /logout` | sessão | encerra a sessão | `routes/web.php:19` |
| qualquer método em `/` | sessão e tenant | redireciona para a agenda | `routes/web.php:22` |
| `GET /agenda` | sessão e tenant | agenda do dia, com filtro por profissional | `routes/web.php:24` |
| `GET /agendamentos/novo` | sessão e tenant | formulário de agendamento | `routes/web.php:26` |
| `POST /agendamentos` | sessão e tenant | cria o agendamento | `routes/web.php:27` |
| `PATCH /agendamentos/{id}/status` | sessão e tenant | troca o status | `routes/web.php:28` |
| `POST /agendamentos/{id}/anexos` | sessão e tenant | envia um anexo (PDF, JPG, PNG ou TXT, até 10 MB, `app/Http/Controllers/AnexoController.php:18`) | `routes/web.php:30` |
| `GET /anexos/{id}` | sessão e tenant | redireciona para a URL temporária do arquivo | `routes/web.php:31` |
| `GET /pacientes` | sessão e tenant | lista com busca por nome | `routes/web.php:33` |
| `GET /pacientes/busca` | sessão e tenant | busca por CPF, pelo hash | `routes/web.php:34` |
| `GET /pacientes/{id}` | sessão e tenant | ficha do paciente | `routes/web.php:35` |
| `POST /pacientes` | sessão e tenant | cadastra o paciente | `routes/web.php:36` |
| `GET /profissionais` | sessão e tenant | lista de profissionais e horários | `routes/web.php:38` |
| `GET /lista-espera` | sessão e tenant | lista de espera | `routes/web.php:39` |

Nenhuma rota e nenhum comando cria clínica, usuário do painel, profissional, serviço, horário de atendimento, bloqueio ou entrada na lista de espera. No repositório, fora dos testes (`tests/CriaClinica.php`), só o seed cria esses registros (`database/seeders/ClinicaBemEstarSeeder.php:21`, `database/seeders/ClinicaBemEstarSeeder.php:27`, `database/seeders/ClinicaBemEstarSeeder.php:31`, `database/seeders/ClinicaBemEstarSeeder.php:36`, `database/seeders/ClinicaBemEstarSeeder.php:41`, `database/seeders/ClinicaBemEstarSeeder.php:102`, `database/seeders/ClinicaBemEstarSeeder.php:104`). As fontes não dizem como isso é feito em produção.

### API v1 (`routes/api.php`)

JSON, sob o prefixo `/api` (`app/Providers/RouteServiceProvider.php:33`) e `v1` (`routes/api.php:8`). Só existe a versão 1. Todas passam pelo limite de requisições descrito em [Escalabilidade](#escalabilidade). Sem token válido, as rotas protegidas respondem 401 a quem pede JSON (cabeçalho `Accept: application/json`) e redirecionam para o login do painel (302) a quem não pede (`app/Http/Middleware/Authenticate.php:15`); os dois casos foram vistos no ambiente de desenvolvimento em 2026-12-15.

| Método e caminho | Autenticação | O que faz | Linha |
|---|---|---|---|
| `POST /api/v1/auth/token` | nenhuma | troca e-mail, senha e slug da clínica por um token; 422 se as credenciais não conferem (`app/Http/Controllers/Api/V1/AuthController.php:33`) | `routes/api.php:9` |
| `GET /api/v1/horarios` | token | horários livres de um profissional, num serviço e numa data | `routes/api.php:12` |
| `GET /api/v1/agendamentos` | token | agendamentos do paciente, 20 por página | `routes/api.php:13` |
| `POST /api/v1/agendamentos` | token | marca ou reagenda (campo `reagendar_de`); 409 se o horário acabou de ser ocupado (`app/Http/Controllers/Api/V1/AgendamentoController.php:55`), 422 se está fora da agenda do profissional (`app/Http/Controllers/Api/V1/AgendamentoController.php:62`) | `routes/api.php:14` |
| `DELETE /api/v1/agendamentos/{id}` | token | cancela um agendamento do paciente | `routes/api.php:15` |

O formato do agendamento na resposta está em `app/Http/Resources/AgendamentoResource.php:12`. Não há documentação da API (OpenAPI ou coleção) no repositório.

### Rotas registradas por pacotes

Não estão nos arquivos de rota. Aparecem no `php artisan route:list` rodado no contêiner `app` em 2026-12-15, que lista 26 rotas: as 17 do painel, as 5 da API e estas 4. O código dos pacotes não está no repositório; foi lido no contêiner, nas versões do `composer.lock`.

| Método e caminho | Pacote | Quando existe |
|---|---|---|
| `GET /sanctum/csrf-cookie` | `laravel/sanctum` v3.3.3 (`composer.json:10`) | O pacote a registra, a menos que a configuração a desligue; `config/sanctum.php` não tem a chave que desliga. Respondeu 204. As rotas da API autenticam por token, não por esse cookie (`routes/api.php:11`) |
| `GET /_ignition/health-check`, `POST /_ignition/execute-solution`, `POST /_ignition/update-config` | `spatie/laravel-ignition` v2.9.1, dependência de desenvolvimento (`composer.json:22`), instalada na imagem (`docker/Dockerfile:16`) | O pacote as registra sempre que está instalado: continuam na lista com `APP_DEBUG=false`. Quem decide se respondem é o middleware do pacote, nesta ordem (lido no código do pacote): com a depuração desligada, 404; se a variável `IGNITION_ENABLE_RUNNABLE_SOLUTIONS` está definida, vale o valor dela em qualquer ambiente; sem ela, só respondem no ambiente `local` ou `development`. Exercitado em 2026-12-15, passando as três requisições pelo kernel HTTP no contêiner `app`: depuração ligada e ambiente `local`, as três passam pelo middleware (200, 302 e 302; o 302 é a validação do corpo vazio); depuração desligada em `local`, depuração ligada em `production` e depuração desligada em `production`, 404 nas três. Não exercitados: o ambiente `development` e a variável do pacote. O `.env.example` traz depuração ligada e ambiente `local` (`.env.example:2`, `.env.example:4`) |

### Comandos de console

| Comando | Agendamento | O que faz |
|---|---|---|
| `lembretes:enfileirar` (`app/Console/Commands/EnfileirarLembretes.php:13`) | a cada 10 minutos (`app/Console/Kernel.php:15`) | enfileira os lembretes das próximas 24 horas |
| `pacientes:criptografar` (`app/Console/Commands/CriptografarDadosPacientes.php:13`) | nenhum; manual | cifra CPF e notas clínicas gravados antes da criptografia de campo |
| `relatorios:faltas` (`app/Console/Commands/RelatorioFaltas.php:13`) | nenhum; manual | taxa de faltas por profissional de uma clínica num mês |

O único agendamento do sistema é o da primeira linha, e é o único que o `php artisan schedule:list` mostra; `routes/console.php` só tem o comando de exemplo do framework.

## Escalabilidade

O que o código tem:

- **Aplicação sem estado local.** As sessões ficam no Redis (`config/session.php:21`, [ADR-009](adrs/ADR-009-sessoes-no-redis.md)) e os anexos no S3 (`app/Anexos/ArmazenamentoAnexos.php:14`, [ADR-008](adrs/ADR-008-anexos-no-s3-com-url-pre-assinada.md)). O download dos anexos não passa pela aplicação (ver [Fluxo de requisição](#fluxo-de-requisição)).
- **Lembretes fora da requisição.** Vão por fila, com worker separado (`docker-compose.yml:40`, [ADR-003](adrs/ADR-003-fila-redis-com-worker-dedicado-para-lembretes.md)). O comando que enfileira percorre as clínicas uma por uma, num processo só (`app/Console/Commands/EnfileirarLembretes.php:21`), e não roda em sobreposição (`app/Console/Kernel.php:15`).
- **Um banco e um schema para todas as clínicas** ([ADR-011](adrs/ADR-011-schema-unico-com-tenant-id-e-escopo-global.md)). Os índices que existem estão na tabela de [Modelo de dados](#modelo-de-dados). A busca de paciente por nome usa `ilike` com curinga dos dois lados (`app/Http/Controllers/PacienteController.php:18`), e nenhuma migration cria índice para `nome`.
- **Paginação.** A lista de pacientes e a de agendamentos da API têm 20 itens por página (`app/Http/Controllers/PacienteController.php:20`, `app/Http/Controllers/Api/V1/AgendamentoController.php:26`). O formulário de agendamento carrega todos os pacientes da clínica (`app/Http/Controllers/AgendamentoController.php:23`), e a lista de espera vem inteira (`app/Http/Controllers/ListaEsperaController.php:14`).
- **Concorrência na marcação.** A API trava a linha do profissional dentro de uma transação (`app/Http/Controllers/Api/V1/AgendamentoController.php:52`). O painel não (ver [Riscos](#riscos)).
- **Limite de requisições.** 60 por minuto por paciente ou por IP na API (`app/Providers/RouteServiceProvider.php:28`, `app/Http/Kernel.php:67`). O grupo `web` não tem limite (`app/Http/Kernel.php:56`).
- **Cache.** O Redis é o cache padrão (`config/cache.php:18`); o código da aplicação só o usa na trava dos lembretes (`app/Console/Commands/EnfileirarLembretes.php:33`). Nenhuma consulta é guardada em cache.

O que os rastros dizem: a produção já rodou com duas instâncias da aplicação atrás de um balanceador e um contêiner de worker (ver [Produção](#produção-o-que-só-os-rastros-dizem)).

Não há no repositório: definição de quantas instâncias ou workers rodam, escalonamento automático, balanceador, réplica de leitura, particionamento, teste de carga, nem meta de desempenho ou de disponibilidade.

## Segurança

- **Autenticação do painel.** Sessão, com e-mail e senha (`app/Http/Controllers/Auth/LoginController.php:26`), senha com hash (`app/Models/User.php:35`), sessão regenerada no login e invalidada no logout (`app/Http/Controllers/Auth/LoginController.php:32`, `app/Http/Controllers/Auth/LoginController.php:41`). Cookie de sessão só HTTP e `same_site` lax (`config/session.php:184`, `config/session.php:199`); a marca `secure` depende de variável de ambiente que o `.env.example` não define (`config/session.php:171`). CSRF em todas as rotas do painel (`app/Http/Kernel.php:61`), sem exceção (`app/Http/Middleware/VerifyCsrfToken.php:14`).
- **Autenticação da API.** Token pessoal do Sanctum ([ADR-006](adrs/ADR-006-autenticacao-da-api-com-sanctum.md)), emitido no login do paciente (`app/Http/Controllers/Api/V1/AuthController.php:36`). Os tokens não têm prazo: a expiração global é nula (`config/sanctum.php:52`) e o login não define uma. A API não tem rota para revogar token (`routes/api.php:9`).
- **Isolamento entre clínicas.** Feito na aplicação, pelo escopo global ([ADR-011](adrs/ADR-011-schema-unico-com-tenant-id-e-escopo-global.md)); o banco não tem regra de isolamento por linha. As validações que consultam o banco direto filtram por clínica à mão (`app/Http/Controllers/AgendamentoController.php:34`, `app/Http/Controllers/PacienteController.php:49`). Há testes de isolamento (`tests/Feature/Tenancy/IsolamentoEntreClinicasTest.php:16`).
- **Autorização.** O usuário tem um papel: admin, recepção ou profissional (`app/Models/User.php:14`, `app/Models/User.php:16`, `app/Models/User.php:18`). Nenhuma rota, middleware ou policy consulta o papel: não há policies registradas (`app/Providers/AuthServiceProvider.php:15`) e o papel só aparece no cabeçalho da tela (`resources/views/layouts/painel.blade.php:20`). Na API, o paciente só alcança os próprios agendamentos (`app/Http/Controllers/Api/V1/AgendamentoController.php:85`).
- **Dados sensíveis.** CPF e notas clínicas cifrados no banco ([ADR-010](adrs/ADR-010-criptografia-de-campo-para-cpf-e-notas-clinicas.md)). O model do paciente esconde CPF, hash e senha na serialização (`app/Models/Paciente.php:28`). A API não devolve CPF nem notas clínicas (`app/Http/Resources/AgendamentoResource.php:12`).
- **Anexos.** Tipo e tamanho validados no upload (`app/Http/Controllers/AnexoController.php:18`); o download é por URL temporária (ver [Fluxo de requisição](#fluxo-de-requisição)), gerada só depois de achar o anexo dentro do escopo da clínica do usuário (`app/Http/Controllers/AnexoController.php:28`). A configuração do bucket de produção só aparece em rastro (ver [Produção](#produção-o-que-só-os-rastros-dizem)).
- **Segredos.** Vêm de variáveis de ambiente. O `.env.example` traz uma `APP_KEY` e uma `CPF_HASH_KEY` de desenvolvimento (`.env.example:3`, `.env.example:43`) e credenciais vazias para WhatsApp, Twilio e Sentry (`.env.example:46`, `.env.example:52`, `.env.example:55`).
- **Borda.** O `nginx` do compose escuta só HTTP na porta 80 (`docker/nginx/default.conf:2`), bloqueia arquivos ocultos (`docker/nginx/default.conf:27`) e limita o corpo a 20 MB (`docker/nginx/default.conf:8`). O CORS libera qualquer origem para os caminhos da API, sem credenciais (`config/cors.php:18`, `config/cors.php:22`, `config/cors.php:32`). A aplicação lê os cabeçalhos de proxy, inclusive os do balanceador da AWS (`app/Http/Middleware/TrustProxies.php:27`), mas não define nenhum proxy confiável (`app/Http/Middleware/TrustProxies.php:15`); a checagem de host está desligada (`app/Http/Kernel.php:41`).
- **Sentry.** Configurado para não enviar dados pessoais por padrão (`config/sentry.php:54`).

Não há no repositório: TLS, WAF, limite de tentativas no login do painel, segundo fator, política de senha além do mínimo de 6 caracteres da senha do app (`app/Http/Controllers/PacienteController.php:51`), trilha de auditoria de acesso a dados de paciente, rotação de chaves, nem política de retenção ou exclusão de dados.

## Observabilidade

- **Logs.** No desenvolvimento vão para a saída de erro do contêiner (`.env.example:7`, `config/logging.php:97`); sem a variável, o padrão é um arquivo único (`config/logging.php:21`, `config/logging.php:57`). O código escreve quatro eventos próprios: mudança de status do agendamento, com clínica e usuário (`app/Listeners/RegistrarMudancaDeStatus.php:12`); aviso da lista de espera (`app/Listeners/AvisarListaEspera.php:34`); falha de um canal de lembrete (`app/Lembretes/CanalComFallback.php:48`); e lembrete enviado pelo driver `log` (`app/Lembretes/Canais/LogCanal.php:25`).
- **Erros.** As exceções não tratadas vão para o Sentry (`app/Exceptions/Handler.php:28`) quando há DSN; no `.env.example` ele vem vazio e com amostragem de traces em zero (`.env.example:55`, `.env.example:56`). O uso em produção está em rastro (`docs/postmortems/2022-04-12-deploy-travado.md:65`).
- **Fila.** Jobs que esgotam as tentativas vão para a tabela `failed_jobs` (`config/queue.php:104`, `config/queue.php:106`).
- **Lembretes.** O comando imprime quantos enfileirou (`app/Console/Commands/EnfileirarLembretes.php:40`), e o agendamento guarda quando o lembrete saiu (`app/Jobs/EnviarLembreteAgendamento.php:38`). O canal que entregou não é gravado.
- **Saúde.** `GET /health` devolve uma resposta fixa (`routes/web.php:12`). No compose há checagens de saúde do `postgres`, do `redis` e do `app` (`docker-compose.yml:58`, `docker-compose.yml:66`, `docker-compose.yml:35`); a do `app` confere um arquivo criado depois das migrations (`docker/entrypoint.sh:15`).

Não há no repositório: métricas, painéis, tracing ativo, regras de alerta, agregação de logs, nem identificador de correlação entre requisição e job. Um alerta no Sentry foi listado como ação do postmortem (`docs/postmortems/2022-04-12-deploy-travado.md:84`); nenhuma fonte diz se foi feito.

## Riscos

Problemas e incertezas encontrados na investigação. Cada item traz o fato, com referência, e por que é um risco. Não há proposta de correção aqui.

### Isolamento entre clínicas

1. **Fora de uma requisição, o escopo global não filtra nada.** O filtro só entra quando há clínica no contexto (`app/Tenancy/TenantScope.php:15`), e só o middleware e o login da API definem o contexto (`app/Http/Middleware/IdentificarTenant.php:25`, `app/Http/Controllers/Api/V1/AuthController.php:27`). No `worker` e no `scheduler` ninguém o define: o job recebe só o id do agendamento (`app/Jobs/EnviarLembreteAgendamento.php:23`) e o carrega sem filtro de clínica (`app/Jobs/EnviarLembreteAgendamento.php:30`); o comando filtra à mão (`app/Console/Commands/EnfileirarLembretes.php:26`). A ata que aprovou o modelo previa que os jobs levassem o `tenant_id` (`contexto/atas/2022-05-20-reuniao-tenancy.md:52`); a diferença está registrada na [ADR-011](adrs/ADR-011-schema-unico-com-tenant-id-e-escopo-global.md). Hoje o job acha o registro certo porque busca pela chave primária. O risco: em job e comando, o isolamento depende de cada consulta lembrar do filtro, e uma consulta nova sem ele enxerga todas as clínicas sem erro nenhum.
2. **O banco não garante o `tenant_id`.** A coluna aceita nulo em sete tabelas (`database/migrations/2022_06_09_162000_add_tenant_id_to_tabelas_da_clinica.php:23`), a trait só a preenche quando há contexto (`app/Tenancy/BelongsToTenant.php:18`) e `users.tenant_id` não tem chave estrangeira (`database/migrations/2014_10_12_000000_create_users_table.php:18`). O risco: um registro criado fora de uma requisição sem informar a clínica fica sem dono e some das telas de todas as clínicas.
3. **Consulta direta ao banco fora do escopo.** `app/Console/Commands/CriptografarDadosPacientes.php:22` e `app/Console/Commands/CriptografarDadosPacientes.php:35` usam `DB::table`, que não passa pelo escopo. A ata lista a revisão obrigatória desse uso como mitigação (`contexto/atas/2022-05-20-reuniao-tenancy.md:59`); as fontes não dizem se essa revisão existe. Neste comando o alcance sobre todas as clínicas é o propósito; o risco é o padrão não ter trava além da revisão.

### Acesso e autenticação

4. **O papel do usuário não restringe nada.** Fato em [Segurança](#segurança): nenhuma rota consulta o papel, e o método que identifica o admin não é chamado em lugar nenhum (`app/Models/User.php:38`). Qualquer usuário de uma clínica alcança todas as telas, inclusive as notas clínicas na ficha do paciente (`resources/views/pacientes/show.blade.php:43`). O risco: os três papéis dão a impressão de um controle de acesso que não existe.
5. **Tokens da API sem prazo e sem revogação.** `config/sanctum.php:52` e `app/Http/Controllers/Api/V1/AuthController.php:36`; a coluna de expiração existe e não é preenchida (`database/migrations/2023_07_11_140500_add_expires_at_to_personal_access_tokens_table.php:12`). O risco: um token vazado vale até alguém apagá-lo direto no banco.
6. **Login do painel sem limite de tentativas.** `routes/web.php:16` e `app/Http/Controllers/Auth/LoginController.php:26`; o limite de requisições só existe na API (ver [Escalabilidade](#escalabilidade)). O risco: tentativa de senha por força bruta no painel, que dá acesso a dados de saúde.
7. **Não há recuperação de senha.** Nenhuma rota de redefinição em `routes/web.php`, e a configuração aponta para a tabela `password_reset_tokens` (`config/auth.php:98`), que nenhuma migration cria; a que existe é `password_resets` (`database/migrations/2014_10_12_100000_create_password_resets_table.php:16`). O risco: as fontes não dizem como uma senha esquecida é trocada, e a tabela e a configuração não batem.
8. **Chaves de desenvolvimento versionadas.** `.env.example:3` e `.env.example:43`. O repositório não mostra quais chaves a produção usa. O risco: se forem as mesmas, a criptografia de campo e o hash do CPF não protegem nada de quem tem o repositório.
9. **Atrás de um balanceador, o limite do login da API vira um contador só.** Sem usuário autenticado, o limite da API é contado por IP (`app/Providers/RouteServiceProvider.php:28`), e a aplicação não define nenhum proxy confiável (`app/Http/Middleware/TrustProxies.php:15`), então ignora o cabeçalho `X-Forwarded-For`. Conferido no ambiente de desenvolvimento em 2026-12-15: duas chamadas a `POST /api/v1/auth/token` com valores diferentes nesse cabeçalho descontaram do mesmo contador (59 e depois 58 restantes). Se a produção ainda tiver o balanceador que os rastros descrevem (ver [Produção](#produção-o-que-só-os-rastros-dizem)) e esta mesma configuração, o IP que a aplicação vê é o do balanceador. O risco: todos os clientes dividem as 60 chamadas por minuto, e o login do app para de responder para todos quando esse total é atingido.
10. **Rotas de depuração do pacote de desenvolvimento.** A imagem instala as dependências de desenvolvimento (`docker/Dockerfile:16`), e o `spatie/laravel-ignition` registra três rotas sob `/_ignition`, sem autenticação. Elas só respondem com a depuração ligada e o ambiente `local` ou `development`, ou com a depuração ligada e a variável do pacote que as liga; a condição completa e o que foi exercitado estão em [Interfaces públicas](#interfaces-públicas). É o caso do `.env.example` (`.env.example:2`, `.env.example:4`); com ambiente `production` respondem 404, mesmo com a depuração ligada. O risco: as fontes não dizem se a imagem de produção sai deste `docker/Dockerfile` nem com quais variáveis, então não dá para afirmar que essa condição nunca se cumpre lá.

### Agenda e lembretes

11. **O painel pode marcar dois agendamentos no mesmo horário.** O painel confere o conflito e depois cria, sem transação nem trava (`app/Http/Controllers/AgendamentoController.php:53`, `app/Http/Controllers/AgendamentoController.php:57`); a API trava o profissional (`app/Http/Controllers/Api/V1/AgendamentoController.php:52`). O banco não tem restrição de sobreposição, só um índice (`database/migrations/2019_04_18_171000_create_agendamentos_table.php:30`). O risco: duas pessoas da recepção, ou a recepção e o app, gravando o mesmo horário ao mesmo tempo.
12. **Lembrete pode sair mais de uma vez.** O job envia e só depois grava que enviou (`app/Jobs/EnviarLembreteAgendamento.php:36`, `app/Jobs/EnviarLembreteAgendamento.php:38`), e toda execução que chega ao envio chama o provedor de novo. Uma execução seguinte não envia se a anterior já gravou a marca, que é conferida no começo (`app/Jobs/EnviarLembreteAgendamento.php:32`). Envia de novo se a anterior enviou e não marcou: porque o processo caiu entre as duas linhas, porque ainda está rodando em outro worker, ou porque o provedor aceitou a mensagem mas a chamada HTTP estourou o limite de 10 segundos (`app/Lembretes/Canais/SmsTwilio.php:30`, `app/Lembretes/Canais/WhatsAppCloud.php:33`), caso em que o canal lança exceção e o job falha sem marca. As execuções seguintes vêm das 3 tentativas do job (`app/Jobs/EnviarLembreteAgendamento.php:17`) e do reenfileiramento: a trava do comando dura 1 hora (`app/Console/Commands/EnfileirarLembretes.php:33`), a janela é de 24 horas (`config/lembretes.php:5`), e um agendamento ainda sem marca é enfileirado outra vez. Lembretes repetidos já aconteceram em produção (`contexto/slack/arquitetura.md:162` (2024-03-12)). A causa apontada na época foi o limite de tempo do job maior que o do worker, com o SMS às vezes já enviado (`contexto/slack/arquitetura.md:163`); os tempos foram ajustados (`contexto/slack/arquitetura.md:164`, `contexto/slack/arquitetura.md:165`, `contexto/slack/arquitetura.md:169`) e são os do HEAD: 30 segundos no job (`app/Jobs/EnviarLembreteAgendamento.php:19`), 60 no worker (`docker-compose.yml:42`) e 90 para a fila devolver um job não concluído (`config/queue.php:69`). A ordem de enviar e só depois marcar continua a mesma. O risco: o paciente recebe o mesmo lembrete mais de uma vez.
13. **Sem a variável de ambiente, o lembrete não sai e fica marcado como enviado.** O driver padrão dos dois canais é `log` (`config/lembretes.php:10`, `config/lembretes.php:18`, `app/Lembretes/FabricaDeCanais.php:29`), e o job grava `lembrete_enviado_em` do mesmo jeito (`app/Jobs/EnviarLembreteAgendamento.php:38`). O risco: um ambiente sem as duas variáveis para de enviar sem erro e sem job falho; o único sinal é a linha de log, que leva telefone e texto do lembrete (`app/Lembretes/Canais/LogCanal.php:27`, `app/Lembretes/Canais/LogCanal.php:28`). Foi o que se viu no ambiente de desenvolvimento em 2026-12-15: cinco agendamentos marcados como lembrados sem nenhuma mensagem enviada.
14. **Lembretes dependem de dois provedores externos, sem alerta.** Quando os dois canais falham, o job esgota as tentativas e vai para `failed_jobs`. Nada no repositório avisa alguém nem reprocessa `failed_jobs`. O que existe é o reenfileiramento do item 12: enquanto o agendamento estiver na janela e sem marca (`app/Console/Commands/EnfileirarLembretes.php:28`), o comando o enfileira de novo depois que a trava de 1 hora vence (`app/Console/Commands/EnfileirarLembretes.php:33`), e cada rodada são mais 3 tentativas e mais uma linha em `failed_jobs`. Um provedor instável já prendeu jobs em produção (`contexto/slack/arquitetura.md:162` (2024-03-12)). O risco: os lembretes param de chegar sem que ninguém seja avisado, enquanto `failed_jobs` cresce e cada rodada chama os provedores de novo (item 12).
15. **Uma trava presa pode parar os lembretes por até 24 horas.** O agendamento do comando usa `withoutOverlapping()` sem prazo (`app/Console/Kernel.php:15`). No `laravel/framework` v10.50.3 (versão do `composer.lock`; o código do pacote não está no repositório e foi lido no contêiner `app`), o prazo padrão dessa trava é de 1440 minutos; ela é removida quando o comando termina ou lança exceção, e enquanto existe as execuções seguintes são puladas. Se o processo for morto no meio de uma execução, a trava fica no cache até vencer. O risco: até um dia sem lembretes, sem erro no log e sem job falho. Não foi exercitado; vem da leitura do código do pacote.
16. **A lista de espera é marcada como avisada sem aviso nenhum.** O listener grava `avisado_em` e escreve no log (`app/Listeners/AvisarListaEspera.php:32`, `app/Listeners/AvisarListaEspera.php:34`); não chama canal de envio. Além disso, nenhuma rota ou comando cria entradas na lista de espera; no repositório, fora dos testes, só o seed cria (`database/seeders/ClinicaBemEstarSeeder.php:104`). O risco: o dado diz que o paciente foi avisado, e nada no código avisa.
17. **Feriados móveis só até 2020.** A lista termina em `config/feriados.php:22`, e é ela que bloqueia o dia (`app/Agenda/Disponibilidade.php:75`). O risco: feriados móveis de 2021 em diante aparecem como dias com horário livre, no painel e no app.

### Operação e conhecimento

18. **A produção não está no repositório.** Não há deploy nem infraestrutura versionados, e o que se sabe vem de rastros de 2021 a 2024 (ver [Produção](#produção-o-que-só-os-rastros-dizem)). As fontes não respondem: a topologia de hoje, quantos workers rodam, como o agendador roda em produção, onde o TLS termina, se há backup e como os segredos são guardados. O risco: este documento não consegue retratar a produção, e quem a opera depende de conhecimento que não está escrito aqui.
19. **Pontos únicos.** No compose há um `postgres`, um `redis`, um `worker` e um `scheduler`. O Redis concentra sessão, fila, cache e travas: sem ele caem o login do painel, os lembretes e o limite de requisições da API. O último retrato da produção fala em uma instância de banco e um contêiner de worker (`docs/postmortems/2022-04-12-deploy-travado.md:27`, `docs/postmortems/2022-04-12-deploy-travado.md:29`). O risco: não dá para dizer, pelas fontes, se isso ainda é assim.
20. **A rota de saúde não confere nada.** `routes/web.php:12` responde ok sem tocar no banco, no Redis ou no armazenamento. O risco: um monitor ou balanceador que use essa rota considera saudável uma instância que não consegue atender.
21. **`docs/ARQUITETURA.md` está desatualizado e não avisa.** A última atualização é de julho de 2019 (`docs/ARQUITETURA.md:3`). Ele descreve como atuais o isolamento entre clínicas, os lembretes, os anexos, as sessões, a hospedagem e o ambiente de desenvolvimento de 2019, todos trocados desde então; a comparação linha a linha com o HEAD está na seção 3.1 de `docs/adrs/notas-fontes.md`. O risco é o que motivou este trabalho: uma pessoa ou um agente de IA que leia aquele arquivo toma por vigente o que já mudou (`docs/adrs/ENUNCIADO.md:7`).
22. **O que foi e o que não foi conferido com o sistema rodando.** Em 2026-12-15, no ambiente de desenvolvimento (compose, `.env` copiado do `.env.example`, PHP 8.2.34 no contêiner `app`): os 60 testes passaram; `php artisan route:list` e `php artisan schedule:list` bateram com as tabelas de [Interfaces públicas](#interfaces-públicas), depois de corrigida a rota `/`, que aceita qualquer método; `GET /health` respondeu 200 e `GET /agenda` sem sessão redirecionou para o login; `GET /api/v1/agendamentos` sem token respondeu 401 pedindo JSON e 302 para o login sem pedir; o limite de requisições foi visto nos cabeçalhos de resposta do login da API; o fluxo dos lembretes foi observado de ponta a ponta com o driver `log`; e as rotas do Ignition foram exercitadas em quatro combinações de depuração e ambiente. Os dois diagramas Mermaid deste documento foram vistos renderizados no GitHub na mesma data; o de contêineres sai largo, com texto pequeno, e se lê com o zoom do GitHub. Não foram exercitados: o painel com login feito à mão, a API com um token real fora dos testes automatizados, o upload de anexo no S3Mock, o envio de verdade pelo WhatsApp e pelo Twilio, a falha de um canal fora dos testes, a trava presa do agendador (item 15), o ambiente `development` e a variável do Ignition, e nada da produção. O risco: nesses pontos o documento se apoia só na leitura do código e nos testes automatizados.
