# ADR-009: Sessões no Redis

- Status: Accepted
- Data: 2021-08-10
- Âncora da data: mensagem no #arquitetura (`contexto/slack/arquitetura.md:122`, 2021-08-10)
- depends on: [ADR-007](ADR-007-migracao-da-vps-para-a-aws.md)
- relates to: [ADR-008](ADR-008-anexos-no-s3-com-url-pre-assinada.md)
- relates to: [ADR-003](ADR-003-fila-redis-com-worker-dedicado-para-lembretes.md)

## Contexto

Desde 2019 a sessão do painel era a padrão do framework, em arquivo no servidor (`docs/ARQUITETURA.md:59` — "A sessão é a padrão do Laravel, em arquivo").

Com a segunda instância da aplicação atrás do balanceador (`contexto/slack/arquitetura.md:113`), apareceu a reclamação: `contexto/slack/arquitetura.md:117` — "gente sendo deslogada do nada". A causa: `contexto/slack/arquitetura.md:118` — "trocou de instância, perdeu a sessão". É o mesmo problema, no mesmo dia, que atingiu os anexos (ADR-008).

## Opções consideradas

1. **Sessão no Redis** (escolhida; a única opção registrada).

Needs Input: nenhuma fonte cita outra opção, como guardar a sessão no banco ou prender o usuário a uma instância no balanceador. Falta saber se alguma foi avaliada; quem poderia responder: Rafael Lima, autor da decisão, e Thiago Fonseca, que cuidava do balanceador.

## Decisão

`contexto/slack/arquitetura.md:122` — "no mesmo movimento a sessão vai pro Redis, que a gente já tem no ElastiCache". O motivo registrado é esse: o Redis já existia (ADR-003, ADR-007) e a troca era só configuração: `contexto/slack/arquitetura.md:126` — "sessão é só SESSION_DRIVER=redis, usa a conexão que já existe".

No HEAD: `config/session.php:21` e `.env.example:22`.

Needs Input: o commit `4e96d46` também trocou o driver do cache de arquivo para Redis (`config/cache.php`, `.env.example:19`), e nenhum rastro fala do cache. Falta saber se foi decisão ou carona; quem poderia responder é o autor do commit.

## Consequências

### Positivas

- As duas instâncias voltaram: `contexto/slack/arquitetura.md:131` (2021-08-18) — "sessão no redis, duas instâncias de volta no balanceador".

### Negativas

- Needs Input: nenhuma fonte registra uma consequência negativa. Falta saber se alguma foi observada; quem poderia responder é Thiago Fonseca.
- Um fato, sem avaliação nas fontes: o mesmo Redis passou a servir a duas coisas: `docs/postmortems/2022-04-12-deploy-travado.md:30` — "Redis gerenciado (ElastiCache) para fila e sessões".

## Evidências

- Commit: `4e96d46` (2021-08-17, feat: sessões no redis).
- Arquivos no HEAD: `config/session.php`, `config/cache.php`, `.env.example`.
- Rastros: `contexto/slack/arquitetura.md:117`, `contexto/slack/arquitetura.md:118` (problema), `contexto/slack/arquitetura.md:122`, `contexto/slack/arquitetura.md:126` (decisão), `contexto/slack/arquitetura.md:131` (em produção), `docs/ARQUITETURA.md:59`, `docs/postmortems/2022-04-12-deploy-travado.md:30`.
- Fato sobre as datas: o commit é sete dias posterior à decisão; a data é a do rastro.
