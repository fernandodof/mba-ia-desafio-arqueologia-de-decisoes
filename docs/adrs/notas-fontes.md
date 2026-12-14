# Notas das fontes (preparação)

Artefato intermediário da etapa de preparação. Não é ADR e não lista decisões: é o inventário do que existe para ler, do que se perdeu e de onde as fontes não batem entre si ou com o código no HEAD. Referências no formato `caminho:linha`.

## 1. Histórico do git

Conferido em 2026-12-14 com `git rev-parse --is-shallow-repository`, `git rev-list --count` e `git log`.

- Clone completo: `git rev-parse --is-shallow-repository` responde `false`.
- Último commit do base: `683762ff17c93179b597bb06c703a80d82d82d06` (`docs: enunciado do desafio`, 2026-11-26, autor PierryMedeiros).
- Commits até o base, inclusive: 163.
- Primeiro commit: `c5c258bd3a316b8e48b29a39dea2534a5dbe3a39` (`projeto inicial (laravel 5.8)`, 2019-04-01, Rafael Lima).
- Últimos commits do base, do mais novo para o mais antigo: `683762f` (2026-11-26, enunciado), `c6caa5f` (2026-10-09, Camila Rocha, export de `contexto/`), `989d7cc` (2025-11-18, Camila Rocha, último que toca a aplicação/infra).
- Autores até o base (`git shortlog -sn 683762f`): Juliana Prado 44, Marcos Teixeira 37, Rafael Lima 34, Beatriz Nogueira 21, Thiago Fonseca 18, Camila Rocha 8, PierryMedeiros 1.
- Por cima do base há o commit `bc63788` (2026-12-14), que copia o enunciado para `docs/adrs/ENUNCIADO.md`. A cópia é idêntica ao `README.md` do commit `683762f` (conferido com `diff`).

Observação: o enunciado fala em histórico "de abril de 2019 a novembro de 2025, com commits de seis pessoas" (`docs/adrs/ENUNCIADO.md:31`). O `git log` do base tem dois commits depois disso (`c6caa5f` e `683762f`, ambos de 2026) e sete nomes de autor; até `989d7cc` (2025-11-18) são seis nomes (`git shortlog -sn 989d7cc`).

## 2. Inventário dos rastros

### `contexto/LEIA-ME.md`

- O que é: nota de Camila Rocha (tech lead), escrita em 2026-10-02, que acompanha o material exportado (`contexto/LEIA-ME.md:1`).
- O que entrou: histórico dos canais #arquitetura e #geral do Slack; "algumas atas de reunião, tiradas do Google Docs e do Notion"; um e-mail da DPO, vindo da caixa arquivada de um ex-sócio (`:7-9`).
- O que se perdeu ou limita o uso, segundo a nota:
  - "Muita conversa aconteceu em call, em DM ou em ferramentas que já foram canceladas. Há decisões que aparecem só depois de tomadas, sem a discussão que levou até elas." (`:13`)
  - "Para algumas coisas, ninguém lembra o motivo." O time atual respondeu "sempre foi assim" em mais de um caso (`:14`).
  - "As pessoas falam de memória. Mensagem de chat é escrita no calor do momento e nem sempre é precisa." (`:15`)
  - Anexos, reações e assinaturas foram removidos; o conteúdo das mensagens não foi editado nem corrigido (`:16`).
  - O Notion foi cancelado logo depois do export (`:8`).
- Pedido explícito: tratar o material "como **fonte**, não como verdade absoluta" (`:18`).

### `contexto/atas/2019-04-02-kickoff-tecnico.md`

- O que é: ata do kickoff técnico, export do Google Docs gerado em 2026-09-28. Original escrito por Juliana Prado no dia da reunião. "Comentários laterais não foram exportados" (`:1`).
- Data: 2019-04-02. Participantes: Helena Duarte (CEO), Rafael Lima (CTO), Juliana Prado (desenvolvedora) (`:5-8`).
- Assuntos: escopo e prazo do MVP (`:18-30`); stack e forma de construir, com alternativa considerada e descartada (`:32-51`); dados das clínicas, LGPD e isolamento entre clínicas, com alternativa considerada e descartada (`:53-64`); divisão de responsabilidades (`:66-74`); próximos passos (`:76-85`).
- Também cita, sem detalhar: banco, hospedagem em VPS, e-mail por SMTP, lembretes por comando no cron, revisão de código (`:47-51`).

