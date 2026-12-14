# Diário de processo

Anotações de trabalho que vão alimentar o README final. Só entra aqui o que aconteceu de fato; seções vazias ficam vazias até haver o que registrar.

## Ferramentas de IA e papel de cada uma

| Ferramenta | Papel até aqui |
|---|---|
| Claude Code (sessão principal) | Recebe os prompts do autor, copia o enunciado, cria as issues e coordena os subagentes |
| Claude Code, subagente de implementação, seguindo a skill `ponytail` | Leitura das fontes (rastros, código no HEAD, metadados do git), redação de `docs/adrs/notas-fontes.md` e deste diário, conferência de caminhos e hashes pelo terminal, correções pedidas pela revisão |
| Claude Code, subagente de revisão independente, seguindo a skill `ponytail-review` | Revisão do commit `4f40847` contra os arquivos e o histórico |

Ferramentas de apoio e situação em 2026-12-14:

- **Java:** OpenJDK 27.0.1.1, instalado pelo Homebrew. É keg-only, então o binário fica em `/opt/homebrew/opt/openjdk/bin/java`; esse diretório foi adicionado ao PATH no `~/.zshrc`.
- **PlantUML:** versão 1.2026.10, baixada das releases oficiais do PlantUML no GitHub para `~/.local/share/plantuml/plantuml.jar`, fora do repositório. O SHA-256 do arquivo baixado (`e9bc9e6b2eb715e8c0c929f3dcb5fc1923be13f37599b09c293c66d354e88686`) é o mesmo que a página da release informa. Comandos usados:

  ```
  curl -fsSL -o ~/.local/share/plantuml/plantuml.jar https://github.com/plantuml/plantuml/releases/download/v1.2026.10/plantuml.jar
  /opt/homebrew/opt/openjdk/bin/java -jar ~/.local/share/plantuml/plantuml.jar -version
  /opt/homebrew/opt/openjdk/bin/java -jar ~/.local/share/plantuml/plantuml.jar -checkonly "<pasta>/*.puml"
  ```

  O `-version` responde `PlantUML version 1.2026.10`. O `-checkonly` foi testado fora do repositório com um arquivo C4 mínimo usando `!include <C4/C4_Context>` e terminou com código 0; com um arquivo propositalmente inválido terminou com código 200 e a mensagem "Some diagram description contains errors".
- **Plugins do professor:** não instalados. A instalação é um comando interativo do Claude Code (`/plugin install <plugin>@fullcycle-claude-marketplace`) que só o usuário roda. Pendente, junto com a avaliação do que aproveitar.
- **`docker compose up`:** não executado (passo opcional). O mapa do HEAD em `notas-fontes.md` vem só da leitura dos arquivos.

## Ordem do trabalho

1. Enunciado copiado para `docs/adrs/ENUNCIADO.md` (commit `bc63788`).
2. Trabalho dividido em issues no GitHub, da nº 1 (preparação) à nº 9 (verificação final e entrega).
3. Preparação (issue nº 1), na branch `issue-1-preparacao`:
   - um subagente implementou a issue (commit `4f40847`): clone conferido como completo e hash do último commit do base anotado (`683762ff17c93179b597bb06c703a80d82d82d06`); leitura de `contexto/LEIA-ME.md` primeiro, depois atas, e-mail e os dois canais do Slack, `docs/ARQUITETURA.md` e o postmortem; leitura do código no HEAD (`app/`, `routes/`, `config/`, `database/migrations/`, `docker-compose.yml`, `docker/`); resultado em `docs/adrs/notas-fontes.md`;
   - um segundo subagente, independente, revisou o commit. Segundo o relatório da revisão, ele conferiu cerca de 178 referências `caminho:linha` e cerca de 30 citações, não achou fato errado e apontou omissões;
   - o primeiro subagente conferiu cada apontamento contra os arquivos e o histórico e aplicou as correções em um commit novo, o mesmo que traz esta versão do diário. Um apontamento chegou com um detalhe impreciso (dizia que os três arquivos de `scripts/` tinham sido criados em `e4cf1d5`); o `git log --diff-filter=A` mostra que `scripts/deploy.sh` e `scripts/crontab` são de `48fa4b5`, e foi isso que entrou nas notas.
