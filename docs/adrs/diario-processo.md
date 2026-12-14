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

## Erros da IA que foram pegos

### 1. Números de linha tirados de uma listagem filtrada (2026-12-14, subagente de implementação)

- **O que aconteceu:** para ler o código mais rápido, a IA listou os arquivos de `app/` sem comentários e sem linhas em branco, renumerando as linhas. Nessa listagem, o cast `'notas_clinicas' => 'encrypted'` de `app/Models/Agendamento.php` aparecia na linha 40 e a agenda do comando em `app/Console/Kernel.php` na linha 9.
- **Evidência que denunciou:** `grep -n` nos arquivos originais mostra o cast na linha 52 e o `schedule->command(...)` na linha 15.
- **Correção:** toda referência `caminho:linha` de código em `notas-fontes.md` foi tirada de `grep -n` ou `cat -n` sobre o arquivo original, não da listagem filtrada.

### 2. "O repositório não tem arquivo de infraestrutura de produção" (2026-12-14, subagente de implementação; pego pelo subagente de revisão)

- **O que aconteceu:** a primeira versão de `notas-fontes.md` (commit `4f40847`) afirmava, em dois lugares, que "o repositório" não tinha arquivo de infraestrutura de produção. A IA tinha olhado só o HEAD e generalizou para o repositório inteiro, que inclui o histórico.
- **Evidência que denunciou:** o commit `cad4e26` (2021-06-08, "chore: remove script de deploy da vps") apaga `scripts/deploy.sh`, `scripts/crontab` e `scripts/supervisor/horalis-worker.conf`. Os dois primeiros foram criados em `48fa4b5` e o terceiro em `e4cf1d5`.
- **Correção:** as duas frases passaram a dizer "o HEAD não tem", com os três caminhos e os commits citados. A mesma revisão levou a registrar o README da aplicação, que também só existe no histórico (`git show c6caa5f:README.md`).
