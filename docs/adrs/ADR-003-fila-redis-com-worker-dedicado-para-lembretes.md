# ADR-003: Fila Redis com worker dedicado para lembretes

- Status: Accepted
- Data: 2020-02-12
- Âncora da data: mensagem de fechamento no #arquitetura (`contexto/slack/arquitetura.md:31`, 2020-02-12); o commit `e4cf1d5` é do mesmo dia
- relates to: [ADR-009](ADR-009-sessoes-no-redis.md)

## Contexto

Desde 2019 o lembrete era enviado de dentro de um comando agendado no cron a cada 10 minutos (`contexto/slack/arquitetura.md:7`, commit `2187466`), de forma síncrona: `contexto/slack/arquitetura.md:8` — "por enquanto síncrono mesmo, são 3 clínicas".

Em 2020-02-11 uma clínica reclamou de lembretes duplicados (`contexto/slack/arquitetura.md:12`). A causa registrada:

- `contexto/slack/arquitetura.md:13` — "levou 14 min pra rodar";
- `contexto/slack/arquitetura.md:14` — "a próxima execução começa antes da anterior acabar e as duas pegam os mesmos agendamentos";
- `contexto/slack/arquitetura.md:16` — "o envio é síncrono, uma conexão smtp por e-mail, e o smtp da VPS fica lento de tarde".

## Opções consideradas

1. **Só `withoutOverlapping` no agendamento do comando.** Não bastava sozinha: `contexto/slack/arquitetura.md:18` — "resolve a duplicação, não o tempo". Entrou junto com a fila (`contexto/slack/arquitetura.md:19`).
2. **Fila com o driver `database`.** `contexto/slack/arquitetura.md:24` — "database é o mais fácil, não precisa subir nada novo, só a tabela jobs". Descartada: `contexto/slack/arquitetura.md:25` — "o worker fica fazendo polling e lock na tabela jobs o tempo todo, isso pesaria no Postgres"; e `contexto/slack/arquitetura.md:26` — "em qual schema essa tabela ficaria".
3. **Fila no SQS.** Descartada: `contexto/slack/arquitetura.md:27` — "sqs seria legal mas a gente nem tá na aws"; `contexto/slack/arquitetura.md:28` — "não vou abrir conta na aws só pra ter fila. se um dia a gente for pra lá a gente revê".
4. **Fila no Redis com um worker em contêiner separado** (escolhida). `contexto/slack/arquitetura.md:30` — "redis eu topo, é leve".

Needs Input: a empresa foi para a AWS em 2021 (ADR-007) e nenhuma fonte diz se a revisão do SQS prometida em `contexto/slack/arquitetura.md:28` aconteceu. O HEAD continua com Redis (`.env.example:21`). Quem poderia responder: Thiago Fonseca e Marcos Teixeira, que estavam no time depois da migração.

## Decisão

`contexto/slack/arquitetura.md:31` — "fechado: redis + worker dedicado". O comando deixa de enviar e passa a só selecionar os agendamentos e despachar um job por lembrete (`contexto/slack/arquitetura.md:31`, commit `d79772d`). O job vai para uma fila própria, separada da padrão (`contexto/slack/arquitetura.md:32` — "separa da default pq vai ter outras coisas lá"). Uma trava no cache por agendamento evita despachar o mesmo lembrete duas vezes (`contexto/slack/arquitetura.md:34`, `contexto/slack/arquitetura.md:35`, commit `8142e75`).

No HEAD: a fila `notificacoes` em `app/Jobs/EnviarLembreteAgendamento.php:25`, o worker em `docker-compose.yml:42`, o agendamento do comando em `app/Console/Kernel.php:15` e a trava em `app/Console/Commands/EnfileirarLembretes.php:33`.

## Consequências

### Positivas

- `contexto/slack/arquitetura.md:43` — "o enfileirar tá rodando em 3 segundos agora".
- `contexto/slack/arquitetura.md:44` — "nenhuma reclamação de duplicado desde ontem".
- No incidente de 2022: `docs/postmortems/2022-04-12-deploy-travado.md:68` — "Os jobs de lembrete ficaram no Redis e puderam ser reprocessados."

### Negativas

- Fato, que nenhuma fonte comenta como custo: o commit `e4cf1d5` acrescentou o Redis e o worker ao `docker-compose.yml` e criou `scripts/supervisor/horalis-worker.conf`; em produção, `contexto/slack/arquitetura.md:42` — "com supervisor reiniciando se cair".
- Fato posterior, que nenhuma fonte comenta como custo desta decisão: em 2024 os tempos limite do job e do worker, desalinhados, repetiram envios: `contexto/slack/arquitetura.md:163` — "o worker matava o job antes, ele voltava pra fila, e às vezes o SMS já tinha saído". Ajustado em `83763e2` (2024-03-12, chore: ajusta timeout, tries e backoff dos jobs).
- Fato posterior, sem avaliação nas fontes: em 2021 o mesmo Redis passou a guardar também a sessão do painel (ADR-009): `docs/postmortems/2022-04-12-deploy-travado.md:30` — "Redis gerenciado (ElastiCache) para fila e sessões".

## Evidências

- Commits: `e4cf1d5` (2020-02-12, redis e worker no docker-compose); `2fb26b9` (2020-02-13, job de envio do lembrete); `d79772d` (2020-02-17, lembretes:enviar vira lembretes:enfileirar); `6252025` (2020-02-19, tabela de failed jobs); `8142e75` (2020-02-27, evita lembrete duplicado na fila). Estado anterior: `2187466` (2019-06-04, lembrete de consulta por email).
- Arquivos no HEAD: `app/Jobs/EnviarLembreteAgendamento.php`, `app/Console/Commands/EnfileirarLembretes.php`, `app/Console/Kernel.php`, `config/queue.php`, `docker-compose.yml`, `.env.example`.
- Arquivos só no histórico: `app/Console/Commands/EnviarLembretes.php`, `scripts/supervisor/horalis-worker.conf`.
- Rastros: `contexto/slack/arquitetura.md:12` a `contexto/slack/arquitetura.md:35` (problema, opções e fechamento), `contexto/slack/arquitetura.md:42`, `contexto/slack/arquitetura.md:43`, `contexto/slack/arquitetura.md:44` (entrada em produção, 2020-02-17).
