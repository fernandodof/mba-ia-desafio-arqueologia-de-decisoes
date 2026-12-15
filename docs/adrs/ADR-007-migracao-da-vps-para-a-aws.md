# ADR-007: Migração da VPS para a AWS

- Status: Accepted
- Data: 2021-06-07
- Âncora da data: mensagem no #arquitetura (`contexto/slack/arquitetura.md:105`, 2021-06-07), o único rastro que nomeia a migração

## Contexto

Em 2019 a produção rodava num servidor só: `docs/ARQUITETURA.md:63` — "Produção roda numa única VPS: nginx, PHP-FPM, PostgreSQL e o cron no mesmo servidor". A ata do kickoff registra a hospedagem: `contexto/atas/2019-04-02-kickoff-tecnico.md:48` — "uma VPS contratada pelo Rafael". O deploy era feito por um script (`scripts/deploy.sh`, commit `48fa4b5`).

Em 2021-06-07 a migração aparece nas fontes já concluída: `contexto/slack/arquitetura.md:105` — "a migração da VPS pra AWS terminou na sexta". A discussão que levou a ela não está nas fontes. A nota que acompanha os rastros avisa: `contexto/LEIA-ME.md:13` — "Há decisões que aparecem só depois de tomadas, sem a discussão que levou até elas."

Needs Input: por que a empresa saiu da VPS, quem decidiu e quando. As fontes têm duas queixas soltas sobre a VPS, e nenhuma fonte as liga à migração: `contexto/slack/arquitetura.md:25` (2020-02-12) — "já fica apertado na VPS de tarde"; `contexto/slack/arquitetura.md:68` (2020-05-06) — "o disco da VPS tá em 85%". Quem poderia responder: Rafael Lima, autor da mensagem e responsável pelo servidor em 2019 (`contexto/atas/2019-04-02-kickoff-tecnico.md:48`); Juliana Prado, que respondeu à mensagem (`contexto/slack/arquitetura.md:106`); ou registros de contratação da AWS, que não estão no repositório.

## Opções consideradas

1. **Migrar a produção para a AWS** (a única opção registrada).

Needs Input: nenhuma fonte registra outra opção. Falta saber se alguma foi avaliada; quem poderia responder são as mesmas pessoas do item anterior.

## Decisão

Levar a produção da VPS para a AWS, com serviços gerenciados para banco e Redis: `contexto/slack/arquitetura.md:105` — "RDS, ElastiCache, aplicação e worker rodando lá. a VPS desliga dia 30". No dia seguinte os scripts da VPS saíram do repositório (`cad4e26`).

Needs Input: o motivo da decisão. Nenhuma fonte o registra.

## Consequências

### Positivas

Nenhuma fonte apresenta um benefício como resultado da migração. O que as fontes registram são usos posteriores do que passou a existir na AWS:

- uma segunda instância da aplicação atrás de um balanceador (`contexto/slack/arquitetura.md:113`, 2021-08-10);
- o Redis gerenciado reaproveitado para a sessão: `contexto/slack/arquitetura.md:122` — "que a gente já tem no ElastiCache" (ADR-009);
- um bucket para os anexos (`contexto/slack/arquitetura.md:123`, ADR-008);
- criptografia de disco no banco gerenciado: `contexto/emails/2022-05-03-dpo-criptografia.md:20` — "o banco na AWS já está com criptografia de disco ativada".

Needs Input: o que a migração resolveu. A única reação registrada é `contexto/slack/arquitetura.md:106` — "finalmente" —, sem dizer o que era esperado.

### Negativas

- Needs Input: nenhuma fonte registra custo, dificuldade ou perda com a migração. Falta saber o que mudou na conta de infraestrutura e na operação.
- Um fato posterior, sem ligação declarada com a decisão: a ata de 2022 anota que `contexto/atas/2022-05-20-reuniao-tenancy.md:33` — "o limite de conexões do RDS já é uma preocupação hoje".

### Diferenças entre os rastros e o código

- `docs/ARQUITETURA.md:63` ainda descreve a produção numa VPS; o documento é de julho de 2019 (`docs/ARQUITETURA.md:3`). O estado posterior está em `docs/postmortems/2022-04-12-deploy-travado.md:27` — "Postgres gerenciado na AWS (RDS)" — e em `docs/postmortems/2022-04-12-deploy-travado.md:30` — "Redis gerenciado (ElastiCache) para fila e sessões".
- O HEAD não tem script de deploy nem definição da infraestrutura da AWS. O que o repositório guarda da mudança é a remoção dos scripts da VPS.
- Needs Input: se três commits de datas próximas têm ligação com a migração: `69b2887` (2021-05-11, chore: configuração para rodar atrás do load balancer), `d93c79b` (2021-06-15, feat(infra): scheduler em contêiner próprio) e `3f8c39d` (2021-06-22, feat: rota de health check). Nenhuma mensagem de commit nem rastro faz a ligação; quem poderia responder: Rafael Lima e Thiago Fonseca, autores dos commits.

## Evidências

- Commit: `cad4e26` (2021-06-08, chore: remove script de deploy da vps).
- Arquivos só no histórico (não existem no HEAD): `scripts/deploy.sh` e `scripts/crontab`, criados em `48fa4b5` (2019-06-25, script de deploy na vps); `scripts/supervisor/horalis-worker.conf`.
- Rastros: `contexto/slack/arquitetura.md:105` (registro da migração), `contexto/slack/arquitetura.md:106`, `docs/ARQUITETURA.md:63`, `docs/postmortems/2022-04-12-deploy-travado.md:27`, `docs/postmortems/2022-04-12-deploy-travado.md:30`, `contexto/emails/2022-05-03-dpo-criptografia.md:20`, `contexto/LEIA-ME.md:13`. Em 2024 o banco continuava lá: `contexto/slack/arquitetura.md:159` — "atualização do RDS agendada".
- Fato sobre as datas: a data desta ADR é a do registro, não a da decisão, que é anterior e não tem fonte. A mensagem diz que a migração terminou na sexta anterior, dia para o qual não há commit nem rastro.
