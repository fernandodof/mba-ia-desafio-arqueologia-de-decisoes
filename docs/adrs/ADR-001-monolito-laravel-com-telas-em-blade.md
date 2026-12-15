# ADR-001: Monólito Laravel com telas em Blade

- Status: Accepted
- Data: 2019-04-01
- Âncora da data: commit `92b00f0` (2019-04-01, remove frontend do skeleton, vamos de blade puro)
- relates to: [ADR-005](ADR-005-api-rest-versionada-na-url-dentro-do-monolito.md)

## Contexto

A Horalis começou como um MVP para três clínicas parceiras, com prazo fechado: `contexto/atas/2019-04-02-kickoff-tecnico.md:28` — "com as clínicas parceiras usando em produção no começo de julho". O time técnico eram duas pessoas, Rafael Lima (CTO) e Juliana Prado (`contexto/atas/2019-04-02-kickoff-tecnico.md:7`). O escopo do MVP deixava de fora o app para o paciente (`contexto/atas/2019-04-02-kickoff-tecnico.md:30`).

O primeiro commit do repositório, `c5c258b` (2019-04-01, projeto inicial (laravel 5.8)), é da véspera da reunião de kickoff. No mesmo dia, `92b00f0` apagou o front-end que vinha no esqueleto do framework. A ata do dia seguinte registra a decisão e os motivos.

## Opções consideradas

1. **Monólito em PHP com Laravel, telas renderizadas no servidor em Blade, sem front-end separado** (escolhida).
2. **Back-end em Node com uma SPA em React.** `contexto/atas/2019-04-02-kickoff-tecnico.md:42` — "back-end em Node com uma SPA em React". Descartada: `contexto/atas/2019-04-02-kickoff-tecnico.md:43` — "ninguém do time tem experiência real com essa combinação e o prazo do MVP não comporta a curva de aprendizado".

## Decisão

Construir o sistema como um monólito Laravel com as telas em Blade (`contexto/atas/2019-04-02-kickoff-tecnico.md:34` — "Sem front-end separado."). Os motivos registrados na ata:

- `contexto/atas/2019-04-02-kickoff-tecnico.md:38` — "o time (Rafael e Juliana) domina PHP e Laravel e já entregou projetos assim";
- `contexto/atas/2019-04-02-kickoff-tecnico.md:39` — "com três meses de prazo, não há espaço para aprender stack nova nem para manter dois projetos (API + front)";
- `contexto/atas/2019-04-02-kickoff-tecnico.md:40` — "as telas do MVP são formulários e listagens".

O documento de arquitetura de 2019 descreve o mesmo desenho (`docs/ARQUITETURA.md:11`).

## Consequências

### Positivas

- Um projeto só, sem build de front-end: `docs/ARQUITETURA.md:11` — "Não existe front-end separado nem build de JavaScript". O commit `92b00f0` apagou `package.json` e `webpack.mix.js`.
- Fato posterior, sem ligação declarada com esta decisão: o MVP entrou em produção no começo de julho: `contexto/slack/arquitetura.md:9` (2019-07-01) — "MVP no ar pras três parceiras".

### Negativas

- A ata registra que a escolha poderia ser revista: `contexto/atas/2019-04-02-kickoff-tecnico.md:43` — "pode fazer sentido rever no futuro se houver app ou front mais rico, mas não agora".
- Fato posterior, que nenhuma fonte comenta como custo: quando o app do paciente entrou no escopo, em 2021, não havia API: `contexto/slack/arquitetura.md:81` — "vou precisar de uma API. hoje tudo é Blade, né?". A API foi criada dentro do mesmo monólito (ADR-005).
- Needs Input: as fontes não registram outro custo desta decisão. Falta saber se o time sentiu alguma limitação do Blade no painel; quem poderia responder são Rafael Lima e Juliana Prado, que já saíram da empresa (`contexto/slack/arquitetura.md:171`, `contexto/slack/geral.md:109`).

## Evidências

- Commits: `c5c258b` (2019-04-01, projeto inicial (laravel 5.8)); `92b00f0` (2019-04-01, remove frontend do skeleton, vamos de blade puro); `5a498bb` (2019-04-04, layout base do painel).
- Arquivos no HEAD: `composer.json`, `resources/views/layouts/painel.blade.php`, `public/css/painel.css`, `routes/web.php`.
- Arquivos só no histórico (apagados em `92b00f0`): `package.json`, `webpack.mix.js`.
- Rastros: `contexto/atas/2019-04-02-kickoff-tecnico.md:34` (decisão), `contexto/atas/2019-04-02-kickoff-tecnico.md:38`, `contexto/atas/2019-04-02-kickoff-tecnico.md:39`, `contexto/atas/2019-04-02-kickoff-tecnico.md:40` (motivos), `contexto/atas/2019-04-02-kickoff-tecnico.md:42`, `contexto/atas/2019-04-02-kickoff-tecnico.md:43` (alternativa), `docs/ARQUITETURA.md:11`.
- Fato sobre as datas: o commit que ancora a data (2019-04-01) é um dia anterior à ata que registra o porquê (2019-04-02, `contexto/atas/2019-04-02-kickoff-tecnico.md:5`).
