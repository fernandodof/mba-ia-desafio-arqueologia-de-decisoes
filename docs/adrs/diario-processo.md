# Diário de processo

Anotações de trabalho que vão alimentar o README final. Só entra aqui o que aconteceu de fato; seções vazias ficam vazias até haver o que registrar.

## Ferramentas de IA e papel de cada uma

| Ferramenta | Papel até aqui |
|---|---|
| Claude Code | Leitura das fontes (rastros, código no HEAD, metadados do git), redação de `docs/adrs/notas-fontes.md` e deste diário, conferência de caminhos e hashes pelo terminal |

Ferramentas de apoio e situação em 2026-12-14:

- **Java / PlantUML:** `java -version` responde "Unable to locate a Java Runtime". Sem Java, o `plantuml.jar` não foi baixado e o `-checkonly` não foi testado. Pendente: instalar um Java e baixar o jar das releases oficiais do PlantUML para fora do repositório.
- **Plugins do professor:** não instalados. A instalação é um comando interativo do Claude Code (`/plugin install <plugin>@fullcycle-claude-marketplace`) que só o usuário roda. Pendente, junto com a avaliação do que aproveitar.
- **`docker compose up`:** não executado (passo opcional). O mapa do HEAD em `notas-fontes.md` vem só da leitura dos arquivos.

## Ordem do trabalho

1. Enunciado copiado para `docs/adrs/ENUNCIADO.md` (commit `bc63788`).
2. Trabalho dividido em issues no GitHub, da nº 1 (preparação) à nº 9 (verificação final e entrega).
3. Preparação (issue nº 1), na branch `issue-1-preparacao`:
   - clone conferido como completo e hash do último commit do base anotado (`683762ff17c93179b597bb06c703a80d82d82d06`);
   - leitura de `contexto/LEIA-ME.md` primeiro, depois atas, e-mail e os dois canais do Slack, `docs/ARQUITETURA.md` e o postmortem;
   - leitura do código no HEAD (`app/`, `routes/`, `config/`, `database/migrations/`, `docker-compose.yml`, `docker/`);
   - resultado em `docs/adrs/notas-fontes.md`: inventário dos rastros, divergências entre fontes e mapa factual do HEAD.

Próximas etapas: a registrar quando acontecerem.

## Prompts usados

_Nenhum registrado ainda._

## Erros da IA que foram pegos

### 1. Números de linha tirados de uma listagem filtrada (2026-12-14, Claude Code)

- **O que aconteceu:** para ler o código mais rápido, a IA listou os arquivos de `app/` sem comentários e sem linhas em branco, renumerando as linhas. Nessa listagem, o cast `'notas_clinicas' => 'encrypted'` de `app/Models/Agendamento.php` aparecia na linha 40 e a agenda do comando em `app/Console/Kernel.php` na linha 9.
- **Evidência que denunciou:** `grep -n` nos arquivos originais mostra o cast na linha 52 e o `schedule->command(...)` na linha 15.
- **Correção:** toda referência `caminho:linha` de código em `notas-fontes.md` foi tirada de `grep -n` ou `cat -n` sobre o arquivo original, não da listagem filtrada.