### `contexto/atas/2022-05-20-reuniao-tenancy.md`

- O que é: ata da reunião sobre o modelo de multi-tenancy, export de página do Notion gerado em 2026-09-28. "Blocos de comentários e menções foram convertidos em texto simples" (`:1`).
- Data: 2022-05-20, call. Participantes: Rafael Lima, Juliana Prado, Marcos Teixeira, Thiago Fonseca, Beatriz Nogueira. Redação: Marcos Teixeira (`:5-8`).
- Assuntos: contexto, ligando a reunião à ação do postmortem de 12/04/2022 e ao e-mail da DPO de 03/05/2022 (`:10-19`); quatro opções avaliadas, (a) a (d), cada uma com o motivo de descarte ou escolha (`:21-62`); condição para a migração (`:64-72`); responsáveis e prazos (`:74-88`).
- Marca uma próxima reunião de acompanhamento em 2022-06-03 (`:88`); não há ata dela em `contexto/`.

### `contexto/emails/2022-05-03-dpo-criptografia.md`

- O que é: thread de e-mail exportada da caixa de Rafael Lima (conta arquivada após o desligamento), gerada em 2026-09-30. Anexos e assinaturas automáticas removidos (`:1`).
- Mensagens: Paula Mendes, DPO de consultoria externa, para Rafael Lima e Helena Duarte, em 2022-05-03 (`:5-40`); resposta de Rafael Lima em 2022-05-04 (`:44-57`); encaminhamento de Rafael para Juliana, Marcos, Thiago e Beatriz em 2022-05-04 (`:59-65`).
- Assuntos: orientação da DPO sobre a unificação dos dados das clínicas, em quatro pontos numerados (criptografia em nível de campo, limite da criptografia em repouso, busca por CPF, ordem das mudanças) e três recomendações adicionais (`:14-32`).
- Referências a material que não está no repositório: a "call de ontem" e o "resumo que vocês mandaram depois" (`:12`); o RIPD de 2021 (`:30`).

### `contexto/slack/arquitetura.md`

- O que é: export do canal #arquitetura, gerado em 2026-09-29. "Exportação do histórico completo do canal em ordem cronológica. Anexos, reações e respostas em thread foram achatados em linhas simples. Algumas mensagens apagadas pelos autores não aparecem." (`:1`)
- Período: 2019-05-14 (`:3`) a 2025-03-11 (`:178`).
- Quem fala: Rafael Lima, Juliana Prado, Marcos Teixeira, Helena Duarte, Beatriz Nogueira, Thiago Fonseca, Camila Rocha.
- Assuntos, por bloco de datas:
  - 2019-05 a 2019-07: middleware de clínica e `tenants:migrate`, lembrete por e-mail no cron, MVP no ar (`:3-10`).
  - 2020-02-11 a 2020-02-18: lembretes duplicados, discussão de fila e drivers, deploy da fila (`:12-44`).
  - 2020-03-10 a 2020-03-16: faltas, SMS, provedor, interface `CanalLembrete` (`:46-66`).
  - 2020-05 a 2020-11: disco da VPS, PR dos status `faltou` e `realizado`, deploy de sexta (`:68-78`).
  - 2021-02-17 a 2021-03-24: app do paciente, API, versionamento, autenticação da API (`:80-101`).
  - 2021-06-07: chegada do Thiago e registro de que a migração da VPS para a AWS terminou (`:103-107`); 2021-07-14: nome de branch (`:108-111`).
  - 2021-08-10 a 2021-08-19: segunda instância, anexos e sessões (`:113-134`).
  - 2021-11 a 2022-12: avisos curtos, incluindo o deploy de 2022-04-12 (`:140-142`), o postmortem "no drive" (`:143`), a ação do postmortem feita (`:145`), a ata no Notion (`:146`) e a janela de sábado concluída (`:147`).
  - 2023-07-05 e 2023-08-01: Laravel 10 e PHP 8.2 em staging, `composer.lock` versionado, app 3.0 na `/api/v1` (`:154-158`).
  - 2024-02-07: aviso de atualização do RDS, com cerca de 10 minutos de indisponibilidade (`:159-160`).
  - 2024-03-12 e 2024-03-13: instabilidade do provedor de SMS, timeouts e tentativas do job e do worker (`:162-169`).
  - 2024-06-28 em diante: saída do Rafael, chegada da Camila, compose de dev (`:171-178`).
