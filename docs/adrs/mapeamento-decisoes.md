# Mapeamento do histórico e decisões candidatas

Artefato intermediário da issue nº 2. Não é ADR nem rascunho de ADR: é o mapa que alimenta a redação das ADRs (issue nº 3) e o índice com os candidatos descartados (issue nº 5). Parte de `docs/adrs/notas-fontes.md`, que já traz o inventário das fontes e as divergências entre elas.

## Como ler

- **Escopo do histórico:** os 163 commits até o base (`683762f`). A aplicação vai de `c5c258b` (2019-04-01) a `989d7cc` (2025-11-18), 161 commits; os dois últimos (`c6caa5f`, `683762f`) só trazem `contexto/` e o enunciado.
- **Datas de commit:** data de autoria, como sai em `git log --date=short`. Nos 161 commits da aplicação a data de autoria e a de commit são iguais (conferido comparando `%ad` e `%cd`).
- **Datas de rastro:** a data escrita no próprio rastro (cabeçalho da ata, do e-mail ou carimbo da mensagem do Slack).
- **Referências:** `caminho:linha` aponta para o arquivo no HEAD. Trecho entre aspas é cópia literal da linha citada. Caminho marcado como "histórico" não existe mais no HEAD, mas aparece em `git log --oneline -- <caminho>`.
- **Needs Input:** nenhuma fonte lida responde. O texto ao lado diz o que falta. Nada aqui foi preenchido com o que parece razoável.
- **Regra dos 3 Es, como foi aplicada:** *estrutural* = muda a forma do sistema (contêineres, dados, integrações, fronteiras) e custa caro desfazer; *evidente* = as fontes registram que houve uma escolha (commit que a implementa e, de preferência, rastro com a discussão); *estável* = foi tomada para durar, não como teste, paliativo ou ajuste. Essa leitura dos três termos é minha, tirada do enunciado (`docs/adrs/ENUNCIADO.md:74`); o material do curso não está no repositório (ver dúvida 10).
- **Números 001 a 012:** provisórios, em ordem da data proposta. Quando duas decisões têm a mesma data, a ordem é a em que aparecem no rastro.

## 1. Candidatos que viram ADR

### 001 · `monolito-laravel-com-telas-em-blade`

- **O que mudou:** o sistema nasce como um monólito PHP com Laravel, com as telas renderizadas no servidor em Blade e sem front-end separado. O front-end que vinha no esqueleto do framework foi apagado no mesmo dia do primeiro commit.
- **Janela:** `c5c258b` (2019-04-01, primeiro commit, um dia antes da ata) → `5a498bb` (2019-04-04, layout base do painel em Blade).
- **Data proposta:** 2019-04-01, ancorada em `92b00f0` (2019-04-01, "remove frontend do skeleton, vamos de blade puro"), que cai na janela em qualquer leitura. O porquê continua vindo da ata de 2019-04-02 (`contexto/atas/2019-04-02-kickoff-tecnico.md:5`, decisão em `contexto/atas/2019-04-02-kickoff-tecnico.md:34`). Ver dúvida 7.
- **Commits:** `c5c258b` (2019-04-01, projeto inicial (laravel 5.8)); `92b00f0` (2019-04-01, remove frontend do skeleton, vamos de blade puro); `5a498bb` (2019-04-04, layout base do painel).
- **Arquivos:** no HEAD, `composer.json`, `resources/views/layouts/painel.blade.php`, `public/css/painel.css`, `routes/web.php`. No histórico, `webpack.mix.js` e `package.json` (apagados em `92b00f0`).
- **Porquê:** `contexto/atas/2019-04-02-kickoff-tecnico.md:38` — "o time (Rafael e Juliana) domina PHP e Laravel e já entregou projetos assim"; `contexto/atas/2019-04-02-kickoff-tecnico.md:39` — "com três meses de prazo, não há espaço para aprender stack nova nem para manter dois projetos (API + front)"; `contexto/atas/2019-04-02-kickoff-tecnico.md:40` — "as telas do MVP são formulários e listagens".
- **Alternativas:** `contexto/atas/2019-04-02-kickoff-tecnico.md:42` — "back-end em Node com uma SPA em React"; descarte em `contexto/atas/2019-04-02-kickoff-tecnico.md:43` — "ninguém do time tem experiência real com essa combinação".
- **Divergências:** nenhuma sobre o motivo. `docs/ARQUITETURA.md:11` descreve o mesmo desenho. Fato a registrar: o primeiro commit é da véspera da reunião que registra a decisão.
- **Status proposto:** Accepted. O HEAD continua um monólito Laravel com Blade (`resources/views/`); a versão do framework mudou (candidato descartado D7).
- **Relações:** 005 relates to 001 (`contexto/slack/arquitetura.md:82` — "a api mora no mesmo monolito, em routes/api.php").

### 002 · `isolamento-por-schema-por-clinica`

- **O que mudou:** cada clínica passa a ter um schema próprio no Postgres (`clinica_<slug>`); um middleware troca o `search_path` por requisição e os comandos `tenants:migrate` e `tenants:criar` cuidam das migrations e da criação de schemas.
- **Janela:** ata de 2019-04-02 (`contexto/atas/2019-04-02-kickoff-tecnico.md:57`) → `47031f4` (2019-05-17, comando `tenants:criar`).
- **Data proposta:** 2019-04-02, ancorada na ata (`contexto/atas/2019-04-02-kickoff-tecnico.md:57`).
- **Commits:** `3b304c1` (2019-05-06, wip tenancy); `7a4da6a` (2019-05-08, schema por clinica: migrations da clinica separadas e search_path no middleware); `797ec44` (2019-05-10, comando tenants:migrate); `a9fcba1` (2019-05-14, ajustes na agenda pra funcionar com o schema da clinica); `47031f4` (2019-05-17, comando pra criar clinica nova (tenants:criar)).
- **Arquivos:** só no histórico: `app/Http/Middleware/DefinirSchemaTenant.php`, `app/Tenancy/GerenciadorSchemas.php`, `app/Console/Commands/TenantsMigrate.php`, `app/Console/Commands/CriarTenant.php`, pasta `database/migrations/tenant`. No HEAD resta `database/migrations/2019_05_06_140000_create_tenants_table.php`.
- **Porquê:** `contexto/atas/2019-04-02-kickoff-tecnico.md:55` — "para que um erro de programação não exponha pacientes de uma clínica para outra" (orientação do advogado); `docs/ARQUITETURA.md:28` — "O isolamento por schema existe por causa da LGPD".
- **Alternativas:** `contexto/atas/2019-04-02-kickoff-tecnico.md:59` — "banco único com uma coluna `clinica_id` em cada tabela"; descarte em `contexto/atas/2019-04-02-kickoff-tecnico.md:60` — "basta uma consulta sem o filtro para mostrar dados de outra clínica".
- **Divergências:** nenhuma sobre o motivo; a ata e o documento de arquitetura dizem o mesmo. A alternativa descartada aqui é, em essência, a que foi adotada em 2022 (011), com outro nome de coluna (`tenant_id`).
- **Status proposto:** Superseded. Desfeita por `827b1b7` (2022-06-28, refactor: remove schema por clínica), depois da decisão registrada em `contexto/atas/2022-05-20-reuniao-tenancy.md:55`.
- **Relações:** superseded by 011 (`contexto/atas/2022-05-20-reuniao-tenancy.md:53` — "o comando `tenants:migrate` deixa de existir").

