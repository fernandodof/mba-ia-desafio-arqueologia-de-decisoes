# ADR-002: Isolamento por schema por clínica

- Status: Superseded
- Data: 2019-04-02
- Âncora da data: ata do kickoff técnico (`contexto/atas/2019-04-02-kickoff-tecnico.md:5`), decisão em `contexto/atas/2019-04-02-kickoff-tecnico.md:57`
- superseded by: [ADR-011](ADR-011-schema-unico-com-tenant-id-e-escopo-global.md)

## Contexto

O sistema guardaria dados de saúde de pacientes de várias clínicas no mesmo banco. Na reunião de kickoff, a CEO levou a orientação do advogado da empresa: `contexto/atas/2019-04-02-kickoff-tecnico.md:55` — "ele recomendou que os dados de cada clínica fiquem isolados uns dos outros da forma mais forte que for viável, para que um erro de programação não exponha pacientes de uma clínica para outra".

## Opções consideradas

1. **Um schema por clínica no mesmo banco** (escolhida).
2. **Banco único com uma coluna de clínica em cada tabela.** `contexto/atas/2019-04-02-kickoff-tecnico.md:59` — "filtrando por ela nas consultas". Descartada: `contexto/atas/2019-04-02-kickoff-tecnico.md:60` — "basta uma consulta sem o filtro para mostrar dados de outra clínica".

## Decisão

Isolar as clínicas por schema: `contexto/atas/2019-04-02-kickoff-tecnico.md:57` — "A aplicação identifica a clínica pelo usuário logado e aponta para o schema certo em cada requisição." Cada clínica ganhou um schema `clinica_<slug>` com as mesmas tabelas.

O motivo é o isolamento pedido pelo advogado: `docs/ARQUITETURA.md:28` — "O isolamento por schema existe por causa da LGPD."

Como foi implementado (2019): um middleware troca o `search_path` da conexão (`docs/ARQUITETURA.md:32`, commit `7a4da6a`); as migrations das tabelas da clínica ficam numa pasta própria e rodam em todos os schemas com o comando `tenants:migrate` (`docs/ARQUITETURA.md:33`, commit `797ec44`); o comando `tenants:criar` cria o schema de uma clínica nova (`docs/ARQUITETURA.md:35`, commit `47031f4`).

Esta decisão foi substituída em 2022 pela ADR-011. O código dela saiu do repositório em dois commits: `08fab1a` (2022-06-09, feat: tabelas da clínica no schema public com tenant_id) levou as migrations de `database/migrations/tenant` para a pasta comum, e `827b1b7` (2022-06-28, refactor: remove schema por clínica) apagou o middleware, o gerenciador de schemas e os dois comandos.

## Consequências

### Positivas

- `contexto/atas/2019-04-02-kickoff-tecnico.md:60` — "Com schemas separados, uma consulta esquecida não enxerga outra clínica."
- `docs/ARQUITETURA.md:28` — "um filtro esquecido numa consulta não tem como mostrar o paciente de outra clínica".

### Negativas

- Foi preciso construir ferramentas próprias: `contexto/atas/2019-04-02-kickoff-tecnico.md:62` — "vai ser preciso um jeito de rodar as migrations em todos os schemas e de criar o schema quando uma clínica nova entrar".
- Uma migration de tabela da clínica posta na pasta comum cria a tabela só no schema público e a tela quebra (`docs/ARQUITETURA.md:37`).
- A pergunta sobre em qual schema fica uma tabela nova aparece duas vezes nas fontes: `contexto/slack/arquitetura.md:26` (2020, tabela de jobs) — "em qual schema essa tabela ficaria"; `contexto/slack/arquitetura.md:94` (2021, tokens da API) — "o paciente loga antes de a gente saber a clínica".
- O tempo de migration cresceu com o número de clínicas: `docs/postmortems/2022-04-12-deploy-travado.md:57` — "O tempo total é a soma do tempo de cada schema, e cresce com o número de clínicas."

## Evidências

- Commits: `3b304c1` (2019-05-06, wip tenancy); `7a4da6a` (2019-05-08, schema por clinica: migrations da clinica separadas e search_path no middleware); `797ec44` (2019-05-10, comando tenants:migrate); `a9fcba1` (2019-05-14, ajustes na agenda pra funcionar com o schema da clinica); `47031f4` (2019-05-17, comando pra criar clinica nova (tenants:criar)); remoção em `08fab1a` (2022-06-09, feat: tabelas da clínica no schema public com tenant_id) e `827b1b7` (2022-06-28, refactor: remove schema por clínica).
- Arquivos só no histórico (não existem no HEAD): `app/Http/Middleware/DefinirSchemaTenant.php`, `app/Tenancy/GerenciadorSchemas.php`, `app/Console/Commands/TenantsMigrate.php`, `app/Console/Commands/CriarTenant.php`, pasta `database/migrations/tenant`.
- Arquivo no HEAD: `database/migrations/2019_05_06_140000_create_tenants_table.php`.
- Rastros: `contexto/atas/2019-04-02-kickoff-tecnico.md:55` (orientação do advogado), `contexto/atas/2019-04-02-kickoff-tecnico.md:57` (decisão), `contexto/atas/2019-04-02-kickoff-tecnico.md:59`, `contexto/atas/2019-04-02-kickoff-tecnico.md:60` (alternativa), `docs/ARQUITETURA.md:28`, `docs/ARQUITETURA.md:32`, `docs/ARQUITETURA.md:33`, `docs/ARQUITETURA.md:35`, `docs/ARQUITETURA.md:37`.
- Fato sobre as fontes: `docs/ARQUITETURA.md` ainda descreve o schema por clínica como o estado do sistema; o documento é de julho de 2019 (`docs/ARQUITETURA.md:3`) e o código mudou em `08fab1a` (as migrations de `database/migrations/tenant`) e em `827b1b7` (o middleware, o gerenciador de schemas e os dois comandos).
