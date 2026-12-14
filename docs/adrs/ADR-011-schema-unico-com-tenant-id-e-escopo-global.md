# ADR-011: Schema único com tenant_id e escopo global

- Status: Accepted
- Data: 2022-05-20
- Âncora da data: ata da reunião sobre multi-tenancy (`contexto/atas/2022-05-20-reuniao-tenancy.md:5`), opção escolhida em `contexto/atas/2022-05-20-reuniao-tenancy.md:55`
- supersedes: [ADR-002](ADR-002-isolamento-por-schema-por-clinica.md)
- depends on: [ADR-010](ADR-010-criptografia-de-campo-para-cpf-e-notas-clinicas.md)
- relates to: [ADR-006](ADR-006-autenticacao-da-api-com-sanctum.md)

## Contexto

Desde 2019 cada clínica tinha um schema próprio (ADR-002), e toda migration rodava schema por schema. Em 2022-04-12 um deploy levou cerca de 5h30 para passar pelos 380 schemas, com erro 500 para as clínicas ainda não migradas (`docs/postmortems/2022-04-12-deploy-travado.md:11`, `docs/postmortems/2022-04-12-deploy-travado.md:13`). O primeiro dos três fatores da causa raiz (`docs/postmortems/2022-04-12-deploy-travado.md:55`): `docs/postmortems/2022-04-12-deploy-travado.md:57` — "O tempo total é a soma do tempo de cada schema, e cresce com o número de clínicas."

O postmortem abriu a ação de avaliar o modelo (`docs/postmortems/2022-04-12-deploy-travado.md:80`), e a reunião de 2022-05-20 foi feita para cumpri-la (`contexto/atas/2022-05-20-reuniao-tenancy.md:12`). Os dois problemas que qualquer opção precisava resolver:

- `contexto/atas/2022-05-20-reuniao-tenancy.md:16` — "o tempo de migration cresce com o número de clínicas";
- `contexto/atas/2022-05-20-reuniao-tenancy.md:17` — "durante o deploy existe um estado misto, com parte das clínicas no schema novo e parte no antigo".

## Opções consideradas

1. **(a) Manter um schema por clínica e rodar as migrations em paralelo.** Um protótipo reduziria o tempo para perto de 50 minutos (`contexto/atas/2022-05-20-reuniao-tenancy.md:25`). Descartada: `contexto/atas/2022-05-20-reuniao-tenancy.md:27` — "Só reduz o tempo; não muda a natureza do problema."
2. **(b) Um banco por clínica.** Descartada: `contexto/atas/2022-05-20-reuniao-tenancy.md:33` — "Piora o problema de migração".
3. **(c) Schema único com Row Level Security do Postgres.** Descartada por dois motivos: `contexto/atas/2022-05-20-reuniao-tenancy.md:41` — "conflita com o pool de conexões"; `contexto/atas/2022-05-20-reuniao-tenancy.md:42` — "ninguém do time domina RLS". A ata deixa a porta aberta: `contexto/atas/2022-05-20-reuniao-tenancy.md:44` — "pode ser revisitada se o time ganhar experiência, mas não como base da mudança agora".
4. **(d) Schema único com coluna `tenant_id` e escopo global na aplicação** (escolhida).

## Decisão

Unificar os schemas das clínicas num só: `contexto/atas/2022-05-20-reuniao-tenancy.md:55` — "A migration passa a rodar uma vez só, independentemente do número de clínicas, e o deploy deixa de ter estado misto". A proposta, como a ata a descreve (`contexto/atas/2022-05-20-reuniao-tenancy.md:50` a `contexto/atas/2022-05-20-reuniao-tenancy.md:53`): todas as tabelas de clínica com `tenant_id`; uma trait nos models que aplica um escopo global e preenche o campo na criação; um middleware que identifica a clínica do usuário logado ou do token; e a volta ao `php artisan migrate` comum.

A unificação ficou condicionada à criptografia de campos (ADR-010): `contexto/atas/2022-05-20-reuniao-tenancy.md:66` — "A unificação só começa depois que estiver em produção a criptografia de campos pedida pela DPO".

