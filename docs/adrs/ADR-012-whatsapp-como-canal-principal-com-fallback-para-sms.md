# ADR-012: WhatsApp como canal principal com fallback para SMS

- Status: Accepted
- Data: 2023-09-12
- Âncora da data: anúncio no #geral (`contexto/slack/geral.md:85`, 2023-09-12); o commit `16d93d2` é do mesmo dia
- amends: [ADR-004](ADR-004-sms-via-twilio-com-interface-de-canal-de-lembrete.md)

## Contexto

Desde 2020 o lembrete saía por SMS, um canal só para todas as clínicas, atrás da interface `CanalLembrete` (ADR-004). O WhatsApp já era pedido naquela época (`contexto/slack/arquitetura.md:49`) e ficou para depois: `contexto/slack/arquitetura.md:50` — "whatsapp oficial hoje é bem burocrático".

Em 2023 a decisão aparece nas fontes como anúncio, com o resultado de um piloto: `contexto/slack/geral.md:87` — "números do piloto (40 clínicas, julho e agosto): faltas caíram de 18% pra 11%".

Needs Input: como o piloto rodou. A mensagem fala em julho e agosto, mas o primeiro commit com código de WhatsApp é `174d1ba`, de 2023-09-05; nenhuma fonte diz com que código ou ferramenta o piloto foi feito. Quem poderia responder: Rafael Lima, autor do anúncio, e Marcos Teixeira e Juliana Prado, que comentam a implementação (`contexto/slack/geral.md:90`, `contexto/slack/geral.md:96`).

## Opções consideradas

1. **Ficar só no SMS.** Pergunta feita em `contexto/slack/geral.md:93` — "por que não ficamos só no SMS, já que funcionava?". Resposta: `contexto/slack/geral.md:94` — "o SMS é o 18% do piloto. é caro por mensagem e paciente lê muito menos que whatsapp".
2. **WhatsApp por um BSP (intermediário).** Levantada em `contexto/slack/geral.md:95`. Descartada: `contexto/slack/geral.md:96` — "cobram por mensagem em cima do que a meta já cobra, e seria mais um intermediário guardando dado de paciente".
3. **WhatsApp direto na Cloud API da Meta, com SMS de fallback** (escolhida). `contexto/slack/geral.md:97` — "a Cloud API direta ficou simples".

## Decisão

`contexto/slack/geral.md:85` — "a partir de hoje o WhatsApp é o canal principal dos lembretes em todas as clínicas. SMS fica de fallback". A regra: `contexto/slack/geral.md:86` — "sem aceite, ou se a mensagem falhar, sai SMS como antes".

O motivo registrado é o resultado do piloto (`contexto/slack/geral.md:87`) e a comparação com o SMS (`contexto/slack/geral.md:94`).

Isto emenda a ADR-004 sem substituí-la: a interface e o canal de SMS continuam em uso. O WhatsApp entrou como mais uma implementação da interface (`contexto/slack/geral.md:90`). O que mudou foi o canal principal e a regra de um canal único: a configuração passou de um canal escolhido por variável de ambiente para uma cadeia fixa, `config/lembretes.php:7` (commit `16d93d2`).

No HEAD: `app/Lembretes/Canais/WhatsAppCloud.php:21` (aceite do paciente), `app/Lembretes/CanalComFallback.php` (a cadeia) e `app/Lembretes/FabricaDeCanais.php:14`.

Needs Input, em dois pontos:

- **Por que o aceite do paciente é exigido.** `contexto/slack/geral.md:86` dá a regra, não o motivo. Quem poderia responder: Rafael Lima ou a DPO, Paula Mendes.
- **Por que o SMS ficou como fallback em vez de sair.** Nenhuma fonte discute a opção de desligar o SMS. Quem poderia responder: Rafael Lima.

## Consequências

### Positivas

- Queda das faltas nas clínicas do piloto, de 18% para 11% (`contexto/slack/geral.md:87`). O número vale só para as clínicas do piloto (`contexto/slack/geral.md:100`).
- Pouca mudança no código existente: `contexto/slack/geral.md:90` — "quase não mexemos no job".
- Sem intermediário a mais guardando dado de paciente (`contexto/slack/geral.md:96`).

### Negativas

Fatos das fontes, que nenhuma delas comenta como custo:

- no lançamento o aceite só podia ser marcado no painel: `contexto/slack/geral.md:92` — "no app entra na próxima versão";
- a interface ganhou um método, `aceita` (`app/Lembretes/CanalLembrete.php:11`, commit `16d93d2`), e o cadastro do paciente ganhou um campo (`e1dc55f`);
- o canal de e-mail ficou fora da cadeia e foi apagado em `5b4aca3` (2023-12-05, chore: remove canal de e-mail dos lembretes). Needs Input: nenhum rastro comenta essa remoção.

Needs Input: nenhuma fonte registra uma consequência negativa desta decisão, nem o resultado depois do piloto, com todas as clínicas. Falta saber o custo por mensagem e a taxa de queda para o SMS; quem poderia responder é o time atual, com os números de envio.

## Evidências

- Commits: `174d1ba` (2023-09-05, feat: canal de whatsapp pela cloud api); `e1dc55f` (2023-09-06, feat: opt-in de whatsapp no cadastro do paciente); `16d93d2` (2023-09-12, feat: whatsapp como canal principal com fallback para sms); `0e38e8f` (2023-09-19, test: fallback dos canais de lembrete).
- Arquivos no HEAD: `app/Lembretes/Canais/WhatsAppCloud.php`, `app/Lembretes/CanalComFallback.php`, `app/Lembretes/FabricaDeCanais.php`, `app/Lembretes/CanalLembrete.php`, `config/lembretes.php`, `database/migrations/2023_09_06_104000_add_aceita_whatsapp_to_pacientes_table.php`.
- Arquivo só no histórico: `app/Lembretes/Canais/EmailCanal.php`.
- Rastros: `contexto/slack/geral.md:85` a `contexto/slack/geral.md:97` (anúncio, regra, piloto e perguntas), `contexto/slack/geral.md:100`, `contexto/slack/arquitetura.md:49`, `contexto/slack/arquitetura.md:50`.