### 003 · `fila-redis-com-worker-dedicado-para-lembretes`

- **O que mudou:** o envio dos lembretes sai de dentro do comando agendado (síncrono) e passa para um job por lembrete, numa fila Redis processada por um worker separado. O comando vira `lembretes:enfileirar` e a fila se chama `notificacoes`.
- **Janela:** 2020-02-11 (`contexto/slack/arquitetura.md:12`, primeira mensagem do problema) → `8142e75` (2020-02-27, evita lembrete duplicado na fila).
- **Data proposta:** 2020-02-12, ancorada em `contexto/slack/arquitetura.md:31` — "fechado: redis + worker dedicado". O commit `e4cf1d5` é do mesmo dia.
- **Commits:** `e4cf1d5` (2020-02-12, redis e worker no docker-compose); `2fb26b9` (2020-02-13, job de envio do lembrete); `d79772d` (2020-02-17, lembretes:enviar vira lembretes:enfileirar); `6252025` (2020-02-19, tabela de failed jobs); `8142e75` (2020-02-27, evita lembrete duplicado na fila).
- **Arquivos:** no HEAD, `app/Jobs/EnviarLembreteAgendamento.php`, `app/Console/Commands/EnfileirarLembretes.php`, `app/Console/Kernel.php`, `config/queue.php`, `docker-compose.yml` (serviço `worker`). No histórico, `app/Console/Commands/EnviarLembretes.php` e `scripts/supervisor/horalis-worker.conf`.
- **Porquê:** `contexto/slack/arquitetura.md:14` — "a próxima execução começa antes da anterior acabar e as duas pegam os mesmos agendamentos"; `contexto/slack/arquitetura.md:16` — "o envio é síncrono, uma conexão smtp por e-mail, e o smtp da VPS fica lento de tarde".
- **Alternativas:** só `withoutOverlapping` (`contexto/slack/arquitetura.md:18` — "resolve a duplicação, não o tempo"); driver `database` (`contexto/slack/arquitetura.md:25` — "o worker fica fazendo polling e lock na tabela jobs o tempo todo"; `contexto/slack/arquitetura.md:26` — "em qual schema essa tabela ficaria"); SQS (`contexto/slack/arquitetura.md:28` — "não vou abrir conta na aws só pra ter fila").
- **Divergências:** nenhuma sobre o motivo. Needs Input: Rafael diz que reveria o SQS "se um dia a gente for pra lá" (`contexto/slack/arquitetura.md:28`); a empresa foi para a AWS em 2021 (007) e nenhuma fonte diz se a revisão aconteceu. O HEAD continua com Redis (`.env.example:21`).
- **Status proposto:** Accepted. Vigente no HEAD; os parâmetros do job mudaram em 2024 (descartado D12).
- **Relações:** 004 depends on 003 (`contexto/slack/arquitetura.md:56` — "o job não chama o Twilio direto"; no código, `850b301` troca o `Mail::to` por `$canal->enviar` dentro de `app/Jobs/EnviarLembreteAgendamento.php`, o job da fila); 009 relates to 003 (o mesmo Redis serve à fila e à sessão: `docs/postmortems/2022-04-12-deploy-travado.md:30` — "Redis gerenciado (ElastiCache) para fila e sessões"; `contexto/slack/arquitetura.md:126`).

### 004 · `sms-via-twilio-com-interface-de-canal-de-lembrete`

- **O que mudou:** o lembrete deixa de sair só por e-mail e passa a sair por SMS, por um provedor externo (Twilio). O job passa a falar com uma interface `CanalLembrete`; e-mail e SMS viram implementações dela, e um único canal vale para todas as clínicas, escolhido por configuração.
- **Janela:** 2020-03-10 (`contexto/slack/arquitetura.md:46`) → `ecca671` (2020-03-16, config dos lembretes no env). No mesmo dia, `contexto/slack/arquitetura.md:65` registra "SMS em produção nas 3 parceiras primeiro".
- **Data proposta:** 2020-03-10, ancorada em `contexto/slack/arquitetura.md:53` — "vamos de SMS". O commit `850b301` é do mesmo dia.
- **Commits:** `850b301` (2020-03-10, interface de canal pros lembretes); `8aad430` (2020-03-12, canal de sms (twilio)); `ecca671` (2020-03-16, config dos lembretes no env). Depois: `8e6ba6a` (2020-07-08, canal log pros lembretes em dev).
- **Arquivos:** no HEAD, `app/Lembretes/CanalLembrete.php`, `app/Lembretes/Canais/SmsTwilio.php`, `app/Lembretes/Canais/LogCanal.php`, `config/lembretes.php`. No histórico, `app/Lembretes/Canais/EmailCanal.php` e `app/Mail/LembreteConsulta.php`.
- **Porquê:** `contexto/slack/arquitetura.md:46` — "paciente não lê e-mail"; `contexto/slack/arquitetura.md:47` — "faltas subiram pra 22% em fevereiro"; `contexto/slack/arquitetura.md:53` — "ficar só no e-mail não resolve as faltas". Da interface: `contexto/slack/arquitetura.md:55` — "um dia vai ter WhatsApp, deixa preparado"; `contexto/slack/arquitetura.md:57` — "quando vier whatsapp é só mais uma".
- **Alternativas:** continuar no e-mail mudando texto e horário (`contexto/slack/arquitetura.md:51`, descartada em `contexto/slack/arquitetura.md:52` — "o paciente não abre o e-mail, não é questão de horário"); WhatsApp já em 2020 (`contexto/slack/arquitetura.md:50` — "whatsapp oficial hoje é bem burocrático"); canal por clínica (`contexto/slack/arquitetura.md:59` — "por enquanto simples: um canal pra todo mundo, configurado no .env"). Needs Input: outros provedores de SMS; a única fonte é `contexto/slack/arquitetura.md:54` — "olhei o Twilio, API simples e tem número brasileiro", sem comparação.
- **Divergências:** nenhuma sobre o motivo. Entre rastro e código: a mensagem descreve a interface com um método (`contexto/slack/arquitetura.md:56`); ela nasceu com dois, `nome` e `enviar`, em `850b301`; no HEAD tem três (`app/Lembretes/CanalLembrete.php`), e o terceiro, `aceita`, veio em `16d93d2` (012).
- **Status proposto:** Accepted. A interface e o canal de SMS continuam no HEAD; o SMS deixou de ser o canal principal em 2023 (012).
- **Relações:** depends on 003 (o canal é chamado de dentro do job da fila, `850b301`); amended by 012 (`contexto/slack/geral.md:90` — "entrou como mais uma implementação do `CanalLembrete`").