No HEAD: o escopo em `app/Tenancy/TenantScope.php:16`, a trait em `app/Tenancy/BelongsToTenant.php:13` e o middleware em `app/Http/Middleware/IdentificarTenant.php:21`. O modelo antigo saiu em `08fab1a` (as migrations de `database/migrations/tenant`) e em `827b1b7` (o middleware, o gerenciador de schemas e os dois comandos).

### Divergência entre as fontes

As fontes discordam sobre o motivo.

- **Fonte A, ata de 2022-05-20.** O motivo é o deploy. A economia aparece como efeito colateral, citado pelo Thiago, e a ata é explícita: `contexto/atas/2022-05-20-reuniao-tenancy.md:62` — "**Não foi motivo da escolha**; Rafael pediu para não vender a mudança internamente como economia, porque o motivo é o deploy".
- **Fonte B, #geral em 2023-10-17.** `contexto/slack/geral.md:103` (Helena Duarte) — "a unificação do banco foi pra economizar no RDS"; `contexto/slack/geral.md:104` (Thiago Fonseca) — "sim, a conta caiu bastante depois disso".

**Fonte adotada: a ata.** Por quê:

- foi escrita no dia da decisão por um participante da reunião (`contexto/atas/2022-05-20-reuniao-tenancy.md:5`, `contexto/atas/2022-05-20-reuniao-tenancy.md:8`): `contexto/slack/arquitetura.md:146` (2022-05-20) — "ata da reunião de hoje tá no Notion, com os responsáveis";
- a mensagem do #geral é de quase 17 meses depois, e a nota que acompanha os rastros avisa: `contexto/LEIA-ME.md:15` — "As pessoas falam de memória.";
- Helena Duarte, que afirma o motivo em 2023, não está na lista de participantes da reunião (`contexto/atas/2022-05-20-reuniao-tenancy.md:7`);
- Thiago Fonseca é o único participante da reunião (`contexto/atas/2022-05-20-reuniao-tenancy.md:7`) na conversa de 2023. A mensagem a que ele responde (`contexto/slack/geral.md:103`) traz a queda do custo e o motivo. A resposta dele (`contexto/slack/geral.md:104`) começa com "sim", fala só da conta e não diz a qual dos dois o "sim" se refere. Em 2022 a ata atribui a ele o efeito colateral: `contexto/atas/2022-05-20-reuniao-tenancy.md:62` — "provavelmente dá para usar uma instância de RDS menor depois da migração";
- o postmortem de 2022-04-14, anterior à ata, traz o tempo de migration por schema como o primeiro dos três fatores da causa raiz (`docs/postmortems/2022-04-12-deploy-travado.md:55`, `docs/postmortems/2022-04-12-deploy-travado.md:57`).

## Consequências

### Positivas

- A migration roda uma vez só e o deploy não tem estado misto (`contexto/atas/2022-05-20-reuniao-tenancy.md:55`). Os comandos `tenants:migrate` e `tenants:criar` foram apagados em `827b1b7`.
- A migração dos dados em produção fechou sem diferença: `contexto/slack/arquitetura.md:147` (2022-06-27) — "janela de sábado concluída, contagens batendo em todas as tabelas".
- Efeito colateral, que não foi motivo: `contexto/atas/2022-05-20-reuniao-tenancy.md:62` — "provavelmente dá para usar uma instância de RDS menor depois da migração"; em 2023, `contexto/slack/geral.md:104` — "a conta caiu bastante depois disso".

### Negativas

