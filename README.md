# Horalis: como a reconstrução das decisões foi conduzida com IA

Este repositório é o código legado da Horalis, um SaaS de agendamento para clínicas, com a documentação que o desafio pede: 12 ADRs reconstruídas, o índice delas, o HLD e os diagramas C4 do sistema de hoje. Este README conta como a IA foi conduzida para produzir isso, onde ela errou e como cada erro foi pego. O [enunciado original](docs/adrs/ENUNCIADO.md) está guardado como foi recebido.

O registro completo do processo é o [diário de processo](docs/adrs/diario-processo.md); o que está aqui é um resumo dele, e nada aqui vai além do que ele, o histórico do git e as issues e PRs do GitHub mostram.

## Onde está cada parte da entrega e ordem de leitura

| Onde | O que é |
|---|---|
| `docs/adrs/README.md` | Índice das ADRs: linha do tempo, diagrama Mermaid das relações e os 22 candidatos que não viraram ADR, cada um com a justificativa pelos 3 Es |
| `docs/adrs/` | As 12 ADRs (arquivos de nome ADR-001 a ADR-012), no formato MADR, com status, data, âncora da data, relações, evidências e `Needs Input` |
| `docs/HLD.md` | HLD do sistema no HEAD: as dez seções, com 22 riscos e links para as 11 ADRs vigentes |
| `docs/c4/` | C4 em PlantUML: `docs/c4/horalis-c1.puml` (contexto), `docs/c4/horalis-c2.puml` (containers) e `docs/c4/horalis-c3.puml` (componentes do container da aplicação) |
| `docs/adrs/diario-processo.md` | Diário: ferramentas, ordem do trabalho, prompts e os 51 erros da IA que foram pegos |
| `docs/adrs/verifica-adrs.py` | Script que confere a entrega contra o git e os arquivos (ver [Como conferir](#como-conferir)) |
| `docs/adrs/notas-fontes.md` e `docs/adrs/mapeamento-decisoes.md` | Artefatos intermediários: o inventário das fontes e o mapa dos 34 candidatos. Não são ADRs |
| `docs/adrs/ENUNCIADO.md` | Cópia do enunciado |

Ordem sugerida de leitura:

1. Este README.
2. `docs/adrs/README.md`, que é a porta de entrada das decisões.
3. As ADRs, da 001 à 012: a numeração segue a data das decisões.
4. `docs/HLD.md`.
5. `docs/c4/`, do C1 ao C3.
6. Se quiser conferir o processo: o diário e, por último, os dois artefatos intermediários.

## Ferramentas de IA e o papel de cada uma

Uma ferramenta de IA só, o Claude Code, em papéis separados. Os commits do trabalho levam o co-autor Claude Fable 5.2.

| Ferramenta | Papel |
|---|---|
| Claude Code, sessão principal | Recebeu os meus prompts, copiou o enunciado, criou as issues, escreveu o brief de cada subagente, coordenou o ciclo, abriu e fez o merge dos PRs quando pedi, e rodou as conferências com a aplicação no ar |
| Claude Code, subagente de implementação, com a skill `ponytail` | Um por issue: leu as fontes, escreveu o artefato da etapa e as conferências dele, e aplicou as correções da revisão depois de conferir cada apontamento contra as fontes |
| Claude Code, subagente de revisão independente, com a skill `ponytail-review` | Um por issue, sem ter escrito o que revisava: refez a leitura das fontes por conta própria e, da validação em diante, plantou os próprios erros contra o script. No HLD e no C4 houve uma segunda revisão, por um terceiro subagente |
| Claude Code, subagente de validação (issue #4), com a skill `ponytail` | Conferiu as 12 ADRs contra as fontes sem tê-las escrito e criou o `docs/adrs/verifica-adrs.py` |

Apoio, sem IA: o script de conferência; o PlantUML 1.2026.10 com OpenJDK, para o comando do avaliador; o mermaid-cli 12.2.0, para renderizar os diagramas Mermaid antes do push; o navegador, em que a sessão principal abriu o índice e o HLD no GitHub depois do push e viu os três diagramas Mermaid renderizados; e o Docker Compose do repositório, para rodar os testes e a aplicação.

Os plugins do professor não foram instalados, por decisão minha. O gerador de C4 parte de um FDD, que este repositório não tem; os três diagramas foram escritos pelo subagente do C4, sem o gerador, com o HLD como mapa e o código como fonte de cada elemento e de cada seta.

## Como o trabalho foi organizado

O desafio foi dividido em 9 issues, e cada uma passou pelo mesmo ciclo: um subagente implementa; um segundo, independente, revisa o commit; o primeiro confere cada apontamento contra as fontes e corrige em um commit novo; a sessão abre o PR; o merge acontece quando eu peço.

| Etapa | Issue e PR | O que foi lido e feito, nesta ordem | Resultado |
|---|---|---|---|
| Enunciado e divisão | commit `bc63788` | Enunciado copiado; issues #1 a #9 criadas | `docs/adrs/ENUNCIADO.md` |
| 1. Preparação | #1, PR #10 | Rastros primeiro: `contexto/LEIA-ME.md`, depois as atas, o e-mail, os dois canais do Slack, `docs/ARQUITETURA.md` e o postmortem. Depois o código no HEAD: `app/`, `routes/`, `config/`, `database/migrations/`, `docker-compose.yml` e `docker/` | `docs/adrs/notas-fontes.md` e o diário |
| 2. Mapeamento | #2, PR #11 | Os 163 commits do histórico (mensagens, autores, datas, arquivos criados e apagados; o diff onde a mensagem não bastava), cruzados com os rastros relidos com número de linha | `docs/adrs/mapeamento-decisoes.md`: 12 candidatos a ADR, 22 descartados, 12 dúvidas |
| 3. ADRs | #3, PR #12 | Enunciado, mapeamento e todos os rastros de novo; os commits usados como fato, abertos um a um | As 12 ADRs |
| 4. Validação | #4, PR #13 | Um subagente que não escreveu as ADRs leu as 12 inteiras contra as fontes e comparou cada afirmação sobre um commit com o commit | `docs/adrs/verifica-adrs.py` e correções nas ADRs |
| 5. Índice | #5, PR #14 | Tabela e diagrama gerados a partir dos metadados das ADRs; os 22 descartados relidos contra commits e rastros | `docs/adrs/README.md` |
| 6. HLD | #6, PR #15 | O código no HEAD com número de linha; depois, a meu pedido, a aplicação no ar: 60 testes, lista de rotas, agendador e o fluxo dos lembretes | `docs/HLD.md` |
| 7. C4 | #7, PR #16 | O HLD como mapa e o código que cada diagrama afirma; o comando do avaliador rodado a cada nível | Os três arquivos de `docs/c4/` |
| 8. README | #8, PR #17 | O diário, o histórico do git e as issues e PRs | Este arquivo |
| 9. Verificação final | #9, PR #18 | Um clone novo do fork público, feito do GitHub; o fluxo do avaliador e os critérios de aceite, um a um, com o script e à mão; a sessão principal, o render e os links no GitHub | O registro no diário; nenhum artefato da entrega alterado |

O que as revisões mudaram: toda revisão levou a mudanças no artefato ou nas conferências da etapa.

Dos 51 erros do diário, 17 foram pegos por quem os cometeu, 23 pelo subagente de revisão independente, 6 pela segunda revisão do HLD e do C4, 3 pelo subagente de validação e 2 pelo subagente de uma etapa seguinte.

Os pegos por quem os cometeu apareceram na releitura do rascunho contra a fonte, num comando rodado sobre a fonte, na imagem renderizada, na conferência mecânica ou no teste com erros plantados.

No HLD pedi para instalar o PHP e rodar os testes e, antes do merge, perguntei o que faltava testar. A sessão listou três conferências (o render dos diagramas no GitHub, uma segunda revisão independente e as rotas do Ignition com a depuração desligada) e eu mandei fazer as três. No C4 a segunda revisão foi pedido meu.

## Prompts

### Prompts digitados por mim

Foram prompts curtos, de orquestração. Estão no diário como foram digitados, com os erros de digitação; estes são sete deles.

Para copiar o enunciado e dividir o trabalho:

```
Copie o enunciado para um arquivo. Habilite issues no repositório e crie issues para dividir as etapas do desafio
```

O que definiu o ciclo, na issue #1:

```
Ask a subagent to implement the first issue with /ponytail then another sub agent to make the reveiw with /ponytail-review  ask the first sub agent to make the fixes then create a PR
```

Para repetir o ciclo na issue #2 (nas seguintes o prompt foi `faça o merge do PR e faça o próximo issue`):

```
faça o merge do PR, e faça o próximo issue da mesma forma
```

Durante a etapa do HLD:

```
installe php e rode os testes
```

Antes do merge do PR do HLD:

```
O que falta testar para antes to merge
```

A resposta listou três conferências; mandei fazer:

```
sim, faça os três
```

Depois de aberto o PR do C4:

```
faça um segunda revisão independente
```

### Briefs escritos pela sessão principal para os subagentes

O método detalhado não está nos prompts acima. A partir de cada um deles, a sessão principal do Claude Code escreveu, em inglês, o brief de cada subagente. Não fui eu que digitei esses textos. Os três abaixo são trechos, não os briefs inteiros, e o diário os guarda numa seção à parte.

Do brief de implementação das ADRs (issue #3), as regras de conteúdo:

```
Content rules — the core of the challenge:
- Each ADR is ONE decision. It records what was decided and why, as the sources tell it. No new decisions, no opinion on old ones, no recommendations, no risks you see today (those go to the HLD later).
- Every motive, alternative and consequence must come from a source and carry its reference inline (trace `file:line`, or commit hash, or code path). Prefer short literal quotes for motives. A consequence may be a fact observable in the code/history (cite it) or something a source states — not what "usually" follows from such a decision.
- Where the sources do not answer the why, the alternatives or a consequence, write the literal marker `Needs Input` (untranslated, exactly this spelling) and say what is missing to know and who/what could answer. E.g. if no alternatives are recorded, "Opções consideradas" lists the chosen option as the only one recorded and marks `Needs Input`. If no negative consequence is sourced, mark `Needs Input` rather than inventing one.
```

Do brief de revisão das ADRs (issue #3), o primeiro item:

```
1. Paraphrase fidelity — the main risk. For EVERY sentence in Contexto, Opções consideradas, Decisão and Consequências of all 12 ADRs: does the cited source actually say that, in that sense? Open the cited line and its surrounding lines. Flag: claims with no reference; a quote that exists but is used to support something it doesn't say (out of context, different speaker, different topic, different date); causal links ("por isso", "para", "porque") that no source makes; consequences that are generic architecture wisdom rather than sourced facts; alternatives nobody in the sources considered; who-decided claims not in a source.
```

Do brief de revisão do mapeamento (issue #2):

```
Do your own independent pass over the evidence — do not just audit the document's internal consistency:
1. Walk the git history yourself (`git log --reverse --date=short --stat 683762f`, 163 commits) and read all traces (`contexto/`, `docs/ARQUITETURA.md`, `docs/postmortems/`, old README via `git show c6caa5f:README.md`). Build your own list of structural decisions BEFORE reading the map's conclusions closely, then compare.
```

## Erros da IA que foram pegos

O diário lista os 51 erros, cada um com o que aconteceu, a evidência e a correção: [Erros da IA que foram pegos](docs/adrs/diario-processo.md#erros-da-ia-que-foram-pegos). Seis deles, abaixo: quatro em que a IA preencheu uma lacuna com o que soava razoável e dois em que uma conferência parecia prova e não era. O número entre parênteses é o do item no diário.

Nenhum deles foi pego por mim lendo o texto: o diário não registra nenhum caso assim. O que fiz foi montar o ciclo (um subagente implementa, outro revisa, o primeiro corrige), pedir conferências a mais no HLD e no C4 e decidir o merge. Quem achou cada erro foi um subagente, um script ou a sessão principal, e está dito em cada item.

**1. Consequência com causa inventada (item 9).**
- O que a IA escreveu: no rascunho da ADR-005, como consequência negativa, que a API caiu junto com o painel no incidente de 2022 por estar no mesmo monólito.
- Evidência: o postmortem dá outra causa, e nenhuma fonte liga o erro ao fato de a API morar no monólito: `docs/postmortems/2022-04-12-deploy-travado.md:13` — "As clínicas cujos schemas ainda não tinham a coluna receberam erro 500 no painel e no app do paciente".
- Quem pegou: o próprio subagente das ADRs, ao reler o rascunho contra a fonte.
- Correção: o item saiu da ADR-005 e a seção ficou com `Needs Input`. Foi pego no rascunho, antes do primeiro commit; não há versão errada no histórico.

**2. Palpites dentro de `Needs Input` (itens 10 e 13).**
- O que a IA escreveu: marcações de `Needs Input` que traziam junto uma resposta possível. A primeira limpeza tirou três trechos e o diário registrou que os palpites tinham sido apagados; sobraram alternativas que ninguém levantou nas fontes, como ampliar a VPS (ADR-007), um volume compartilhado (ADR-008) e guardar a sessão no banco (ADR-009).
- Evidência: a busca por essas três opções nos rastros (`contexto/`, `docs/ARQUITETURA.md` e `docs/postmortems/`) não volta nada.
- Quem pegou: os três primeiros, o subagente das ADRs; os que sobraram, o subagente de revisão.
- Correção: as marcações dizem só que nenhuma fonte registra outra opção, o que falta saber e quem poderia responder. Os três primeiros foram pegos no rascunho, antes do primeiro commit, e não há versão errada deles no histórico; os que sobraram saíram no commit `c387feb`.

**3. Interpretação escrita como fato (itens 12 e 15).**
- O que a IA escreveu: na divergência da ADR-011, que o que Thiago Fonseca confirma em 2023 é que a conta caiu, não o motivo.
- Evidência: a mensagem a que ele responde, `contexto/slack/geral.md:103`, traz as duas coisas, a queda do custo e o motivo; a resposta é `contexto/slack/geral.md:104` — "sim, a conta caiu bastante depois disso". Dizer a qual das duas o sim se refere é interpretação.
- Quem pegou: o subagente de revisão. Na etapa seguinte, o subagente de validação viu que a correção tinha trocado uma interpretação por outra: o texto novo omitia o sim.
- Correção: foram três redações (`c387feb`, `300ec22`, `196e223`) até a ADR-011 ficar só com os fatos: a resposta começa com sim, fala só da conta e não diz a qual dos dois se refere.

**4. Fato atribuído ao commit errado (item 11).**
- O que a IA escreveu: na ADR-004, que a variável `LEMBRETES_CANAL` foi criada em `ecca671`. Ela viu a variável no diff desse commit e não olhou o anterior.
- Evidência: `git show 8aad430 -- config/lembretes.php` cria o arquivo já com a variável; `ecca671` só muda o valor padrão e a acrescenta ao `.env.example`.
- Quem pegou: o subagente de revisão.
- Correção: a ADR-004 cita os dois commits, cada um com o que fez (commit `c387feb`).

**5. O script de conferência pulava hashes só de dígitos (item 18).**
- O que a IA escreveu: no `docs/adrs/verifica-adrs.py`, uma expressão que só tratava como hash o que tivesse letra e dígito. Dois hashes reais da ADR-003, `2187466` e `6252025`, nunca eram conferidos, e o script terminava sem falha.
- Evidência: o revisor trocou um dígito de `2187466` numa cópia da ADR-003 e o script passou; a contagem dizia 64 hashes, e são 66.
- Quem pegou: o subagente de revisão.
- Correção: todo hexadecimal de 7 a 40 caracteres entre crases é tratado como hash e tem de ser um commit. O erro plantado passou a ser acusado (commit `196e223`).

**6. Risco do HLD com uma condição que o pacote não tem, e o teste que parecia desmenti-lo (itens 34 e 37).**
- O que a IA escreveu: no risco do HLD sobre as rotas de depuração do Ignition, que com a depuração ligada elas respondem sem autenticação. Ela tinha lido o código do pacote e resumido a condição pela metade.
- Evidência: as três rotas exercitadas em quatro combinações de depuração e ambiente: com a depuração ligada e o ambiente `production`, 404 nas três. A primeira tentativa desse teste também enganou: com `php artisan serve` e `APP_DEBUG=false` a resposta foi 200, porque o `serve` não repassa a variável ao servidor que inicia; o que denunciou foi imprimir a configuração efetiva junto com a resposta.
- Quem pegou: a segunda revisão e a sessão principal, nas três conferências que a sessão propôs e eu mandei fazer antes do merge do HLD; o teste enganoso, a própria sessão principal.
- Correção: o HLD traz a condição completa e separa o que foi exercitado do que foi só lido (commit `f87450b`); as requisições passaram a ser feitas pelo kernel HTTP, com a configuração efetiva impressa.

## Como conferir

```sh
python3 docs/adrs/verifica-adrs.py
java -jar plantuml.jar -checkonly "docs/c4/*.puml"
cp .env.example .env && docker compose up -d --build
docker compose exec app php artisan test
```

- O script roda da raiz, com python3 sem dependências, exige a branch local `main` e sai com código 1 se algo falhar. Ele confere, nas ADRs, no índice, no HLD, nos diagramas e neste README: nomes, numeração, datas, status, seções e relações das ADRs; se cada hash é um commit; se cada caminho existe; se cada `arquivo:linha` existe e se cada citação entre aspas está na linha citada; se a tabela e o diagrama do índice são iguais aos metadados; se o HLD e o C4 trazem os serviços do `docker-compose.yml` e nada do que deixou de existir. Ele não confere se o texto diz o que a fonte diz além das citações literais; essa leitura foi feita pelos subagentes de implementação, de revisão e de validação.
- Da etapa das ADRs em diante, as conferências novas foram testadas com erros plantados numa cópia fora do repositório. Foi esse teste, feito também pelos revisores com os próprios erros, que achou os furos do script.
- O segundo comando é o do avaliador e precisa do `plantuml.jar` na pasta atual, ou do caminho até ele; termina com código 0 no PlantUML 1.2026.10.
- O terceiro sobe os contêineres do `docker-compose.yml`, como o enunciado descreve, e o quarto roda os 60 testes da aplicação dentro do contêiner `app`.

## Limites

- **O que não foi exercitado.** Com a aplicação no ar foram conferidos os testes, as rotas, o agendador, respostas sem autenticação e o fluxo dos lembretes com o driver de log. Não foram exercitados o painel com login feito à mão, a API com um token real fora dos testes, o upload de anexo, o envio de verdade pelo WhatsApp e pelo Twilio, e nada da produção, que o repositório não descreve. A lista completa é o último item dos [riscos do HLD](docs/HLD.md#riscos).
- **Os 3 Es.** O enunciado só nomeia os três termos, e o material do curso não está no repositório. A leitura usada para descartar os 22 candidatos não vem do curso: foi escrita pela IA no mapeamento, eu a mantive e ela está no índice. Não há registro de comparação dela com a aula do curso.
- **Decisões no meio do caminho.** O mapeamento terminou com 12 dúvidas para eu decidir. Respondi a elas em 2026-12-15, aceitando a recomendação em cada uma, no fim do trabalho e não enquanto as ADRs eram escritas. As datas das ADR-001 e ADR-010 foram propostas pela sessão principal e aceitas por mim nessa mesma data.
- **Os números das revisões.** O que cada revisor leu e rodou está no diário como o relatório dele conta. Ninguém repetiu essas contagens.
- **Plugins do professor.** Não foram instalados, por decisão minha: o enunciado deixa livre a escolha de ferramentas, e eles não são critério de aceite.
- **Verificação final.** A conferência da entrega inteira contra os critérios de aceite foi a issue #9, feita num clone novo do fork, sobre o commit `9aafa1c`: os dois comandos de restrição, o script e o `-checkonly` do avaliador passaram, e nenhum critério conferido falhou. O render dos diagramas e os links no GitHub foram conferidos no navegador pela sessão principal; dos diagramas, só a presença do quadro renderizado. Ficaram de fora os critérios que dependem da lista interna do avaliador. O comando e o resultado de cada item estão no diário.