### 005 · `api-rest-versionada-na-url-dentro-do-monolito`

- **O que mudou:** o sistema ganha uma API REST para o app do paciente, dentro do mesmo monólito, com a versão na URL (`/api/v1`). Até então tudo era Blade.
- **Janela:** 2021-02-17 (`contexto/slack/arquitetura.md:80`) → `b267361` (2021-03-17, último dos endpoints do escopo). `contexto/slack/arquitetura.md:100` registra "/api/v1 em produção" em 2021-03-24.
- **Data proposta:** 2021-02-17, ancorada em `contexto/slack/arquitetura.md:93` — "fechado: REST, /api/v1, Sanctum com um token por dispositivo".
- **Commits:** `e75f608` (2021-03-04, feat(api): login do paciente por token; cria o prefixo `v1` em `routes/api.php`); `c1f87bc` (2021-03-09, feat(api): horários livres do profissional); `5d1b376` (2021-03-11, feat(api): agendamentos do paciente); `b267361` (2021-03-17, feat(api): cancelamento pelo app); `4f09b9c` (2021-03-23, test(api): endpoints da v1).
- **Arquivos:** no HEAD, `routes/api.php`, `app/Http/Controllers/Api/V1/AuthController.php`, `app/Http/Controllers/Api/V1/HorarioController.php`, `app/Http/Controllers/Api/V1/AgendamentoController.php`, `app/Http/Resources/AgendamentoResource.php`.
- **Porquê:** `contexto/slack/arquitetura.md:83` — "app de loja não dá pra forçar atualização, tem paciente que vai ficar meses com a versão velha instalada"; `contexto/slack/arquitetura.md:84` — "se mudar muito, vira /api/v2 e a v1 continua viva até o pessoal atualizar".
- **Alternativas:** versão no header (`contexto/slack/arquitetura.md:85`), descartada em `contexto/slack/arquitetura.md:86` — "na URL é mais fácil de enxergar no log e de rotear". Needs Input: (1) por que a API ficou no mesmo monólito; `contexto/slack/arquitetura.md:82` só afirma; (2) por que REST e não GraphQL, que era o plano escrito em 2019 (`docs/ARQUITETURA.md:69` — "App do paciente em React Native, consumindo uma API GraphQL"); nenhuma fonte de 2021 cita GraphQL.
- **Divergências:** nenhuma sobre o motivo. O plano de 2019 (GraphQL) e a decisão de 2021 (REST) diferem, sem fonte que explique a mudança.
- **Status proposto:** Accepted. `contexto/slack/arquitetura.md:157` (2023-08-01) — "o app 3.0 continua usando /api/v1, não precisou de v2"; o HEAD só tem `v1`.
- **Relações:** relates to 001; 006 depends on 005.

### 006 · `autenticacao-da-api-com-sanctum`

- **O que mudou:** o paciente se autentica na API com token opaco do Laravel Sanctum, guardado no banco, um por dispositivo.
- **Janela:** 2021-02-17 (`contexto/slack/arquitetura.md:88`) → `e75f608` (2021-03-04).
- **Data proposta:** 2021-02-17, ancorada em `contexto/slack/arquitetura.md:93` (mesma mensagem de fechamento de 005).
- **Commits:** `4381c6b` (2021-03-02, feat(api): instala sanctum); `e75f608` (2021-03-04, feat(api): login do paciente por token). Depois: `7e10085` (2021-04-20, feat: senha do app na ficha do paciente).
- **Arquivos:** no HEAD, `config/sanctum.php`, `database/migrations/2019_12_14_000001_create_personal_access_tokens_table.php`, `app/Http/Controllers/Api/V1/AuthController.php`, `composer.json`.
- **Porquê:** `contexto/slack/arquitetura.md:91` — "token opaco guardado no banco, revogar é apagar a linha"; `contexto/slack/arquitetura.md:92` — "é oficial do laravel, menos uma dependência de terceiro".
- **Alternativas:** JWT com `tymon/jwt-auth` (`contexto/slack/arquitetura.md:88`); objeção em `contexto/slack/arquitetura.md:89` — "jwt stateless é chato de revogar"; remendos citados em `contexto/slack/arquitetura.md:90` — "blacklist no cache, ou token curto com refresh".
- **Divergências:** nenhuma sobre o motivo. Entre rastro e código: em 2021 a tabela de tokens ficava no schema da clínica e o app mandava o header `X-Clinica` (`contexto/slack/arquitetura.md:95`); isso mudou com 011 (`9356b12`, 2022-07-12), e hoje o tenant vem do dono do token.
- **Status proposto:** Accepted. `laravel/sanctum` em `composer.json` e `auth:sanctum` em `routes/api.php` no HEAD.
- **Relações:** depends on 005; relates to 011 (`contexto/atas/2022-05-20-reuniao-tenancy.md:52` — "um middleware identifica a clínica do usuário logado (ou do token, na API)").

### 007 · `migracao-da-vps-para-a-aws`