- Decisões que aparecem como fato consumado, sem discussão no canal: a migração da VPS para a AWS (`:105`, "pra registrar aqui") e a ida para Laravel 10 e PHP 8.2 (`:154`).
- Referências a material que não está no repositório: PRs (`:36`, `:72`, `:128`, `:136`), workspace do Postman com o contrato da v1 (`:96`), planilha de custo do SMS (`:64`), call de 2022-04-12 (`:142`).

### `contexto/slack/geral.md`

- O que é: export do canal #geral, gerado em 2026-09-29. "Recorte de 2022 em diante; o histórico anterior é quase todo de avisos de reunião, aniversários e links de documentos que não existem mais." (`:1`)
- Período: 2022-01-10 (`:3`) a 2025-07-22 (`:127`).
- Quem fala: Helena Duarte, Marcos Teixeira, Beatriz Nogueira, Rafael Lima, Thiago Fonseca, Juliana Prado, Camila Rocha.
- Assuntos técnicos (o resto são avisos de rotina, clientes novos e aniversários):
  - 2022-04-12: o deploy travado visto pelo lado do atendimento (`:10-15`).
  - 2022-11-08 e 2022-11-09: lembretes saindo 3 horas adiantados, causa e hotfix (`:25-42`).
  - 2023-01-10 e 2023-01-11: troca do php-cs-fixer pelo Pint e commit grande de formatação (`:49-58`).
  - 2023-05-09 a 2023-06-07: teste de busca com Laravel Scout e Meilisearch, resultado e reversão (`:65-81`).
  - 2023-09-12 e 2023-09-13: WhatsApp como canal principal dos lembretes, SMS de fallback, perguntas do Thiago sobre SMS e BSP (`:85-102`).
  - 2023-10-17: Helena e Thiago sobre custo de infra e a unificação do banco (`:103-105`).
  - 2023-12-19: saída da Juliana (`:109`); 2024-06-28: saída do Rafael (`:118`); 2024-08-05: chegada da Camila (`:120`).

### `docs/ARQUITETURA.md`

- O que é: documento de arquitetura. "Última atualização: julho de 2019 (Rafael)" (`:3`). Commits que tocam o arquivo: `fd9a487` (2019-06-14) e `dd800dc` (2019-07-03).
- Assuntos: visão geral e diagrama em texto (`:7-19`), banco de dados e clínicas (`:21-37`), agenda (`:39-45`), lembretes (`:47-51`), anexos (`:53-55`), autenticação (`:57-59`), infraestrutura (`:61-65`), próximos passos (`:67-70`).
- Dá um motivo para o isolamento por schema, assunto que também está na ata de 2019: "existe por causa da LGPD [...] Essa foi a orientação do advogado da empresa" (`:28`).

### README da aplicação (só no histórico)

- O que é: o `README.md` da raiz como era antes do desafio. Não está no HEAD: o commit `683762f` o substituiu pelo enunciado. A última versão se lê com `git show c6caa5f:README.md`.
- Commits que tocam o arquivo antes de `683762f`: `ec48c0a` (2019-07-24, Rafael Lima), `3d4d4ac` (2020-02-04), `d79772d` (2020-02-17), `dedbf7d` (2021-02-09), `cad4e26` (2021-06-08), `d179407` (2023-01-10), `8629f57` (2023-05-18), `a9de541` (2023-06-06), `40d1dc9` (2023-07-11) e `dafd64b` (2025-09-16, Camila Rocha, "docs: atualiza readme").
- Assuntos da última versão: como rodar localmente com Docker Compose, tabela dos sete serviços do compose, usuários do seed, testes (banco `horalis_test`), lembretes, rotas da API v1 e comandos úteis.
- O enunciado não o lista entre os rastros (`docs/adrs/ENUNCIADO.md:36`); chega-se a ele pelo histórico do git.

### `docs/postmortems/2022-04-12-deploy-travado.md`

- O que é: postmortem do incidente de 2022-04-12. Autor Thiago Fonseca, documento de 2022-04-14, revisado por Rafael Lima e Juliana Prado, status "ações em andamento" (`:3-7`). Commit: `a3612e0` (2022-04-14).
- Assuntos: resumo (`:9-13`), impacto (`:15-23`), contexto da infraestrutura em abril de 2022 (`:25-32`), linha do tempo (`:34-51`), causa raiz (`:53-61`), o que funcionou e o que não funcionou (`:63-74`), ações com responsável e prazo (`:76-87`).