4. Mapeamento (issue nº 2), na branch `issue-2-mapeamento`:
   - um subagente, seguindo a skill `ponytail`, leu os 163 commits até o base com `git log --reverse --date=short` (mensagens, autores, datas) e `git log --name-status` (arquivos criados, apagados e renomeados por commit), e abriu com `git show` os commits em que a mensagem não bastava (por exemplo `69b2887`, `827b1b7`, `9356b12`, `16d93d2`, `23ac85a`, `40d1dc9`); usou `git log -S` para achar onde termos como `X-Clinica`, `minio`, `mailhog` e `graphql` entraram e saíram;
   - cruzou o histórico com os rastros já inventariados em `notas-fontes.md`, relendo cada rastro com `cat -n` para tirar linha e citação do arquivo original;
   - resultado em `docs/adrs/mapeamento-decisoes.md`: 12 candidatos a ADR em ordem de data, 22 candidatos descartados com a justificativa pelos 3 Es, tabela-resumo e 12 dúvidas para o autor decidir;
   - antes do commit, um script descartável (fora do repositório) conferiu o arquivo: 98 hashes com `git cat-file -e`, os caminhos contra o HEAD ou `git log --oneline -- <caminho>`, 143 referências `caminho:linha` e 92 citações comparadas com a linha citada. As citações que o script não alcança (as que vêm antes da referência) foram conferidas com `sed -n` e `grep`. Os erros que essa conferência pegou estão na seção de erros (itens 3 a 5).
   - um segundo subagente, independente, revisou o commit `33628dc`. Segundo o relatório da revisão, ele montou a própria lista de decisões a partir dos 163 commits e dos rastros antes de comparar, e chegou às mesmas 12 decisões e aos mesmos casos que não pedem ADR; conferiu hashes, caminhos e citações e não apontou correção obrigatória, só ajustes;
   - o primeiro subagente conferiu cada apontamento contra os diffs (`git show`) e os rastros antes de escrever, e aplicou todos em um commit novo, o mesmo que traz esta versão do diário: a ligação de `69b2887` com a migração para a AWS passou a ser "possível"; as justificativas de D2, D3 e D4 foram reescritas; o bug do fuso entrou como consequência negativa de 011; entraram evidências de código para duas relações (`850b301`) e para o `tenantId` do job (`827b1b7`); e as datas de 001 e 010 mudaram para 2019-04-01 e 2022-05-03, por decisão da sessão principal. O script de conferência foi rodado de novo no arquivo final.

5. ADRs (issue nº 3), na branch `issue-3-adrs`:
   - um subagente, seguindo a skill `ponytail`, leu o enunciado inteiro e o mapeamento, e releu todos os rastros com `cat -n` (as duas atas, o e-mail, os dois canais do Slack, `docs/ARQUITETURA.md`, o postmortem e `contexto/LEIA-ME.md`); conferiu data e assunto de cada commit com `git log -1 --date=short` e abriu com `git show` os commits usados como fato (`827b1b7`, `4e96d46`, `16d93d2`, `9356b12`, `850b301`, `23ac85a`, `ecca671`, entre outros);
   - escreveu as 12 ADRs do mapeamento, uma por arquivo, com a mesma forma em todas: metadados em lista (status, data, âncora da data, relações com link), contexto, opções consideradas, decisão, consequências positivas e negativas e evidências. Conjunto, números, títulos, datas, status e relações são os da tabela-resumo do mapeamento;
   - regra de escrita: toda citação entre aspas vem colada depois da referência `caminho:linha` de onde saiu; onde a fonte não responde, entra `Needs Input` com o que falta saber e quem poderia responder;
   - antes do commit, um script descartável (fora do repositório) conferiu os 12 arquivos: nomes e numeração, ordem das datas, status, seções, 65 hashes com `git cat-file -e`, 66 trios de hash, data e assunto contra o `git log`, 301 caminhos contra `git log main -- <caminho>`, 226 referências `caminho:linha`, 154 citações contra a linha citada, a data de cada ADR contra as datas dos commits e rastros citados nela, 17 links de relação com reciprocidade, e o `git diff --stat` contra o base fora das pastas permitidas (vazio). O script foi testado com erros plantados (citação alterada, data de commit trocada, caminho inexistente, relação sem a recíproca) e acusou todos. Os erros pegos nesta etapa estão na seção de erros (itens 8 a 10).
   - um segundo subagente, independente, revisou o commit `60a0bcf`. Segundo o relatório da revisão, ele rodou a própria conferência mecânica e leu cada linha de contexto, opções, decisão e consequências contra os rastros; os números do relatório são 65 hashes, 355 referências `caminho:linha`, 154 citações, 17 links de relação e cerca de 40 fatos de código ou de commit conferidos com `git show`. Não achou hash, caminho, data nem citação inventados; apontou uma prova que faltava, um commit errado, interpretações escritas como fato e palpites dentro de `Needs Input`;
   - o primeiro subagente conferiu cada apontamento contra as fontes (`git show 8aad430`, `sed -n` nas linhas dos rastros, `ls docker`) antes de escrever; todos se confirmaram e foram aplicados em um commit novo, o mesmo que traz esta versão do diário. Também saíram das ADRs os textos com cara de caminho que não são do repositório (nome de pacote, imagem do compose, rotas da API dentro de citações). O script foi rodado de novo nos arquivos finais: 65 hashes, 66 trios de hash, data e assunto, 305 caminhos, 229 referências `caminho:linha`, 154 citações, 17 links, sem erro; o marcador `Needs Input` aparece 25 vezes. Os erros pegos pela revisão estão na seção de erros (itens 11 a 13).