- **O que mudou:** a produção sai da VPS única (nginx, PHP-FPM, Postgres e cron no mesmo servidor) e vai para a AWS, com banco gerenciado (RDS), Redis gerenciado (ElastiCache), aplicação e worker. Os scripts de deploy da VPS saem do repositório.
- **Janela:** `contexto/slack/arquitetura.md:105` (2021-06-07, primeiro registro que nomeia a migração) → `cad4e26` (2021-06-08, remove os scripts da VPS). Um sinal possível, mais antigo e sem fonte que o ligue à migração, é `69b2887` (2021-05-11).
- **Data proposta:** 2021-06-07, ancorada em `contexto/slack/arquitetura.md:105` — "a migração da VPS pra AWS terminou na sexta". É o único rastro que nomeia a mudança, e já a registra como concluída. O commit firme ao lado é `cad4e26` (2021-06-08). Ver dúvida 7.
- **Commits:** `cad4e26` (2021-06-08, chore: remove script de deploy da vps). Possivelmente ligados, sem fonte que faça a ligação: `69b2887` (2021-05-11, chore: configuração para rodar atrás do load balancer; só mexe em `app/Http/Middleware/TrustProxies.php` e troca `LOG_CHANNEL` para `stderr` no `.env.example`; a mensagem fala em load balancer, não em AWS), `d93c79b` (2021-06-15, feat(infra): scheduler em contêiner próprio) e `3f8c39d` (2021-06-22, feat: rota de health check).
- **Arquivos:** no histórico, `scripts/deploy.sh`, `scripts/crontab` (criados em `48fa4b5`, 2019-06-25) e `scripts/supervisor/horalis-worker.conf`. O HEAD não tem arquivo de infraestrutura de produção.
- **Porquê:** Needs Input. Nenhuma fonte diz por que a empresa saiu da VPS, quem decidiu nem quando. `contexto/LEIA-ME.md:13` avisa que "Há decisões que aparecem só depois de tomadas". O que as fontes têm são queixas soltas sobre a VPS, nenhuma ligada à migração: `contexto/slack/arquitetura.md:25` — "já fica apertado na VPS de tarde" (2020-02-12); `contexto/slack/arquitetura.md:68` — "o disco da VPS tá em 85%" (2020-05-06).
- **Alternativas:** Needs Input. Nenhuma fonte cita outro provedor nem a opção de ampliar a VPS.
- **Divergências:** nenhuma sobre o motivo, porque nenhuma fonte dá um. `docs/ARQUITETURA.md:63` ainda descreve a produção "numa única VPS"; o estado posterior está em `docs/postmortems/2022-04-12-deploy-travado.md:27` — "Postgres gerenciado na AWS (RDS)" e em `contexto/emails/2022-05-03-dpo-criptografia.md:20` — "o banco na AWS".
- **Status proposto:** Accepted. Nenhuma fonte registra saída da AWS; `contexto/slack/arquitetura.md:159` (2024-02-07) ainda fala em "atualização do RDS".
- **Relações:** 008 depends on 007 e 009 depends on 007 (`contexto/slack/arquitetura.md:113` — "a segunda instância da aplicação atrás do balanceador"; `contexto/slack/arquitetura.md:122` — "a sessão vai pro Redis, que a gente já tem no ElastiCache").

### 008 · `anexos-no-s3-com-url-pre-assinada`

- **O que mudou:** os anexos saem do disco local do servidor e vão para um bucket S3 privado; o download passa a ser por URL temporária pré-assinada. Os arquivos existentes foram copiados por um comando.
- **Janela:** 2021-08-10 (`contexto/slack/arquitetura.md:114`) → `220dd2e` (2021-08-12). `contexto/slack/arquitetura.md:131` (2021-08-18) registra a cópia concluída em produção.
- **Data proposta:** 2021-08-10, ancorada em `contexto/slack/arquitetura.md:121` — "anexos vão pro S3". O commit `72295a3` é do mesmo dia.
- **Commits:** `72295a3` (2021-08-10, feat: disco s3 e serviço s3 local no compose); `1eec607` (2021-08-11, feat: anexos no s3 com url temporária); `220dd2e` (2021-08-12, chore: comando para migrar anexos locais para o s3). Correção: `6ac7756` (2021-08-24, fix: content-type dos anexos).
- **Arquivos:** no HEAD, `app/Anexos/ArmazenamentoAnexos.php`, `app/Http/Controllers/AnexoController.php`, `config/filesystems.php`, `docker-compose.yml` (serviço `s3`). No histórico, `app/Console/Commands/MigrarAnexosParaS3.php` (apagado em `d7a7363`, 2022-08-09; o mesmo commit tira o disco local `anexos` de `config/filesystems.php`, último resto do armazenamento antigo no código).
- **Porquê:** `contexto/slack/arquitetura.md:116` — "upload caiu numa instância e o download na outra". Da URL pré-assinada: `contexto/slack/arquitetura.md:121` — "o arquivo nunca fica público".
- **Alternativas:** Needs Input. O canal não registra outra opção de armazenamento (volume compartilhado, por exemplo). A única outra medida citada é provisória: `contexto/slack/arquitetura.md:119` — "tira a segunda instância por enquanto".
- **Divergências:** nenhuma sobre o motivo. Entre rastro e código: o rastro fala em MinIO no compose (`contexto/slack/arquitetura.md:125`); era verdade em `72295a3` e deixou de ser em `23ac85a` (2025-07-08), que trocou a imagem por `adobe/s3mock` (`docker-compose.yml:72`).
- **Status proposto:** Accepted. `app/Anexos/ArmazenamentoAnexos.php:14` usa o disco `s3`.
- **Relações:** depends on 007; relates to 009 (`contexto/slack/arquitetura.md:122` — "no mesmo movimento").

### 009 · `sessoes-no-redis`

- **O que mudou:** a sessão do painel sai de arquivo em disco e vai para o Redis.
- **Janela:** 2021-08-10 (`contexto/slack/arquitetura.md:117`) → `4e96d46` (2021-08-17). Em produção em 2021-08-18 (`contexto/slack/arquitetura.md:131`).
- **Data proposta:** 2021-08-10, ancorada em `contexto/slack/arquitetura.md:122`.
- **Commits:** `4e96d46` (2021-08-17, feat: sessões no redis).
- **Arquivos:** no HEAD, `config/session.php`, `.env.example`, `config/cache.php`.
- **Porquê:** `contexto/slack/arquitetura.md:118` — "sessão também tá em arquivo, storage/framework/sessions. trocou de instância, perdeu a sessão"; `contexto/slack/arquitetura.md:122` — "que a gente já tem no ElastiCache".
- **Alternativas:** Needs Input. Nenhuma fonte cita outra opção (sessão no banco, sessão presa à instância no balanceador). Também Needs Input: o mesmo commit troca `CACHE_DRIVER` de `file` para `redis` e nenhum rastro fala do cache.
- **Divergências:** nenhuma.
- **Status proposto:** Accepted. `config/session.php:21` tem `redis` como padrão.
- **Relações:** depends on 007; relates to 008; relates to 003.

### 010 · `criptografia-de-campo-para-cpf-e-notas-clinicas`