## 3. Onde as fontes não batem

### 3.1 `docs/ARQUITETURA.md` (2019) contra o código no HEAD

| O documento diz | O HEAD mostra |
|---|---|
| "monólito Laravel (5.8)" (`:11`) | `composer.json:9` pede `laravel/framework` `^10.10` e `composer.json:7` pede PHP `^8.2` |
| "Os pacientes não acessam o sistema: só recebem os lembretes por e-mail" (`:9`) | `routes/api.php:8-16` expõe `/api/v1` com login de paciente (`app/Http/Controllers/Api/V1/AuthController.php`); os canais de lembrete em `config/lembretes.php:7` são `whatsapp` e `sms` |
| Um schema `clinica_<slug>` por clínica; `tenants` guarda o nome do schema (`:23-26`) | Tabelas com `tenant_id` (`database/migrations/2022_06_09_162000_add_tenant_id_to_tabelas_da_clinica.php`), escopo global em `app/Tenancy/BelongsToTenant.php:13`; a coluna `schema` de `tenants` foi removida em `database/migrations/2022_06_28_113000_remove_schema_from_tenants_table.php` |
| Middleware `DefinirSchemaTenant` troca o `search_path` (`:32`) | Não existe arquivo com esse nome em `app/`; o middleware é `app/Http/Middleware/IdentificarTenant.php`. `search_path` só aparece fixo em `config/database.php:77` |
| Migrations de clínica em `database/migrations/tenant`, comandos `tenants:migrate` e `tenants:criar` (`:33-37`) | A pasta não existe e nenhum comando `tenants:*` existe em `app/Console/Commands/` (os três comandos são `lembretes:enfileirar`, `pacientes:criptografar`, `relatorios:faltas`) |
| Status do agendamento: "agendado, confirmado ou cancelado" (`:43`) | `app/Models/Agendamento.php` define cinco: agendado, confirmado, cancelado, faltou, realizado |
| Lembrete por e-mail, comando `lembretes:enviar`, envio síncrono por SMTP (`:49-51`) | `app/Console/Kernel.php:15` agenda `lembretes:enfileirar`; o envio é o job `app/Jobs/EnviarLembreteAgendamento.php` na fila `notificacoes` (`:25`); não há uso de `Mail::` nem classe `Mailable` em `app/` |
| Anexos no disco local `storage/app/anexos`, disco `anexos` em `config/filesystems.php`; download passa pelo Laravel (`:55`) | `config/filesystems.php` não tem disco `anexos`; `app/Anexos/ArmazenamentoAnexos.php:14` usa o disco `s3` e `:43` gera URL temporária (validade de 10 minutos, `:16`) |
| Sessão em arquivo, `storage/framework/sessions` (`:59`) | `config/session.php:21` tem `redis` como padrão; `.env.example:22` usa `SESSION_DRIVER=redis` |
| Compose de dev com "app, nginx, postgres e mailhog" (`:65`) | `docker-compose.yml` tem nginx, app, worker, scheduler, postgres, redis e s3; não tem mailhog |
| Deploy com `scripts/deploy.sh` (`:65`) | Não existe pasta `scripts/` no HEAD |
| Diagrama: `cron --> php artisan schedule:run` (`:18`) | No compose, o serviço `scheduler` roda `php artisan schedule:work` (`docker-compose.yml:46`) |
| Próximos passos: API GraphQL e microsserviço de agenda em 2020 (`:69-70`) | Não há ocorrência de GraphQL em `app/`, `routes/`, `config/` ou `composer.json`; a API é REST em `routes/api.php`; a agenda está em `app/Agenda/` dentro do monólito |

O que o documento diz e ainda bate com o HEAD: telas em Blade (`resources/views/`), CSS em `public/css/painel.css`, PostgreSQL (`config/database.php:18`), papéis admin, recepção e profissional (`app/Models/User.php:14-18`).

A parte de produção do documento ("numa única VPS", `:63`) também diverge de rastros posteriores: `contexto/slack/arquitetura.md:105` registra o fim da migração para a AWS em 2021-06 e `docs/postmortems/2022-04-12-deploy-travado.md:27-31` descreve RDS, duas instâncias, ElastiCache e Sentry. O HEAD não tem arquivo de infraestrutura de produção para conferir nenhuma das duas descrições. O histórico teve três, todos da VPS: `scripts/deploy.sh` e `scripts/crontab`, criados em `48fa4b5` (2019-06-25), e `scripts/supervisor/horalis-worker.conf`, criado em `e4cf1d5` (2020-02-12). Os três foram removidos em `cad4e26` (2021-06-08, "chore: remove script de deploy da vps").