Próximas etapas: a registrar quando acontecerem.

## Prompts usados

Prompts escritos pelo autor, copiados como foram digitados.

Para copiar o enunciado e dividir o trabalho em issues:

```
Copie o enunciado para um arquivo. Habilite issues no repositório e crie issues para dividir as etapas do desafio
```

Para implementar a issue nº 1 com um subagente, revisar com outro e aplicar as correções:

```
Ask a subagent to implement the first issue with /ponytail then another sub agent to make the reveiw with /ponytail-review  ask the first sub agent to make the fixes then create a PR
```
Para fazer o merge do PR da issue nº 1 e implementar a issue nº 2 do mesmo jeito (um subagente implementa, outro revisa, o primeiro corrige):

```
faça o merge do PR, e faça o próximo issue da mesma forma
```

Para fazer o merge do PR da issue nº 2 e implementar a issue nº 3 (as ADRs) do mesmo jeito:

```
faça o merge do PR e faça o próximo issue
```

## Erros da IA que foram pegos

### 1. Números de linha tirados de uma listagem filtrada (2026-12-14, subagente de implementação)

- **O que aconteceu:** para ler o código mais rápido, a IA listou os arquivos de `app/` sem comentários e sem linhas em branco, renumerando as linhas. Nessa listagem, o cast `'notas_clinicas' => 'encrypted'` de `app/Models/Agendamento.php` aparecia na linha 40 e a agenda do comando em `app/Console/Kernel.php` na linha 9.
- **Evidência que denunciou:** `grep -n` nos arquivos originais mostra o cast na linha 52 e o `schedule->command(...)` na linha 15.
- **Correção:** toda referência `caminho:linha` de código em `notas-fontes.md` foi tirada de `grep -n` ou `cat -n` sobre o arquivo original, não da listagem filtrada.

### 2. "O repositório não tem arquivo de infraestrutura de produção" (2026-12-14, subagente de implementação; pego pelo subagente de revisão)

- **O que aconteceu:** a primeira versão de `notas-fontes.md` (commit `4f40847`) afirmava, em dois lugares, que "o repositório" não tinha arquivo de infraestrutura de produção. A IA tinha olhado só o HEAD e generalizou para o repositório inteiro, que inclui o histórico.
- **Evidência que denunciou:** o commit `cad4e26` (2021-06-08, "chore: remove script de deploy da vps") apaga `scripts/deploy.sh`, `scripts/crontab` e `scripts/supervisor/horalis-worker.conf`. Os dois primeiros foram criados em `48fa4b5` e o terceiro em `e4cf1d5`.
- **Correção:** as duas frases passaram a dizer "o HEAD não tem", com os três caminhos e os commits citados. A mesma revisão levou a registrar o README da aplicação, que também só existe no histórico (`git show c6caa5f:README.md`).

### 3. Citação "literal" copiada de outra nota, não da fonte (2026-12-14, subagente do mapeamento)

- **O que aconteceu:** o mapeamento citava `docs/ARQUITETURA.md:63` como "uma única VPS", entre aspas. A IA copiou o trecho de `notas-fontes.md`, que trazia a mesma citação desde a etapa anterior, em vez de ir ao arquivo.
- **Evidência que denunciou:** a conferência das aspas contra a linha citada. `sed -n 63p docs/ARQUITETURA.md` mostra "Produção roda numa única VPS".
- **Correção:** a citação virou "numa única VPS" em `mapeamento-decisoes.md` e em `notas-fontes.md`.

### 4. Números de linha estimados em vez de lidos (2026-12-14, subagente do mapeamento)