- **O que mudou:** `cpf` e `notas_clinicas` passam a ser gravados criptografados pela aplicação (cast `encrypted`), e a busca por CPF passa a usar uma coluna `cpf_hash` (HMAC com chave própria). Os dados existentes foram convertidos por um comando.
- **Janela:** 2022-05-03 (`contexto/emails/2022-05-03-dpo-criptografia.md:7`) → `1896d92` (2022-05-17). `contexto/atas/2022-05-20-reuniao-tenancy.md:72` — "já estão em produção desde 17/05". Os testes vieram em `0b019de` (2022-05-24).
- **Data proposta:** 2022-05-03, a data do próprio rastro: o e-mail da DPO (`contexto/emails/2022-05-03-dpo-criptografia.md:7`) com a orientação (`contexto/emails/2022-05-03-dpo-criptografia.md:16`). O aceite de Rafael é do dia seguinte (`contexto/emails/2022-05-03-dpo-criptografia.md:47`, `contexto/emails/2022-05-03-dpo-criptografia.md:52` — "Vamos fazer a criptografia de CPF e notas clínicas antes de qualquer unificação"). Ver dúvida 7.
- **Commits:** `1be1d22` (2022-05-10, feat: criptografia de cpf e notas clínicas); `98ff77d` (2022-05-12, feat: busca de paciente por cpf com hash); `1896d92` (2022-05-17, chore: comando para criptografar dados existentes); `0b019de` (2022-05-24, test: criptografia de campos e busca por cpf).
- **Arquivos:** no HEAD, `app/Models/Paciente.php`, `app/Models/Agendamento.php`, `app/Criptografia/HashCpf.php`, `app/Console/Commands/CriptografarDadosPacientes.php`, `database/migrations/2022_05_10_142000_altera_cpf_para_text_em_pacientes.php`, `database/migrations/2022_05_12_110000_add_cpf_hash_to_pacientes_table.php`, `tests/Feature/CriptografiaTest.php`.
- **Porquê:** `contexto/emails/2022-05-03-dpo-criptografia.md:14` — "isso não é proibido, mas muda o nível de proteção"; `contexto/emails/2022-05-03-dpo-criptografia.md:16` — "Notas clínicas e CPF precisam de criptografia em nível de campo."; do hash: `contexto/emails/2022-05-03-dpo-criptografia.md:23` — "o CPF criptografado não pode ser pesquisado diretamente". A ata repete o motivo: `contexto/atas/2022-05-20-reuniao-tenancy.md:60`.
- **Alternativas:** ficar só com a criptografia em repouso do banco (`contexto/emails/2022-05-03-dpo-criptografia.md:19` — "A criptografia em repouso do banco gerenciado não basta."); criptografar depois de unificar (`contexto/emails/2022-05-03-dpo-criptografia.md:26` — "Não recomendo fazer as duas coisas ao mesmo tempo"). Needs Input: por que o cast `encrypted` do Laravel e HMAC-SHA256, e não outra técnica; a ata só registra a escolha (`contexto/atas/2022-05-20-reuniao-tenancy.md:68`, `contexto/atas/2022-05-20-reuniao-tenancy.md:69`).
- **Divergências:** nenhuma sobre o motivo. Lacuna: a call de 2022-05-02 com a DPO e o resumo enviado a ela não estão em `contexto/` (`contexto/emails/2022-05-03-dpo-criptografia.md:12`).
- **Status proposto:** Accepted. `app/Models/Paciente.php:36` e `app/Models/Agendamento.php:52` mantêm o cast.
- **Relações:** 011 depends on 010 (`contexto/atas/2022-05-20-reuniao-tenancy.md:66` — "A unificação só começa depois que estiver em produção a criptografia de campos pedida pela DPO").

### 011 · `schema-unico-com-tenant-id-e-escopo-global`

- **O que mudou:** os schemas por clínica são unificados num schema só; as tabelas ganham `tenant_id`, um escopo global nos models filtra por clínica, um middleware identifica o tenant da requisição e as migrations voltam ao `php artisan migrate` comum. Os comandos `tenants:*` deixam de existir.
- **Janela:** `a3612e0` (2022-04-14, postmortem com a ação `docs/postmortems/2022-04-12-deploy-travado.md:80` — "Avaliar o modelo de multi-tenancy") → `9356b12` (2022-07-12, a API passa a identificar o tenant pelo token). A remoção do modelo antigo é `827b1b7` (2022-06-28); `contexto/slack/arquitetura.md:147` (2022-06-27) registra "janela de sábado concluída".
- **Data proposta:** 2022-05-20, ancorada na ata (`contexto/atas/2022-05-20-reuniao-tenancy.md:5`, opção escolhida em `contexto/atas/2022-05-20-reuniao-tenancy.md:55`).
- **Commits:** `396964c` (2022-06-07, feat: escopo global de tenant nos models); `e75b0d0` (2022-06-08, feat: middleware IdentificarTenant); `08fab1a` (2022-06-09, feat: tabelas da clínica no schema public com tenant_id); `f60eb60` (2022-06-14, chore: comando para copiar os dados dos schemas); `f61f605` (2022-06-21, test: isolamento entre clínicas); `827b1b7` (2022-06-28, refactor: remove schema por clínica); `9356b12` (2022-07-12, fix(api): tenant identificado pelo dono do token). Limpeza: `d7a7363` (2022-08-09, chore: remove comandos de migração já executados).
- **Arquivos:** no HEAD, `app/Tenancy/BelongsToTenant.php`, `app/Tenancy/TenantScope.php`, `app/Tenancy/TenantContext.php`, `app/Http/Middleware/IdentificarTenant.php`, `database/migrations/2022_06_09_162000_add_tenant_id_to_tabelas_da_clinica.php`, `database/migrations/2022_06_28_113000_remove_schema_from_tenants_table.php`, `tests/Feature/Tenancy/IsolamentoEntreClinicasTest.php`. No histórico, `app/Console/Commands/UnificarSchemas.php` e `app/Http/Middleware/IdentificarTenantPorCabecalho.php`.
- **Porquê:** `contexto/atas/2022-05-20-reuniao-tenancy.md:16` — "o tempo de migration cresce com o número de clínicas"; `contexto/atas/2022-05-20-reuniao-tenancy.md:17` — "durante o deploy existe um estado misto"; `contexto/atas/2022-05-20-reuniao-tenancy.md:55` — "A migration passa a rodar uma vez só, independentemente do número de clínicas, e o deploy deixa de ter estado misto". Origem no incidente: `docs/postmortems/2022-04-12-deploy-travado.md:57`.
- **Alternativas:** (a) manter os schemas e migrar em paralelo (`contexto/atas/2022-05-20-reuniao-tenancy.md:27` — "Só reduz o tempo; não muda a natureza do problema."); (b) um banco por clínica (`contexto/atas/2022-05-20-reuniao-tenancy.md:33` — "Piora o problema de migração"); (c) RLS do Postgres (`contexto/atas/2022-05-20-reuniao-tenancy.md:41` — "conflita com o pool de conexões"; `contexto/atas/2022-05-20-reuniao-tenancy.md:42` — "ninguém do time domina RLS").
- **Divergências sobre o motivo:**
  - Fonte A, ata de 2022-05-20: `contexto/atas/2022-05-20-reuniao-tenancy.md:62` — "**Não foi motivo da escolha**; Rafael pediu para não vender a mudança internamente como economia, porque o motivo é o deploy". A mesma linha trata a economia de RDS como "Efeito colateral bem-vindo, citado pelo Thiago".
  - Fonte B, #geral em 2023-10-17: `contexto/slack/geral.md:103` — "a unificação do banco foi pra economizar no RDS" (Helena Duarte); `contexto/slack/geral.md:104` — "sim, a conta caiu bastante depois disso" (Thiago Fonseca).
  - Fatos para a ADR decidir: a ata foi escrita no dia da decisão por um participante (`contexto/atas/2022-05-20-reuniao-tenancy.md:8`); Helena não está na lista de participantes (`contexto/atas/2022-05-20-reuniao-tenancy.md:7`); a mensagem do #geral é de 17 meses depois; `contexto/LEIA-ME.md:15` avisa que "As pessoas falam de memória."; Thiago estava na reunião, e o que ele confirma em 2023 é que a conta caiu, o que bate com o efeito colateral da ata.