### 3.2 Rastros entre si

- **Motivo da unificação do banco.** A ata de 2022 diz, sobre a redução de custo de RDS: "**Não foi motivo da escolha**; Rafael pediu para não vender a mudança internamente como economia, porque o motivo é o deploy" (`contexto/atas/2022-05-20-reuniao-tenancy.md:62`). No #geral, em 2023-10-17, Helena Duarte escreve: "a unificação do banco foi pra economizar no RDS", e Thiago responde "sim, a conta caiu bastante depois disso" (`contexto/slack/geral.md:103-104`). Helena não está na lista de participantes da reunião de 2022 (`contexto/atas/2022-05-20-reuniao-tenancy.md:7`).
- **Nome da coluna de clínica.** A alternativa descartada em 2019 é descrita com a coluna `clinica_id` (`contexto/atas/2019-04-02-kickoff-tecnico.md:59`); a opção escolhida em 2022 e o código usam `tenant_id` (`contexto/atas/2022-05-20-reuniao-tenancy.md:50`).

### 3.3 Rastros de `contexto/` contra o código no HEAD

- **Supervisor no worker.** "worker rodando no container `worker`, com supervisor reiniciando se cair" (`contexto/slack/arquitetura.md:42`, 2020-02-17). No HEAD não há ocorrência de "supervisor" em `docker/` nem em `docker-compose.yml`; o serviço `worker` roda `php artisan queue:work` direto (`docker-compose.yml:42`). A mensagem fala de produção; o compose é de desenvolvimento. O histórico teve uma configuração de supervisor para a VPS, `scripts/supervisor/horalis-worker.conf`, criada em `e4cf1d5` (2020-02-12) e removida em `cad4e26` (2021-06-08).
- **MinIO no compose.** "o disco s3 (minio no compose de dev)" (`contexto/slack/arquitetura.md:125`, 2021-08-10). O HEAD usa a imagem `adobe/s3mock:4.7.0` (`docker-compose.yml:72`) e não há ocorrência de "minio".
- **Header `X-Clinica`.** "o app manda o slug da clínica no login e no header X-Clinica, e o middleware ajusta o search_path antes do sanctum" (`contexto/slack/arquitetura.md:95`, 2021-02-18). No HEAD não há ocorrência de `X-Clinica` em `app/` nem em `routes/`; o slug vai no campo `clinica` do login (`app/Http/Controllers/Api/V1/AuthController.php:20-24`) e o tenant das rotas autenticadas vem do usuário do token (`app/Http/Middleware/IdentificarTenant.php`).
- **E-mail como canal de lembrete.** "o e-mail vira só uma implementação dela [...] um canal pra todo mundo, configurado no .env" (`contexto/slack/arquitetura.md:56-59`, 2020-03-10). No HEAD, `app/Lembretes/Canais/` tem `LogCanal.php`, `SmsTwilio.php` e `WhatsAppCloud.php`, sem canal de e-mail, e a lista de canais é fixa em `config/lembretes.php:7`; o `.env` escolhe só o driver de cada canal (`.env.example:45,50`).
- **Assinatura da interface.** A mensagem de 2020 descreve `CanalLembrete` com `enviar($paciente, $mensagem)` (`contexto/slack/arquitetura.md:56`); no HEAD a interface tem também `nome()` e `aceita()` (`app/Lembretes/CanalLembrete.php`).
- **Uso de `DB::table`.** A ata de 2022 lista como mitigação a "revisão obrigatória de qualquer uso de `withoutGlobalScopes` ou `DB::table`" (`contexto/atas/2022-05-20-reuniao-tenancy.md:59`). No HEAD, `DB::table` aparece em `app/Console/Commands/CriptografarDadosPacientes.php:22-40`. Registro só a ocorrência; os rastros não dizem se foi revisada.
- **`tenant_id` no payload dos jobs.** A ata de 2022 diz que "os jobs carregam o `tenant_id` no payload" (`contexto/atas/2022-05-20-reuniao-tenancy.md:52`) e tem a ação "Ajustar API `/api/v1` e jobs para carregar o tenant (token e payload)" (`:81`). No HEAD, o construtor do job recebe só `int $agendamentoId` (`app/Jobs/EnviarLembreteAgendamento.php:23`), e o escopo global só filtra quando há tenant ativo no contexto (`app/Tenancy/TenantScope.php:15`).
- **Comando `anexos:migrar-para-s3`.** Citado em 2021-08-12 (`contexto/slack/arquitetura.md:128`). Não existe em `app/Console/Commands/` no HEAD. Existiu no histórico: `app/Console/Commands/MigrarAnexosParaS3.php`, criado em `220dd2e` (2021-08-12) e removido em `d7a7363` (2022-08-09, "chore: remove comandos de migração já executados").

