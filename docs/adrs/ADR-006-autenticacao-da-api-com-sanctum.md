# ADR-006: Autenticação da API com Sanctum

- Status: Accepted
- Data: 2021-02-17
- Âncora da data: mensagem de fechamento no #arquitetura (`contexto/slack/arquitetura.md:93`, 2021-02-17)
- depends on: [ADR-005](ADR-005-api-rest-versionada-na-url-dentro-do-monolito.md)
- relates to: [ADR-011](ADR-011-schema-unico-com-tenant-id-e-escopo-global.md)

## Contexto

A API do app do paciente (ADR-005) precisava de um jeito de autenticar o paciente. O painel usava login com sessão, só para a equipe da clínica (`docs/ARQUITETURA.md:59`). A conversa aconteceu no mesmo dia e no mesmo canal em que a API foi definida.

## Opções consideradas

1. **JWT com o pacote tymon/jwt-auth.** Proposta em `contexto/slack/arquitetura.md:88` — "que eu usava no meu emprego anterior". Objeção: `contexto/slack/arquitetura.md:89` — "jwt stateless é chato de revogar. paciente perde o celular, clínica bloqueia o paciente, como derruba o token?". Os remendos citados (`contexto/slack/arquitetura.md:90` — "blacklist no cache, ou token curto com refresh") foram recusados: `contexto/slack/arquitetura.md:91` — "aí a gente reinventa sessão em cima de jwt".
2. **Laravel Sanctum, com token opaco guardado no banco** (escolhida).

## Decisão

`contexto/slack/arquitetura.md:93` — "fechado: REST, /api/v1, Sanctum com um token por dispositivo". Os motivos:

- `contexto/slack/arquitetura.md:91` — "token opaco guardado no banco, revogar é apagar a linha";
- `contexto/slack/arquitetura.md:92` — "é oficial do laravel, menos uma dependência de terceiro".

No HEAD: a dependência em `composer.json:10` e o middleware `auth:sanctum` em `routes/api.php:11`.

## Consequências

### Positivas

- Revogar um token é apagar uma linha no banco (`contexto/slack/arquitetura.md:91`).
- Uma dependência de terceiro a menos (`contexto/slack/arquitetura.md:92`).

### Negativas

- Com o schema por clínica (ADR-002), a tabela de tokens trouxe um problema: `contexto/slack/arquitetura.md:94` — "o paciente loga antes de a gente saber a clínica". A saída de 2021 foi a tabela no schema da clínica e um header a mais em toda chamada: `contexto/slack/arquitetura.md:95` — "o app manda o slug da clínica no login e no header X-Clinica, e o middleware ajusta o search_path antes do sanctum".
- Needs Input: nenhuma fonte registra outra consequência negativa do Sanctum. Quem poderia responder: Beatriz Nogueira, que implementou a API.

### Diferenças entre o rastro e o código

- O header `X-Clinica` descrito em `contexto/slack/arquitetura.md:95` não existe mais. Com a ADR-011, o commit `827b1b7` criou um middleware por header (`app/Http/Middleware/IdentificarTenantPorCabecalho.php`, só no histórico) e o commit `9356b12` (2022-07-12, fix(api): tenant identificado pelo dono do token) o apagou. No HEAD a clínica vem do dono do token: `app/Http/Middleware/IdentificarTenant.php:21`, aplicado em `routes/api.php:11`.

## Evidências

- Commits: `4381c6b` (2021-03-02, feat(api): instala sanctum); `e75f608` (2021-03-04, feat(api): login do paciente por token); `7e10085` (2021-04-20, feat: senha do app na ficha do paciente).
- Arquivos no HEAD: `config/sanctum.php`, `database/migrations/2019_12_14_000001_create_personal_access_tokens_table.php`, `app/Http/Controllers/Api/V1/AuthController.php`, `composer.json`, `routes/api.php`.
- Rastros: `contexto/slack/arquitetura.md:88` a `contexto/slack/arquitetura.md:93` (proposta, objeção e fechamento), `contexto/slack/arquitetura.md:94`, `contexto/slack/arquitetura.md:95` (2021-02-18, tabela de tokens).
- Fato sobre as datas: os commits são posteriores à decisão; a data é a do rastro.