- **Outras diferenças entre a ata e o código** (não são sobre o motivo): a ata diz que "os jobs carregam o `tenant_id` no payload" (`contexto/atas/2022-05-20-reuniao-tenancy.md:52`), e o job no HEAD recebe só o id do agendamento (`app/Jobs/EnviarLembreteAgendamento.php:23`). O job carregava `tenantId` desde que foi criado em `2fb26b9` (2020-02-13), e foi o próprio commit da unificação, `827b1b7`, que tirou o campo do construtor: o contrário do que a ata registra; o commit `827b1b7` criou um middleware por header `X-Clinica` para a API, removido duas semanas depois em `9356b12`. Lacunas: não há ata da reunião de 2022-06-03 (`contexto/atas/2022-05-20-reuniao-tenancy.md:88`) nem registro do ensaio da migração.
- **Consequência negativa com fonte:** a reescrita de `app/Console/Commands/EnfileirarLembretes.php` em `827b1b7` trocou o `whereBetween` com `now()` do PHP por `whereRaw` com `now()` e `interval '24 hours'` do Postgres, e os lembretes passaram a sair 3 horas adiantados. `contexto/slack/geral.md:32` — "isso veio na reescrita do comando na unificação, em junho?"; `contexto/slack/geral.md:33` — "veio. lembrete de 24h chegando 27h antes ninguém percebe". Corrigido em `81c9949` (2022-11-08, fix: lembretes saindo 3h adiantados). A correção em si não é ADR (D11).
- **Status proposto:** Accepted. Vigente no HEAD.
- **Relações:** supersedes 002; depends on 010; relates to 006.

### 012 · `whatsapp-como-canal-principal-com-fallback-para-sms`

- **O que mudou:** o WhatsApp, pela Cloud API da Meta, vira o canal principal dos lembretes em todas as clínicas, só para pacientes com aceite; sem aceite ou em caso de falha, sai SMS. A configuração deixa de ser um canal único e vira uma cadeia fixa `whatsapp` → `sms`.
- **Janela:** `174d1ba` (2023-09-05, primeiro registro datado) → `16d93d2` (2023-09-12). Testes em `0e38e8f` (2023-09-19).
- **Data proposta:** 2023-09-12, ancorada em `contexto/slack/geral.md:85` — "a partir de hoje o WhatsApp é o canal principal dos lembretes em todas as clínicas. SMS fica de fallback". O commit `16d93d2` é do mesmo dia.
- **Commits:** `174d1ba` (2023-09-05, feat: canal de whatsapp pela cloud api); `e1dc55f` (2023-09-06, feat: opt-in de whatsapp no cadastro do paciente); `16d93d2` (2023-09-12, feat: whatsapp como canal principal com fallback para sms); `0e38e8f` (2023-09-19, test: fallback dos canais de lembrete).
- **Arquivos:** no HEAD, `app/Lembretes/Canais/WhatsAppCloud.php`, `app/Lembretes/CanalComFallback.php`, `app/Lembretes/FabricaDeCanais.php`, `config/lembretes.php`, `database/migrations/2023_09_06_104000_add_aceita_whatsapp_to_pacientes_table.php`.
- **Porquê:** `contexto/slack/geral.md:87` — "faltas caíram de 18% pra 11%"; `contexto/slack/geral.md:94` — "é caro por mensagem e paciente lê muito menos que whatsapp".
- **Alternativas:** ficar só no SMS (`contexto/slack/geral.md:93`, respondida em `contexto/slack/geral.md:94`); usar um BSP (`contexto/slack/geral.md:95`), descartado em `contexto/slack/geral.md:96` — "cobram por mensagem em cima do que a meta já cobra, e seria mais um intermediário guardando dado de paciente". Needs Input: (1) por que o aceite do paciente é exigido; `contexto/slack/geral.md:86` dá a regra, não o motivo; (2) por que o SMS ficou como fallback em vez de sair.
- **Divergências:** nenhuma sobre o motivo. Needs Input sobre o piloto: a mensagem fala em "piloto (40 clínicas, julho e agosto)" (`contexto/slack/geral.md:87`), mas o primeiro commit com código de WhatsApp é `174d1ba`, de 2023-09-05; nenhuma fonte diz como o piloto rodou antes disso.
- **Status proposto:** Accepted. `config/lembretes.php:7` no HEAD.
- **Relações:** amends 004 (a interface e o SMS continuam; mudam o canal principal e a regra de escolha: `contexto/slack/geral.md:90` — "com uma cadeia que tenta o whatsapp e cai pro sms"). Ver dúvida 8.

## 2. Candidatos avaliados e descartados

Cada item traz a evidência e o E que falhou. "Vai para" indica onde o fato deve aparecer mesmo sem ADR própria.