### 3.4 Rastros que o HEAD confirma

Anotados porque poupam conferência nas próximas etapas:

- Timeouts e tentativas descritos em 2024-03-12 (`contexto/slack/arquitetura.md:164-167`): `app/Jobs/EnviarLembreteAgendamento.php:17-21` (`$tries = 3`, `$timeout = 30`, `$backoff = [30, 120, 300]`), `docker-compose.yml:42` (`--tries=3 --timeout=60`), `config/queue.php:69` (`retry_after` 90).
- `withoutOverlapping` e o comando `lembretes:enfileirar` (`contexto/slack/arquitetura.md:19,31`): `app/Console/Kernel.php:15`.
- Casts `encrypted` em `cpf` e `notas_clinicas` e hash HMAC-SHA256 do CPF (`contexto/atas/2022-05-20-reuniao-tenancy.md:68-69`): `app/Models/Paciente.php:36`, `app/Models/Agendamento.php:52`, `app/Criptografia/HashCpf.php`.
- Trait `BelongsToTenant` e middleware de identificação (`contexto/atas/2022-05-20-reuniao-tenancy.md:51-52`): `app/Tenancy/BelongsToTenant.php`, `app/Http/Middleware/IdentificarTenant.php`.
- Testes de isolamento entre clínicas, listados como mitigação e como ação (`contexto/atas/2022-05-20-reuniao-tenancy.md:59`, `:83`): `tests/Feature/Tenancy/IsolamentoEntreClinicasTest.php`.
- Scout e Meilisearch revertidos (`contexto/slack/geral.md:80`): nenhuma ocorrência em `composer.json`, `app/`, `config/` ou `docker-compose.yml`.
- WhatsApp primeiro e SMS de fallback, com aceite do paciente (`contexto/slack/geral.md:85-86`): `config/lembretes.php:7`, `app/Lembretes/CanalComFallback.php`, migration `database/migrations/2023_09_06_104000_add_aceita_whatsapp_to_pacientes_table.php`.
- `composer.lock` versionado (`contexto/slack/arquitetura.md:156`): o arquivo existe na raiz.
- Pint (`contexto/slack/geral.md:49`): `pint.json` na raiz.

## 4. Mapa factual do HEAD

### Contêineres (`docker-compose.yml`, ambiente de desenvolvimento)

| Serviço | Imagem / build | O que roda | Linha |
|---|---|---|---|
| `nginx` | `nginx:1.27.5-alpine` | porta 8080 no host; repassa `.php` para `app:9000` via FastCGI (`docker/nginx/default.conf`) | `:11` |
| `app` | build de `docker/Dockerfile` (base `php:8.2.34-fpm-bookworm`) | PHP-FPM; na subida, `docker/entrypoint.sh` espera o Postgres e roda `migrate` e `db:seed` | `:21` |
| `worker` | mesma imagem do `app` | `php artisan queue:work redis --queue=notificacoes,default --tries=3 --timeout=60` | `:40` |
| `scheduler` | mesma imagem do `app` | `php artisan schedule:work` | `:44` |
| `postgres` | `postgres:16.15-alpine` | banco `horalis`; `docker/postgres/criar-banco-testes.sql` cria `horalis_test` | `:48` |
| `redis` | `redis:7.2.16-alpine` | fila, cache e sessão (`.env.example:19-22`) | `:63` |
| `s3` | `adobe/s3mock:4.7.0` | bucket `horalis-anexos`, porta 9090 no host | `:71` |

### Módulos principais (`app/`)

