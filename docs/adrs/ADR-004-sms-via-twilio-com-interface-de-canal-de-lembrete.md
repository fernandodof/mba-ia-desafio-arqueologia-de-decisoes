# ADR-004: SMS via Twilio com interface de canal de lembrete

- Status: Accepted
- Data: 2020-03-10
- Âncora da data: mensagem no #arquitetura (`contexto/slack/arquitetura.md:53`, 2020-03-10); o commit `850b301` é do mesmo dia
- depends on: [ADR-003](ADR-003-fila-redis-com-worker-dedicado-para-lembretes.md)
- amended by: [ADR-012](ADR-012-whatsapp-como-canal-principal-com-fallback-para-sms.md)

## Contexto

O lembrete saía só por e-mail, como combinado no MVP (`contexto/atas/2019-04-02-kickoff-tecnico.md:25`). Em 2020-03-10 a CEO trouxe o retorno das clínicas:

- `contexto/slack/arquitetura.md:46` — "todas falam a mesma coisa: paciente não lê e-mail";
- numa das clínicas, `contexto/slack/arquitetura.md:47` — "faltas subiram pra 22% em fevereiro".

As clínicas pediam SMS e WhatsApp (`contexto/slack/arquitetura.md:49`). O envio já acontecia dentro do job da fila (ADR-003).

## Opções consideradas

1. **Continuar só no e-mail, mudando texto e horário** (`contexto/slack/arquitetura.md:51`). Descartada: `contexto/slack/arquitetura.md:52` — "o paciente não abre o e-mail, não é questão de horário".
2. **WhatsApp já em 2020.** Descartada naquele momento: `contexto/slack/arquitetura.md:50` — "whatsapp oficial hoje é bem burocrático. sms dá pra fazer rápido".
3. **SMS por um provedor externo, o Twilio** (escolhida). `contexto/slack/arquitetura.md:54` — "olhei o Twilio, API simples e tem número brasileiro".
4. **Sobre quem escolhe o canal: a clínica, nas configurações** (`contexto/slack/arquitetura.md:58`). Descartada: `contexto/slack/arquitetura.md:59` — "por enquanto simples: um canal pra todo mundo", por configuração.

Needs Input: nenhuma fonte registra outro provedor de SMS avaliado nem comparação de preço; a única frase sobre a escolha do Twilio é a de `contexto/slack/arquitetura.md:54`. Quem poderia responder: Rafael Lima (autor da mensagem) ou Marcos Teixeira, que criou a conta (`contexto/slack/arquitetura.md:62`); a planilha de custo citada em `contexto/slack/arquitetura.md:64` não está nas fontes.

## Decisão

Enviar o lembrete por SMS, pelo Twilio: `contexto/slack/arquitetura.md:53` — "ficar só no e-mail não resolve as faltas. vamos de SMS"; `contexto/slack/arquitetura.md:54` — "provedor externo, não vou inventar nada".

O job não fala com o provedor: fala com uma interface `CanalLembrete`, e e-mail e SMS são implementações dela (`contexto/slack/arquitetura.md:56` — "o job não chama o Twilio direto"). O motivo da interface é o WhatsApp futuro: `contexto/slack/arquitetura.md:55` — "um dia vai ter WhatsApp, deixa preparado"; `contexto/slack/arquitetura.md:57` — "quando vier whatsapp é só mais uma".

Um único canal vale para todas as clínicas, escolhido por configuração (`contexto/slack/arquitetura.md:59`, commits `8aad430` e `ecca671`).

No HEAD: `app/Lembretes/CanalLembrete.php:7`, `app/Lembretes/Canais/SmsTwilio.php` e a chamada dentro do job em `app/Jobs/EnviarLembreteAgendamento.php:36`.

## Consequências

### Positivas

- Em produção em seis dias: `contexto/slack/arquitetura.md:65` (2020-03-16) — "SMS em produção nas 3 parceiras primeiro".
- A interface serviu ao WhatsApp em 2023 (ADR-012): `contexto/slack/geral.md:90` — "quase não mexemos no job"; `contexto/slack/geral.md:91` — "a interface de 2020 se pagou".

### Negativas

- Custo por mensagem e leitura menor que a do WhatsApp, dito em 2023: `contexto/slack/geral.md:94` — "é caro por mensagem e paciente lê muito menos que whatsapp".
- Fato, que nenhuma fonte comenta como custo: em 2024 a instabilidade do provedor prendeu e repetiu lembretes: `contexto/slack/arquitetura.md:162` (2024-03-12) — "o provedor de SMS ficou instável (Twilio estourando timeout direto) e vi job de lembrete preso e alguns repetidos".
- Needs Input: nenhuma fonte mede as faltas depois do SMS de 2020. O número de 2023 em `contexto/slack/geral.md:94` — "o SMS é o 18% do piloto" — é das 40 clínicas do piloto (`contexto/slack/geral.md:87`); o de `contexto/slack/arquitetura.md:47` é de uma clínica só, em 2020.

### Diferenças entre o rastro e o código

- A mensagem descreve a interface com um método, `enviar` (`contexto/slack/arquitetura.md:56`). No commit `850b301` ela nasceu com dois, `nome` e `enviar`; no HEAD tem três (`app/Lembretes/CanalLembrete.php:9`, `app/Lembretes/CanalLembrete.php:11`, `app/Lembretes/CanalLembrete.php:13`), e o terceiro, `aceita`, entrou em `16d93d2` (ADR-012).
- O canal de e-mail, que a mensagem previa como uma das implementações, foi apagado em `5b4aca3` (2023-12-05, chore: remove canal de e-mail dos lembretes). Needs Input: nenhum rastro comenta essa remoção.
- A configuração de canal único (`LEMBRETES_CANAL`, criada em `8aad430` com o e-mail como padrão; `ecca671` mudou o padrão para SMS e a pôs no `.env.example`) deixou de existir em `16d93d2`; hoje vale `config/lembretes.php:7` (ADR-012).

## Evidências

- Commits: `850b301` (2020-03-10, interface de canal pros lembretes); `8aad430` (2020-03-12, canal de sms (twilio)); `ecca671` (2020-03-16, config dos lembretes no env); `8e6ba6a` (2020-07-08, canal log pros lembretes em dev).
- Arquivos no HEAD: `app/Lembretes/CanalLembrete.php`, `app/Lembretes/Canais/SmsTwilio.php`, `app/Lembretes/Canais/LogCanal.php`, `config/lembretes.php`, `app/Jobs/EnviarLembreteAgendamento.php`.
- Arquivos só no histórico: `app/Lembretes/Canais/EmailCanal.php`, `app/Mail/LembreteConsulta.php` (apagado em `850b301`).
- Rastros: `contexto/slack/arquitetura.md:46` a `contexto/slack/arquitetura.md:61` (conversa de 2020-03-10), `contexto/slack/arquitetura.md:65`, `contexto/slack/geral.md:90`, `contexto/slack/geral.md:91`, `contexto/slack/geral.md:94`.