| # | Candidato | Evidência | Por que fica de fora (3 Es) | Vai para |
|---|---|---|---|---|
| D1 | Lembrete por e-mail enviado de forma síncrona por comando no cron (2019) | `2187466` (2019-06-04); `contexto/atas/2019-04-02-kickoff-tecnico.md:50`; `contexto/slack/arquitetura.md:8` — "por enquanto síncrono mesmo, são 3 clínicas" | Não é estável: nasceu como provisório e foi trocado oito meses depois. Sem alternativa discutida. Ver dúvida 5 | contexto de 003 e 004 |
| D2 | Hospedagem numa VPS única (2019) | `48fa4b5` (2019-06-25); `contexto/atas/2019-04-02-kickoff-tecnico.md:48` — "uma VPS contratada pelo Rafael"; `docs/ARQUITETURA.md:63` | Estrutural, mas não evidente como decisão: a ata anota a VPS como coisa já contratada pelo Rafael, sem escolha discutida; o histórico só tem o script de deploy (`48fa4b5`), não uma troca de hospedagem. É o contrário de 007, que não tem o porquê mas tem a mudança provada (dúvida 11). Ver dúvida 5 | contexto de 007 |
| D3 | PostgreSQL como banco | `contexto/atas/2019-04-02-kickoff-tecnico.md:47` — "o Rafael já deixou configurado"; `config/database.php` | Estrutural e estável, mas não evidente como decisão: a ata registra o banco como já configurado, não como escolha feita ou discutida na reunião, e o histórico não tem commit que mostre uma troca. Não é a falta do porquê que tira o item (007 também não tem): é a falta de registro de que houve uma escolha | contexto de 001 e 002; HLD |
| D4 | Anexos em disco local e sessão em arquivo (2019) | `33e9bfb` (2019-06-07); `docs/ARQUITETURA.md:55`; `docs/ARQUITETURA.md:59` | Sem registro de escolha nem de alternativa: a sessão em arquivo é o padrão do framework, e o disco `anexos` foi criado em `33e9bfb` sem discussão em nenhum rastro. Não evidentes. Desfeitos em 008 e 009 | contexto de 008 e 009 |
| D5 | App em React Native com API GraphQL e microsserviço de agenda | `docs/ARQUITETURA.md:69`; `docs/ARQUITETURA.md:70`; no histórico, "graphql" só aparece no commit do próprio documento (`fd9a487`) | Intenção escrita em "Próximos passos", nunca implementada nem discutida em outro rastro. Não evidente e não estável. Também não é Rejected: nenhuma fonte registra a rejeição | Needs Input de 005; HLD (a agenda está em `app/Agenda/Disponibilidade.php`, dentro do monólito) |
| D6 | Sentry para erros | `2bc64ae` (2019-09-10); `config/sentry.php`; `docs/postmortems/2022-04-12-deploy-travado.md:31` | Integração de observabilidade, pouco estrutural; nenhuma fonte dá motivo ou alternativa. Ver dúvida 9 | HLD (observabilidade) e C4 |
| D7 | Upgrades do framework e do PHP (Laravel 6, 8, 9, 10) e `composer.lock` versionado | `5f57d55` (2019-12-10); `2069974` (2021-01-12); `9cae2ef` (2022-09-13); `40d1dc9` (2023-07-11); `contexto/slack/arquitetura.md:156` — "nada, só dependência" | Manutenção de rotina; não muda a estrutura | HLD (versões atuais) |
| D8 | Atualizações de dependências | `eb3dad3` (2020-06-10); `70b1928` (2021-12-07); `30f1859` (2022-12-06); `4e03756` (2024-09-24) | Rotina; não estrutural | não se aplica |
| D9 | Formatador: php-cs-fixer e depois Pint | `d747518` (2019-04-25); `d179407` e `97ab0bf` (2023-01-10); `contexto/slack/geral.md:49` | Ferramenta de estilo; não estrutural, apesar de bem documentada no Slack | não se aplica |
| D10 | Busca com Laravel Scout e Meilisearch (prova de conceito) | `a08461f`, `0494bd3` (2023-05-16); `8629f57` (2023-05-18); reverts `a9de541`, `307e564`, `c99efbb` (2023-06-06); `contexto/slack/geral.md:71` — "ok, mas é teste. duas semanas e a gente decide"; `contexto/slack/geral.md:76` — "resultado do teste da busca: não compensou" | Não é estável: experimento com prazo, revertido em três semanas; o HEAD não guarda nada dele. Ver dúvida 6 | lista de descartados do índice |
| D11 | Correção do fuso dos lembretes | `81c9949` (2022-11-08); `contexto/slack/geral.md:30` | Correção de bug; não é decisão | consequência negativa de 011 |
| D12 | Ajuste de timeout, tentativas e backoff dos jobs | `83763e2` (2024-03-12); `contexto/slack/arquitetura.md:164` | Ajuste de configuração reversível; não estrutural | HLD (parâmetros da fila) |
| D13 | Remoção do canal de e-mail dos lembretes | `5b4aca3` (2023-12-05) | Limpeza de código morto: desde `16d93d2` a fábrica de canais só monta `whatsapp` e `sms`. Needs Input: nenhum rastro comenta a remoção | consequência em 004 e 012 |
| D14 | Tenant da API pelo header `X-Clinica`, depois pelo dono do token | `e75f608` (2021-03-04); `827b1b7` (2022-06-28); `9356b12` (2022-07-12) | Detalhe de implementação de 006 e 011; o último commit é um `fix` | 006 e 011 |
| D15 | Scheduler em contêiner próprio e rota de health check | `d93c79b` (2021-06-15); `3f8c39d` (2021-06-22) | Nenhum rastro; ajustes operacionais pequenos, não evidentes como decisão | 007 (possível ligação) e HLD |
| D16 | Evento de mudança de status com listeners | `8aad4ed` (2022-10-04); `9c5c3ab` (2022-10-06); `3f24942` (2023-11-14) | Desenho interno de uma funcionalidade; nenhum rastro; não estrutural | C4 nível 3 |
| D17 | Extração do serviço de disponibilidade | `e3b2252` (2025-01-21); `a09664a` (2025-01-23); `8cd4f7d` (2025-02-18) | Refatoração interna; nenhum rastro | C4 nível 3 |
| D18 | Funcionalidades de produto (teleconsulta, status faltou e realizado, convênio, lista de espera, relatório de faltas, reagendamento) | `e28ebbc` (2020-03-24); `fc66a73` (2020-10-07); `bc6e413` (2022-04-11); `7af58ab` (2023-08-08); `da7e7f6` (2024-02-06); `09c6423` (2024-01-16) | Funcionalidade, não decisão arquitetural | HLD (componentes) |
| D19 | Ajustes do ambiente de desenvolvimento (versões do Postgres e do Redis, saída do mailhog, entrypoint, S3Mock no lugar do MinIO, banco de testes, tags fixas) | `ea99585` (2022-01-18); `3962b4f` (2023-04-11); `c83bd4a` (2024-05-14); `9ca4b39` (2024-06-11); `eff7ee9` (2025-03-11); `23ac85a` (2025-07-08); `5bedfc9` (2025-10-14); `989d7cc` (2025-11-18) | Configuração de dev, reversível; não estrutural | HLD e C4 nível 2 |
| D20 | Opções descartadas na reunião de tenancy (migração em paralelo, banco por clínica, RLS) | `contexto/atas/2022-05-20-reuniao-tenancy.md:23`; `contexto/atas/2022-05-20-reuniao-tenancy.md:29`; `contexto/atas/2022-05-20-reuniao-tenancy.md:35` | São as opções consideradas de uma decisão só (011); separá-las partiria uma decisão em várias | opções de 011 |
| D21 | Regras de processo (deploy fora do horário comercial, nada de deploy na sexta, nome de branch, revisão de código) | `docs/postmortems/2022-04-12-deploy-travado.md:81`; `contexto/slack/arquitetura.md:40`; `contexto/slack/arquitetura.md:109`; `contexto/atas/2019-04-02-kickoff-tecnico.md:51` | Processo de trabalho, não arquitetura | não se aplica |
| D22 | Ações operacionais do postmortem (tempo por schema no log) | `d2bbdab` (2022-04-20); `docs/postmortems/2022-04-12-deploy-travado.md:82` | Paliativo; perdeu o objeto quando `tenants:migrate` foi apagado em `827b1b7` | contexto de 011 |

## 3. Tabela-resumo