- `app/Http/Controllers/`: painel (agenda, agendamentos, anexos, pacientes, profissionais, lista de espera, login). Rotas em `routes/web.php`, sob os middlewares `auth` e `tenant` (`routes/web.php:21`), mais `GET /health` (`:12`).
- `app/Http/Controllers/Api/V1/`: API do app do paciente. Rotas em `routes/api.php`, prefixo `v1`: `POST /auth/token` e, sob `auth:sanctum` e `tenant`, `GET /horarios`, `GET`/`POST /agendamentos`, `DELETE /agendamentos/{id}` (`routes/api.php:8-16`).
- `app/Tenancy/`: `TenantContext`, `TenantScope`, trait `BelongsToTenant`; middleware em `app/Http/Middleware/IdentificarTenant.php`. Models que usam a trait: Agendamento, Anexo, Bloqueio, Disponibilidade, ListaEspera, Paciente, Profissional, Servico, User.
- `app/Agenda/Disponibilidade.php`: classe `Disponibilidade`, com o método `horariosLivres`.
- `app/Lembretes/`: interface `CanalLembrete`, `CanalComFallback`, `FabricaDeCanais`, canais em `app/Lembretes/Canais/`; job `app/Jobs/EnviarLembreteAgendamento.php`; comando `app/Console/Commands/EnfileirarLembretes.php`, agendado a cada 10 minutos (`app/Console/Kernel.php:15`).
- `app/Anexos/ArmazenamentoAnexos.php`: upload e URL temporária no disco `s3`.
- `app/Criptografia/HashCpf.php`: hash do CPF com a chave `CPF_HASH_KEY` (`config/app.php:133`).
- `app/Events/AgendamentoStatusAlterado.php` com os listeners `RegistrarMudancaDeStatus` e `AvisarListaEspera` (`app/Providers/EventServiceProvider.php`).
- Outros comandos: `pacientes:criptografar`, `relatorios:faltas` (`app/Console/Commands/`).
- Models em `app/Models/`: Agendamento, Anexo, Bloqueio, Disponibilidade, ListaEspera, Paciente, Profissional, Servico, Tenant, User. Migrations em `database/migrations/` (26 arquivos, de `2014_10_12_000000` a `2023_11_14_103000`).

### Integrações externas visíveis no código

- WhatsApp Cloud API: chamada HTTP para `graph.facebook.com` em `app/Lembretes/Canais/WhatsAppCloud.php:27`; configuração em `config/lembretes.php`.
- Twilio (SMS): chamada HTTP para `api.twilio.com` em `app/Lembretes/Canais/SmsTwilio.php:31`.
- Armazenamento S3: disco `s3` em `config/filesystems.php`, pacote `league/flysystem-aws-s3-v3` (`composer.json:12`).
- Sentry: pacote `sentry/sentry-laravel` (`composer.json:14`), `config/sentry.php`, captura em `app/Exceptions/Handler.php:27-28`.
- Autenticação da API: `laravel/sanctum` (`composer.json:10`), `config/sanctum.php`.

No `.env.example`, os dois canais de lembrete vêm com driver `log` (`:45`, `:50`), o DSN do Sentry vem vazio (`:55`) e `MAIL_MAILER=log` (`:30`).

## 5. Perguntas em aberto

Coisas que as fontes lidas até aqui não respondem. Ficam para as próximas etapas confirmarem no histórico do git ou marcarem como Needs Input.

- Como é a produção hoje (instâncias, banco gerenciado, balanceador)? O que existe são mensagens de 2021 a 2024 e o postmortem de 2022; o HEAD só tem o ambiente de desenvolvimento, e os arquivos de produção que o histórico teve (`scripts/`, removidos em `cad4e26`) são da VPS.
- A migração da VPS para a AWS e a ida para Laravel 10 aparecem no Slack só como aviso. Há discussão ou motivo em algum commit?
- Quando e por que saíram o canal de e-mail dos lembretes, o header `X-Clinica` e o MinIO do compose?
- As ações do postmortem com prazo em abril de 2022 foram feitas? Só uma tem confirmação nos rastros (`contexto/slack/arquitetura.md:145`).
- O que foi discutido na reunião de acompanhamento de 2022-06-03 e na call com a DPO, que não têm registro em `contexto/`? A data da call, 2022-05-02, é deduzida: o e-mail de 2022-05-03 (`contexto/emails/2022-05-03-dpo-criptografia.md:7`) fala em "call de ontem" (`:12`).
- A aplicação não foi executada nesta etapa; tudo na seção 4 vem da leitura dos arquivos.