- Risco discutido na reunião, o de uma consulta que fuja do escopo global: `contexto/atas/2022-05-20-reuniao-tenancy.md:59` — "pode trazer dados de outra clínica". Mitigação registrada na mesma linha: testes de isolamento entre clínicas (`tests/Feature/Tenancy/IsolamentoEntreClinicasTest.php`, commit `f61f605`) e revisão obrigatória de qualquer uso de `withoutGlobalScopes` ou `DB::table`.
- `contexto/atas/2022-05-20-reuniao-tenancy.md:60` — "a separação física deixa de existir, o que aumenta o peso dos dados sensíveis em texto claro". Mitigação: a condição da ADR-010.
- A reescrita do comando de lembretes em `827b1b7` trocou a comparação de horário feita em PHP por uma feita no Postgres, e os lembretes passaram a sair adiantados: `contexto/slack/geral.md:25` (2022-11-08) — "os lembretes estão saindo 3 horas adiantados". A origem foi confirmada no canal: `contexto/slack/geral.md:32` — "isso veio na reescrita do comando na unificação, em junho?"; `contexto/slack/geral.md:33` — "veio. lembrete de 24h chegando 27h antes ninguém percebe". Corrigido em `81c9949` (2022-11-08, fix: lembretes saindo 3h adiantados).

### Diferenças entre a ata e o código

- A ata diz que os jobs carregam o `tenant_id` no payload (`contexto/atas/2022-05-20-reuniao-tenancy.md:52`). No código foi o contrário: o job de lembrete recebia o id da clínica desde `2fb26b9` (2020), e o commit `827b1b7` tirou esse parâmetro. No HEAD o job recebe só o id do agendamento (`app/Jobs/EnviarLembreteAgendamento.php:23`).
- Para a API, `827b1b7` criou um middleware que identificava a clínica por header (`app/Http/Middleware/IdentificarTenantPorCabecalho.php`, só no histórico). Duas semanas depois, `9356b12` o apagou e a clínica passou a vir do dono do token, como a ata descrevia (ver ADR-006).
- Needs Input: a ata marca uma reunião de acompanhamento para 2022-06-03 (`contexto/atas/2022-05-20-reuniao-tenancy.md:88`) e um ensaio da migração (`contexto/atas/2022-05-20-reuniao-tenancy.md:84`); nenhum dos dois tem registro nas fontes. Falta saber o que a reunião tratou e o resultado do ensaio; quem poderia responder: Thiago Fonseca, responsável pelo ensaio.

## Evidências

- Commits: `396964c` (2022-06-07, feat: escopo global de tenant nos models); `e75b0d0` (2022-06-08, feat: middleware IdentificarTenant); `08fab1a` (2022-06-09, feat: tabelas da clínica no schema public com tenant_id); `f60eb60` (2022-06-14, chore: comando para copiar os dados dos schemas); `f61f605` (2022-06-21, test: isolamento entre clínicas); `827b1b7` (2022-06-28, refactor: remove schema por clínica); `9356b12` (2022-07-12, fix(api): tenant identificado pelo dono do token); `d7a7363` (2022-08-09, chore: remove comandos de migração já executados). Origem: `a3612e0` (2022-04-14, docs: postmortem do deploy de 12/04).
- Arquivos no HEAD: `app/Tenancy/BelongsToTenant.php`, `app/Tenancy/TenantScope.php`, `app/Tenancy/TenantContext.php`, `app/Http/Middleware/IdentificarTenant.php`, `database/migrations/2022_06_09_162000_add_tenant_id_to_tabelas_da_clinica.php`, `database/migrations/2022_06_28_113000_remove_schema_from_tenants_table.php`, `tests/Feature/Tenancy/IsolamentoEntreClinicasTest.php`, `app/Console/Commands/EnfileirarLembretes.php`.
- Arquivos só no histórico: `app/Console/Commands/UnificarSchemas.php`, `app/Http/Middleware/IdentificarTenantPorCabecalho.php`.
- Rastros: `contexto/atas/2022-05-20-reuniao-tenancy.md:12` a `contexto/atas/2022-05-20-reuniao-tenancy.md:66` (contexto, opções, decisão, riscos e condição), `docs/postmortems/2022-04-12-deploy-travado.md:57`, `docs/postmortems/2022-04-12-deploy-travado.md:80`, `contexto/slack/arquitetura.md:147`, `contexto/slack/geral.md:25` a `contexto/slack/geral.md:33` (bug do fuso), `contexto/slack/geral.md:103`, `contexto/slack/geral.md:104` (fonte divergente).