| Nº | Título | Data | Status | Relações |
|---|---|---|---|---|
| 001 | `monolito-laravel-com-telas-em-blade` | 2019-04-01 | Accepted | (005 relates to 001) |
| 002 | `isolamento-por-schema-por-clinica` | 2019-04-02 | Superseded | superseded by 011 |
| 003 | `fila-redis-com-worker-dedicado-para-lembretes` | 2020-02-12 | Accepted | (004 depends on 003; 009 relates to 003) |
| 004 | `sms-via-twilio-com-interface-de-canal-de-lembrete` | 2020-03-10 | Accepted | depends on 003; amended by 012 |
| 005 | `api-rest-versionada-na-url-dentro-do-monolito` | 2021-02-17 | Accepted | relates to 001 |
| 006 | `autenticacao-da-api-com-sanctum` | 2021-02-17 | Accepted | depends on 005; relates to 011 |
| 007 | `migracao-da-vps-para-a-aws` | 2021-06-07 | Accepted | (008 e 009 depends on 007) |
| 008 | `anexos-no-s3-com-url-pre-assinada` | 2021-08-10 | Accepted | depends on 007; relates to 009 |
| 009 | `sessoes-no-redis` | 2021-08-10 | Accepted | depends on 007; relates to 008; relates to 003 |
| 010 | `criptografia-de-campo-para-cpf-e-notas-clinicas` | 2022-05-03 | Accepted | (011 depends on 010) |
| 011 | `schema-unico-com-tenant-id-e-escopo-global` | 2022-05-20 | Accepted | supersedes 002; depends on 010; relates to 006 |
| 012 | `whatsapp-como-canal-principal-com-fallback-para-sms` | 2023-09-12 | Accepted | amends 004 |

Onde ficou Needs Input: 003 (revisão do SQS depois da ida para a AWS); 004 (outros provedores de SMS); 005 (API no mesmo monólito; REST no lugar do GraphQL planejado); 007 (motivo e alternativas, inteiros); 008 (alternativas); 009 (alternativas; troca do cache); 010 (escolha da técnica); 012 (motivo do aceite, motivo do fallback, como rodou o piloto); D13 (motivo da remoção do canal de e-mail).

Onde as fontes divergem sobre o motivo: só em 011 (ata de 2022 contra o #geral de 2023).

## 4. Dúvidas em aberto para o autor

Respondidas em 2026-12-15: o autor aceitou a recomendação em cada uma das doze. Na dúvida 10, a leitura dos 3 Es foi mantida, sem registro de comparação com a aula. O registro está na etapa 11 do [diário de processo](diario-processo.md).

1. **004 é uma decisão ou duas (SMS pelo Twilio; interface `CanalLembrete`)?** As duas saem da mesma conversa, no mesmo dia, e a interface é apresentada como o jeito de fazer o SMS (`contexto/slack/arquitetura.md:56`). Recomendo uma ADR só. Pelo critério de aceite, juntar duas decisões da lista do avaliador não reprova, só "conta como uma só na cobertura" (`docs/adrs/ENUNCIADO.md:119`); com 12 candidatos e mínimo de 8, há folga.
2. **005 e 006 são uma decisão ou duas?** Fechadas na mesma mensagem (`contexto/slack/arquitetura.md:93`), mas cada uma tem a sua alternativa e o seu motivo (header contra URL; JWT contra Sanctum). Recomendo duas.
3. **008 e 009 são uma decisão ou duas?** Mesma causa e "mesmo movimento" (`contexto/slack/arquitetura.md:122`), mas componentes, commits e datas de entrega diferentes. Recomendo duas, ligadas por relates to.
4. **010 e 011 são uma decisão ou duas?** A criptografia é condição da unificação, mas veio de outra fonte (a DPO), foi aceita antes da reunião e continua valendo por si. Recomendo duas, com 011 depends on 010.
5. **Os estados iniciais de 2019 viram ADR com status Superseded (D1, D2, D4)?** Daria mais exemplos de decisão desfeita, mas nenhum tem alternativa ou motivo próprio nas fontes, e D1 foi dito provisório. Recomendo deixar fora e contar a história no contexto de 003, 007, 008 e 009. Se o autor quiser mais um caso de Superseded, o mais defensável é D1 (teria commit, ata e Slack) e, depois, D2.
6. **A prova de conceito do Meilisearch (D10) vira ADR com status Rejected?** Tem discussão real e motivo de descarte, mas foi anunciada como teste de duas semanas. O critério de aceite veta ADR, "em nenhum status", para o que não é matéria de ADR (`docs/adrs/ENUNCIADO.md:127`), então uma ADR Rejected aqui é um risco. Recomendo descartar e explicar no índice.
7. **Datas em que há mais de uma âncora possível:**
   - 001: 2019-04-02 (ata) ou 2019-04-01 (`c5c258b` e `92b00f0`). Definida pela sessão principal e aceita pelo autor em 2026-12-15: 2019-04-01, ancorada em `92b00f0`; a ata segue como fonte do porquê.
   - 007: 2021-06-07 (Slack) ou 2021-06-08 (`cad4e26`); 2021-05-11 (`69b2887`) só valeria se houvesse fonte ligando o commit à migração, e não há. A decisão em si é anterior a todas e não tem registro. A "sexta" da mensagem seria 2021-06-04, por dedução do calendário, sem commit nem rastro nesse dia. Recomendo 2021-06-07.
   - 010: 2022-05-03 (e-mail da DPO), 2022-05-04 (aceite do Rafael) ou 2022-05-10 (`1be1d22`). Definida pela sessão principal e aceita pelo autor em 2026-12-15: 2022-05-03, que é a data do próprio arquivo do rastro.
   - 011: 2022-05-20 (ata). Sem dúvida real; os commits são todos posteriores.
   - 012: 2023-09-12 (anúncio e `16d93d2`) ou 2023-09-05 (`174d1ba`). Recomendo 2023-09-12.
8. **012 amends 004 ou supersedes 004?** A interface e o SMS continuam em uso; o que mudou foi o canal principal e a regra de um canal único. Recomendo amends. Se 004 for partida em duas (dúvida 1), a ADR do SMS como canal principal poderia ficar Superseded.
9. **Sentry (D6) merece ADR?** É uma integração externa que vai aparecer no C4, mas as fontes só têm o commit. Recomendo deixar fora.
10. **Definição dos 3 Es.** Apliquei a leitura descrita no começo deste arquivo. Vale conferir com a aula do curso (capítulo 5, aula 8), sobretudo o sentido de "evidente".
11. **007 fica quase inteira em Needs Input. Mantém?** Recomendo manter: é estrutural, estável e provada por commits, rastros e postmortem; o que falta é o porquê, e é para isso que o Needs Input existe.
12. **Ordem entre ADRs de mesma data** (005 e 006; 008 e 009). Usei a ordem em que aparecem no rastro. O critério de aceite diz que "decisões do mesmo dia podem vir em qualquer ordem" (`docs/adrs/ENUNCIADO.md:115`).
