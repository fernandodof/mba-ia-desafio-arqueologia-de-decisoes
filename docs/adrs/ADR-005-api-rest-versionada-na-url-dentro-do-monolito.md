# ADR-005: API REST versionada na URL dentro do monólito

- Status: Accepted
- Data: 2021-02-17
- Âncora da data: mensagem de fechamento no #arquitetura (`contexto/slack/arquitetura.md:93`, 2021-02-17)
- relates to: [ADR-001](ADR-001-monolito-laravel-com-telas-em-blade.md)

## Contexto

Em 2021 o app do paciente entrou no escopo: `contexto/slack/arquitetura.md:80` — "primeira versão: ver horários livres, marcar, ver os agendamentos e cancelar". Até ali o sistema só tinha telas em Blade (ADR-001): `contexto/slack/arquitetura.md:81` — "vou precisar de uma API. hoje tudo é Blade, né?".

O documento de 2019 previa outra coisa para o app: `docs/ARQUITETURA.md:69` — "App do paciente em React Native, consumindo uma API GraphQL."

## Opções consideradas

Sobre onde a versão aparece:

1. **Versão na URL** (escolhida). Proposta em `contexto/slack/arquitetura.md:83`.
2. **Versão no header.** Levantada em `contexto/slack/arquitetura.md:85`. Descartada: `contexto/slack/arquitetura.md:86` — "na URL é mais fácil de enxergar no log e de rotear. e no app é só a base url".

Needs Input, em dois pontos:

- **Onde a API mora.** A única fonte afirma, sem discutir: `contexto/slack/arquitetura.md:82` — "a api mora no mesmo monolito, em routes/api.php". Nenhuma fonte registra a opção de um serviço separado nem o motivo de ficar no monólito. Quem poderia responder: Rafael Lima, autor da mensagem.
- **REST e não GraphQL.** O plano escrito em 2019 era GraphQL (`docs/ARQUITETURA.md:69`); nenhuma fonte de 2021 cita GraphQL nem explica a mudança. Quem poderia responder: Rafael Lima, autor do documento de 2019, e Beatriz Nogueira, autora da proposta de REST.

## Decisão

`contexto/slack/arquitetura.md:93` — "fechado: REST, /api/v1, Sanctum com um token por dispositivo". A API fica dentro do monólito, com a versão na URL (`contexto/slack/arquitetura.md:87` — "vai de URL. simples"). A autenticação é assunto da ADR-006.

O motivo da versão explícita:

- `contexto/slack/arquitetura.md:83` — "app de loja não dá pra forçar atualização, tem paciente que vai ficar meses com a versão velha instalada";
- `contexto/slack/arquitetura.md:84` — "se mudar muito, vira /api/v2 e a v1 continua viva até o pessoal atualizar".

No HEAD: o prefixo em `routes/api.php:8` e os controllers em `app/Http/Controllers/Api/V1/`.

## Consequências

### Positivas

- O contrato se manteve: `contexto/slack/arquitetura.md:157` (2023-08-01) — "o app 3.0 continua usando /api/v1, não precisou de v2". O HEAD só tem o prefixo `v1` (`routes/api.php:8`).
- A troca de versão do framework em 2023 não mudou a API: `contexto/slack/arquitetura.md:155` — "a api não mudou nada pra fora, né?"; `contexto/slack/arquitetura.md:156` — "nada, só dependência".

### Negativas

- Needs Input: nenhuma fonte registra uma consequência negativa da versão na URL, da escolha por REST nem de a API ficar no monólito. Falta saber se alguma foi sentida; quem poderia responder é Beatriz Nogueira, que propôs e implementou a API.

## Evidências

- Commits: `e75f608` (2021-03-04, feat(api): login do paciente por token), que cria o prefixo `v1` em `routes/api.php`; `c1f87bc` (2021-03-09, feat(api): horários livres do profissional); `5d1b376` (2021-03-11, feat(api): agendamentos do paciente); `b267361` (2021-03-17, feat(api): cancelamento pelo app); `4f09b9c` (2021-03-23, test(api): endpoints da v1).
- Arquivos no HEAD: `routes/api.php`, `app/Http/Controllers/Api/V1/AuthController.php`, `app/Http/Controllers/Api/V1/HorarioController.php`, `app/Http/Controllers/Api/V1/AgendamentoController.php`, `app/Http/Resources/AgendamentoResource.php`.
- Rastros: `contexto/slack/arquitetura.md:80` a `contexto/slack/arquitetura.md:87` (escopo, proposta e alternativa), `contexto/slack/arquitetura.md:93` (fechamento), `contexto/slack/arquitetura.md:100` (2021-03-24, em produção), `contexto/slack/arquitetura.md:157`, `docs/ARQUITETURA.md:69`.
- Fato sobre as datas: os commits são todos posteriores à decisão; a data é a do rastro.