- **O que aconteceu:** quatro referências saíram com a linha errada: `.env.example:20` para `QUEUE_CONNECTION` (deduzida do intervalo `:19-22` das notas) e três linhas de `docs/adrs/ENUNCIADO.md` contadas a olho numa saída de `sed -n 108,146p` (114, 118 e 126). É o mesmo tipo de erro do item 1.
- **Evidência que denunciou:** o script de conferência acusou linha vazia nas três referências do enunciado; `grep -n` mostra `QUEUE_CONNECTION` na linha 21 e os três critérios nas linhas 115, 119 e 127.
- **Correção:** as quatro referências foram trocadas pelos números do `grep -n`, e as citações foram conferidas de novo contra as linhas certas.

### 5. Primeira versão escrita sem os critérios de aceite (2026-12-14, subagente do mapeamento)

- **O que aconteceu:** a primeira leitura do enunciado veio cortada pela ferramenta (a saída passou do limite e o miolo foi omitido), e a IA escreveu a primeira versão do mapeamento sem ter lido a seção "Critérios de aceite". Duas dúvidas saíram sem o que os critérios já respondem: a ordem entre ADRs do mesmo dia e o risco de registrar a prova de conceito do Meilisearch como ADR com status Rejected.
- **Evidência que denunciou:** ao procurar a linha da regra dos 3 Es com `grep -n`, apareceu um trecho na linha 141 que a IA não tinha visto. `docs/adrs/ENUNCIADO.md:115` diz que decisões do mesmo dia podem vir em qualquer ordem, e `docs/adrs/ENUNCIADO.md:127` veta ADR "em nenhum status" para o que não é matéria de ADR.
- **Correção:** a seção foi lida inteira e as dúvidas 1, 6, 7 e 12 do mapeamento passaram a citar os critérios.

### 6. Commit ligado à migração para a AWS sem fonte que faça a ligação (2026-12-14, subagente do mapeamento; pego pelo subagente de revisão)

- **O que aconteceu:** o mapeamento (commit `33628dc`) usava `69b2887` como "primeiro sinal no histórico" da migração para a AWS, abria a janela da decisão nele e o listava como commit que a implementa. A IA ligou os dois porque as datas são próximas e a mensagem fala em load balancer.
- **Evidência que denunciou:** o diff e a mensagem do commit. `git show 69b2887` só muda `$proxies` em `app/Http/Middleware/TrustProxies.php` e `LOG_CHANNEL` no `.env.example`; a mensagem é "chore: configuração para rodar atrás do load balancer", sem citar AWS, e nenhum rastro liga o commit à migração.
- **Correção:** `69b2887` passou a "possivelmente ligado, sem fonte que faça a ligação", como já estavam `d93c79b` e `3f8c39d`. O commit firme da decisão é `cad4e26` (remove os scripts da VPS) e a janela começa no rastro de 2021-06-07.

### 7. Justificativa dos 3 Es incoerente entre um descartado e uma ADR (2026-12-14, subagente do mapeamento; pego pelo subagente de revisão)

- **O que aconteceu:** o PostgreSQL (D3) foi descartado com o argumento de que "a ADR seria só Needs Input", enquanto a migração para a AWS (007) foi mantida como ADR mesmo com o porquê e as alternativas inteiros em Needs Input. O mesmo argumento valia para descartar um e não o outro.
- **Evidência que denunciou:** a comparação das duas entradas do próprio mapeamento, e a linha da ata: `contexto/atas/2019-04-02-kickoff-tecnico.md:47` registra o banco como coisa que "o Rafael já deixou configurado", não como escolha feita na reunião.
- **Correção:** a justificativa de D3 passou a ser a falta de registro de que houve uma escolha, não a falta do porquê; D2 (VPS) e D4 (disco local e sessão em arquivo) foram revistos pelo mesmo critério. Em D4, "padrões do framework" valia para a sessão mas não para os anexos: `33e9bfb` criou um disco `anexos` próprio.

### 8. Detalhe do mapeamento desmentido pelo código: de onde vieram os métodos da interface (2026-12-14, pego pelo subagente das ADRs)

- **O que aconteceu:** o mapeamento dizia que a interface `CanalLembrete` foi descrita com um método e hoje tem três "por causa de 012". A IA do mapeamento comparou a mensagem do Slack com o HEAD e atribuiu a diferença inteira à decisão de 2023, sem abrir o arquivo como ele nasceu.
- **Evidência que denunciou:** `git show 850b301:app/Lembretes/CanalLembrete.php` mostra a interface de 2020 já com dois métodos, `nome` e `enviar`; `git show 16d93d2 -- app/Lembretes/CanalLembrete.php` acrescenta só `aceita`.
- **Correção:** a ADR-004 registra o fato conferido (dois métodos em `850b301`, o terceiro em `16d93d2`). O mapeamento não foi alterado no commit das ADRs (`60a0bcf`), só relatado à sessão principal; a entrada 004 dele foi corrigida no commit seguinte, o das correções da revisão.

### 9. Consequência com causa inventada (2026-12-14, subagente das ADRs)

- **O que aconteceu:** o primeiro rascunho da ADR-005 trazia, como consequência negativa, que a API caiu junto com o painel no incidente de 2022 "por estar no mesmo monólito". O fato (erro 500 no app) está no postmortem; a causa foi a IA que ligou.
- **Evidência que denunciou:** a releitura do rascunho contra a fonte. `docs/postmortems/2022-04-12-deploy-travado.md:13` atribui o erro aos schemas ainda sem a coluna nova, não ao fato de a API morar no monólito; nenhuma fonte faz essa ligação.
- **Correção:** o item saiu da ADR-005 e a seção ficou com `Needs Input`.

### 10. Risco de hoje escrito como exemplo dentro de um Needs Input (2026-12-14, subagente das ADRs)

- **O que aconteceu:** três marcações de `Needs Input` do rascunho traziam um palpite junto: na ADR-006, "a consulta ao banco a cada requisição autenticada" como custo possível do Sanctum; na ADR-009, o efeito de uma falha do Redis sobre o login; na ADR-012, três motivos possíveis para a exigência do aceite. Nenhum dos três vem de fonte.
- **Evidência que denunciou:** a releitura contra a restrição do enunciado (`docs/adrs/ENUNCIADO.md:98`): riscos que o autor enxerga vão para o HLD, não para a ADR. Nenhuma linha dos rastros sustenta os três trechos.
- **Correção:** os palpites foram apagados; as marcações ficaram só com o que falta saber e quem poderia responder.

### 11. Variável de configuração atribuída ao commit errado (2026-12-14, subagente das ADRs; pego pelo subagente de revisão)

- **O que aconteceu:** a ADR-004 dizia que `LEMBRETES_CANAL` foi criada em `ecca671`. A IA viu a variável no diff desse commit e não olhou o anterior.
- **Evidência que denunciou:** `git show 8aad430 -- config/lembretes.php` cria o arquivo já com `env('LEMBRETES_CANAL', 'email')`; `ecca671` só muda o padrão para `sms` e acrescenta a variável ao `.env.example`.
- **Correção:** a ADR-004 passou a citar os dois commits, cada um com o que fez.

### 12. Leitura de uma resposta escrita como fato (2026-12-14, subagente das ADRs; pego pelo subagente de revisão)

- **O que aconteceu:** na divergência da ADR-011, a IA escreveu que o que Thiago Fonseca "confirma em 2023 é que a conta caiu, não o motivo". A mensagem dele responde "sim" a uma frase que traz as duas coisas; dizer a qual das duas o "sim" se refere é interpretação. Na mesma seção, a frase "foi escrita no dia da decisão" citava só o cabeçalho da ata, que dá a data da reunião, não a da redação.
- **Evidência que denunciou:** `contexto/slack/geral.md:104` contra `contexto/slack/geral.md:103`; e `contexto/slack/arquitetura.md:146`, a mensagem de 2022-05-20 que avisa que a ata do dia já estava no Notion, e que a ADR não citava.
- **Correção:** a ADR-011 ficou só com os fatos (Thiago estava na reunião; a resposta de 2023 fala só da conta; a queda da conta é o efeito colateral que a ata atribui a ele) e ganhou a referência que prova a data da redação.

### 13. Palpites que sobraram dentro de Needs Input (2026-12-14, subagente das ADRs; pego pelo subagente de revisão)

- **O que aconteceu:** o item 10 dizia que os palpites tinham sido apagados, mas a limpeza cobriu só três trechos. Ficaram alternativas que ninguém levantou nas fontes: "ampliar a VPS" na ADR-007, "um volume compartilhado" na ADR-008, "guardar a sessão no banco ou prender o usuário a uma instância" na ADR-009, e a DPO como alguém que poderia responder sobre o aceite na ADR-012.
- **Evidência que denunciou:** nenhuma linha dos rastros cita essas opções; a busca por elas em `contexto/` e `docs/` não volta nada.
- **Correção:** as quatro marcações ficaram na forma "nenhuma fonte registra outra opção; falta saber se alguma foi avaliada", com quem poderia responder. Depois da correção, uma busca por "por exemplo" e "como" nas ADRs foi lida linha a linha.
