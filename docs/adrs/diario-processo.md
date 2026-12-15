# Diário de processo

Anotações de trabalho que vão alimentar o README final. Só entra aqui o que aconteceu de fato; seções vazias ficam vazias até haver o que registrar.

## Ferramentas de IA e papel de cada uma

| Ferramenta | Papel até aqui |
|---|---|
| Claude Code (sessão principal) | Recebe os prompts do autor, copia o enunciado, cria as issues e coordena os subagentes |
| Claude Code, subagente de implementação, seguindo a skill `ponytail` | Leitura das fontes (rastros, código no HEAD, metadados do git), redação de `docs/adrs/notas-fontes.md` e deste diário, conferência de caminhos e hashes pelo terminal, correções pedidas pela revisão |
| Claude Code, subagente de revisão independente, seguindo a skill `ponytail-review` | Revisão do commit `4f40847` contra os arquivos e o histórico |
| Claude Code, subagente de validação (issue nº 4), seguindo a skill `ponytail` | Conferência das 12 ADRs contra as fontes por quem não as escreveu, e o script `docs/adrs/verifica-adrs.py` |
| Claude Code, subagente do HLD (issue nº 6), seguindo a skill `ponytail` | Leitura do código no HEAD, redação de `docs/HLD.md` e as conferências do HLD em `docs/adrs/verifica-adrs.py` |
| Claude Code, subagente do índice (issue nº 5), seguindo a skill `ponytail` | Redação de `docs/adrs/README.md` a partir dos metadados das ADRs e do mapeamento, e as conferências do índice em `docs/adrs/verifica-adrs.py` |
| Claude Code, subagente do C4 (issue nº 7), seguindo a skill `ponytail` | Releitura do código que os diagramas afirmam, redação dos três arquivos de `docs/c4/` sem o gerador do professor, e as conferências do C4 em `docs/adrs/verifica-adrs.py` |
| Claude Code, subagente do README (issue nº 8), seguindo a skill `ponytail` | Leitura deste diário, do histórico e das issues e PRs, redação do `README.md` da raiz e as conferências dele em `docs/adrs/verifica-adrs.py` |

Ferramentas de apoio e situação em 2026-12-14:

- **Java:** OpenJDK 27.0.1.1, instalado pelo Homebrew. É keg-only, então o binário fica em `/opt/homebrew/opt/openjdk/bin/java`; esse diretório foi adicionado ao PATH no `~/.zshrc`.
- **PlantUML:** versão 1.2026.10, baixada das releases oficiais do PlantUML no GitHub para `~/.local/share/plantuml/plantuml.jar`, fora do repositório. O SHA-256 do arquivo baixado (`e9bc9e6b2eb715e8c0c929f3dcb5fc1923be13f37599b09c293c66d354e88686`) é o mesmo que a página da release informa. Comandos usados:

  ```
  curl -fsSL -o ~/.local/share/plantuml/plantuml.jar https://github.com/plantuml/plantuml/releases/download/v1.2026.10/plantuml.jar
  /opt/homebrew/opt/openjdk/bin/java -jar ~/.local/share/plantuml/plantuml.jar -version
  /opt/homebrew/opt/openjdk/bin/java -jar ~/.local/share/plantuml/plantuml.jar -checkonly "<pasta>/*.puml"
  ```

  O `-version` responde `PlantUML version 1.2026.10`. O `-checkonly` foi testado fora do repositório com um arquivo C4 mínimo usando `!include <C4/C4_Context>` e terminou com código 0; com um arquivo propositalmente inválido terminou com código 200 e a mensagem "Some diagram description contains errors".
- **Plugins do professor:** não instalados. A instalação é um comando interativo do Claude Code (`/plugin install <plugin>@fullcycle-claude-marketplace`) que só o usuário roda. Ficou pendente, junto com a avaliação do que aproveitar, até 2026-12-15, quando o autor decidiu não instalar (ver a etapa 11).
- **`docker compose up`:** não executado até a etapa do HLD; o mapa do HEAD em `notas-fontes.md` vem só da leitura dos arquivos. Em 2026-12-15, a pedido do autor, os contêineres foram levantados como o enunciado descreve (`cp .env.example .env` e `docker compose up -d --build`); o `.env` é ignorado pelo git.
- **PHP:** em 2026-12-15 o PHP 8.2.36 foi instalado na máquina pelo Homebrew (keg-only, em `/opt/homebrew/opt/php@8.2/bin/php`). Os testes, porém, rodaram dentro do contêiner `app` (PHP 8.2.34), com `docker compose exec app php artisan test`, que é como o README antigo da aplicação documenta: o compose não publica a porta do Postgres para a máquina, e o arquivo do compose não pode ser alterado.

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

6. Validação (issue nº 4), na branch `issue-4-validacao`:
   - um subagente novo, que não escreveu as ADRs, seguindo a skill `ponytail`, leu o enunciado inteiro, as 12 ADRs e todos os rastros com número de linha, e o diff do commit `c387feb` (as correções da revisão anterior, que ninguém tinha reconferido);
   - conferência mecânica: escreveu um script próprio, `docs/adrs/verifica-adrs.py` (python3 sem dependências, roda da raiz, sai com código 1 se algo falhar), e comparou o resultado com o dos scripts descartáveis das etapas anteriores. Ele confere nomes e numeração, ordem das datas, status, seções, grafia de `Needs Input`, relações (termos do curso, link que resolve, reciprocidade, status Superseded), hashes com `git cat-file -e`, data e assunto escritos ao lado de cada hash, caminhos com `git log main --oneline -- <caminho>` (extraídos do texto inteiro, dentro ou fora de crases e de aspas), cada `arquivo:linha`, a data escrita ao lado de uma referência, a data da ADR contra as datas dos commits e rastros citados nela, e cada citação entre aspas contra a linha citada. Resultado nas 12 ADRs no fim da etapa, já com as correções da revisão descrita abaixo: 66 hashes, 26 datas e assuntos de commit, 116 caminhos, 364 referências `arquivo:linha`, 24 datas ao lado de referência, 157 citações e 17 relações, sem falha (no primeiro commit da etapa, `300ec22`, o script contava 64 hashes; ver o item 18);
   - prova de que o script discrimina: numa cópia das ADRs fora do repositório foram plantados 14 erros (hash inexistente, caminho inventado dentro e fora de crases, data sem âncora, citação alterada, linha trocada, relação sem recíproca, termo de relação fora do curso, status trocado, seção renomeada, grafia de `Needs Input`, data de commit errada, data de mensagem errada e arquivo fora da numeração); o script acusou os 14 e saiu com código 1;
   - conferência que o script não faz: cada afirmação sobre o que um commit fez foi comparada com o commit (34 commits com `git show --name-status`, e o diff aberto onde a ADR afirma o conteúdo), e cada motivo, alternativa e consequência das 12 ADRs foi lido contra a linha citada e as vizinhas. As 12 ADRs foram lidas inteiras, não por amostra;
   - resultado: nenhum hash, caminho, linha, data ou citação errado; um fato impreciso na ADR-002, sete frases com leitura que a fonte não faz e um rótulo que faltava na ADR-001, corrigidos (itens 14 a 16 abaixo). Conjunto, números, títulos, datas, status e relações não foram alterados;
   - os 3 Es: nenhuma das 12 registra um caso que o mapeamento descartou (formatador, teste de busca revertido, troca de versão do framework, ajuste de timeout, correção de fuso). A ADR-009 é a mais fraca no critério estrutural (a troca foi uma linha de configuração, `contexto/slack/arquitetura.md:126`) e ficou relatada à sessão principal como dúvida, sem alteração.
   - um segundo subagente, independente, revisou o commit `300ec22`. Segundo o relatório da revisão, ele leu o script como código e plantou os próprios erros, conferiu as nove edições das ADRs contra as fontes e leu inteiras seis ADRs que a etapa não tinha tocado (003, 005, 008, 009, 010 e 012). As nove edições se confirmaram; o script tinha furos, dois deles capazes de esconder um hash ou um caminho inventado, e a correção do item 14 tinha ficado em um lugar só;
   - o subagente de validação conferiu cada apontamento antes de aplicar (todos se confirmaram) e corrigiu em um commit novo, o mesmo que traz esta versão do diário. No script: todo hexadecimal entre crases é hash; o hash precisa ser de commit (`^{commit}`); o caminho é perguntado ao git (`git ls-tree HEAD`), nunca ao disco; a data da ADR é comparada só com o que a linha "Âncora da data" cita; as datas escritas como `(referência, data)` e `hash, de data` passaram a ser conferidas; sem a branch local `main` o script para com uma mensagem clara; e a documentação lista as formas que ele não enxerga. Nas ADRs: os dois commits da remoção do schema por clínica na ADR-011 e na última linha da ADR-002; o item sobre Thiago Fonseca na divergência da ADR-011 reescrito só com fatos; o rótulo de fato posterior no incidente de 2024 da ADR-003; e "têm ligação com" no lugar de "fazem parte de" no `Needs Input` da ADR-007, porque dois dos três commits são posteriores ao fim da migração (`contexto/slack/arquitetura.md:105`);
   - o teste com erros plantados foi refeito com os casos da revisão: hash só de dígitos que não existe, caminho com a caixa trocada, arquivo que existe no disco sem estar no git, hash de árvore no lugar de commit, data da ADR trocada por uma que aparece numa linha citada fora da âncora, data errada nas formas `(referência, data)` e `hash, de data`, e um clone sem a branch `main`. Todos foram acusados; no repositório o script termina com código 0.

7. Índice (issue nº 5), na branch `issue-5-indice`:
   - um subagente, seguindo a skill `ponytail`, leu o enunciado inteiro, a issue, os metadados das 12 ADRs, o mapeamento e o script de validação;
   - linha do tempo e diagrama: as 12 linhas da tabela, os 12 nós e as 11 setas do diagrama Mermaid foram geradas por um comando que lê o título e os metadados de cada ADR, não copiadas do mapeamento. Cada par de ADRs com relação tem uma seta, no sentido do termo direto (supersedes, amends, depends on); relates to é uma linha sem ponta;
   - candidatos descartados: os 22 do mapeamento (D1 a D22) entraram todos, nenhum caiu. Antes de escrever, cada hash foi conferido com `git cat-file -e` e `git log -1 --date=short`, o tamanho de cada commit com `git show --stat`, e cada linha de rastro foi relida com `sed -n`. Cada item diz em qual dos 3 Es falha, e uma tabela mostra os três lado a lado para os 22;
   - conferência: `docs/adrs/verifica-adrs.py` ganhou a conferência do índice (tabela igual ao título e aos metadados de cada ADR, em ordem; nós e setas do diagrama iguais às relações dos metadados, com termo e sentido; links que resolvem na pasta; nenhuma URL do GitHub) e passou a aplicar ao `README.md` as mesmas conferências de evidência das ADRs (hashes, data e assunto de commit, caminhos, `arquivo:linha` e citações). As conferências de evidência viraram uma função, sem mudar de conteúdo. Resultado: sem falha, código de saída 0;
   - prova de que a conferência nova discrimina: numa cópia fora do repositório foram plantados 16 erros, um por vez (seta faltando, seta sobrando, termo trocado, sentido invertido, status errado, data errada, título errado, linha da tabela faltando, nó faltando, hash inventado, data errada no segundo commit de uma linha, citação alterada, caminho inventado, linha trocada, link quebrado, URL do GitHub); todos foram acusados, e a cópia sem erro termina com código 0;
   - o bloco Mermaid foi extraído do arquivo e renderizado em SVG com `npx -y @mermaid-js/mermaid-cli` (mermaid-cli 12.2.0, mermaid 12.4.1): sem erro de sintaxe, 12 nós e 11 rótulos de seta no SVG. Isso prova que a sintaxe é válida nessa versão; o render do GitHub em si só dá para ver depois do push;
   - os erros pegos nesta etapa estão na seção de erros (itens 22 a 24).
   - um segundo subagente, independente, revisou o commit `c641e5a`. Segundo o relatório da revisão, ele extraiu por conta própria títulos, status, datas e relações das ADRs e comparou com a tabela e o diagrama (iguais); renderizou o diagrama com o mermaid-cli e olhou o PNG; conferiu as evidências dos 22 descartados (corretas); e plantou os próprios erros contra o script. Os problemas apontados estavam na aplicação dos 3 Es na tabela dos descartados e em três furos das conferências novas do script;
   - o primeiro subagente conferiu cada apontamento antes de aplicar (`git show d93c79b`, `git show 33e9bfb -- config/filesystems.php`, `sed -n` nas linhas dos rastros que citam o Sentry, as linhas de âncora das 12 ADRs); todos se confirmaram e foram aplicados em um commit novo, o mesmo que traz esta versão do diário. No índice: evidente passou a sim em D6, D13, D15, D16 e D17, que continuam fora por estrutural; D15 e D4 ganharam o motivo que o commit sustenta; D20 passou a estrutural sim e falha só em estável; D12 e D19 passaram a falhar também em estável, por serem ajustes; D1 passou a falhar também em estrutural e D14 deixou de falhar em estável; o texto diz que a leitura dos 3 Es é do autor; e três frases que diziam mais do que as ADRs mostram foram ajustadas (commit ao lado da âncora, quem poderia responder, menções ao Sentry). No script: toda linha do diagrama precisa ser um nó ou uma seta com rótulo, no estilo de linha que a legenda dá ao termo; o rótulo de cada nó é comparado com o título da ADR; e a tabela é comparada linha a linha com o que os metadados geram, de modo que linha a mais ou fora do formato falha;
   - os casos da revisão foram plantados numa cópia fora do repositório (seta sem rótulo, seta com rótulo no meio, linha de tabela a mais sem link, linha repetida com outro status, nó com título de outra ADR, seta com o estilo de outro termo), junto com seta repetida e os casos de antes; todos foram acusados, e no repositório o script termina com código 0. O bloco Mermaid não mudou nesta correção. O render do próprio GitHub ainda precisa ser conferido depois do push. Os erros pegos pela revisão estão na seção de erros (itens 25 a 27).

8. HLD (issue nº 6), na branch `issue-6-hld`:
   - um subagente, seguindo a skill `ponytail`, leu o enunciado inteiro e a issue, e depois o código no HEAD com número de linha (`cat -n`): `docker-compose.yml`, `docker/`, `composer.json`, `.env.example`, `phpunit.xml`, `routes/`, `app/` inteiro (controllers, middlewares, models, tenancy, lembretes, job, evento e listeners, anexos, criptografia, agenda, providers, comandos), os arquivos de `config/` que a aplicação usa, o método `up` das 26 migrations, os seeders e a lista de testes. As notas e as ADRs serviram de guia; cada afirmação do HLD foi tirada do arquivo, não das notas;
   - a aplicação não foi executada: não há PHP na máquina, então as rotas vêm de `routes/web.php` e `routes/api.php`, não do `php artisan route:list`. O HLD diz isso no começo e na lista de riscos;
   - resultado em `docs/HLD.md`: as dez seções pedidas, os sete serviços do compose com imagem, papel e com quem falam, os sistemas externos com o estado de cada um no `.env.example`, dois diagramas Mermaid (contêineres e fluxo dos lembretes), o schema atual derivado das migrations, as rotas e os comandos, e 19 riscos, cada um com o fato e a referência. O que se sabe da produção ficou numa subseção separada, uma linha por afirmação, com o rastro e a data; o HLD diz que o HEAD não tem deploy nem infraestrutura versionados;
   - as 11 ADRs com status Accepted estão linkadas onde a escolha é descrita; a ADR-002 não é linkada. Nenhum termo do que deixou de existir aparece no texto: a história fica nas ADRs;
   - conferência: `docs/adrs/verifica-adrs.py` ganhou as conferências do HLD (dez seções em ordem; todo texto entre crases com barra ou extensão de arquivo é caminho da árvore do HEAD, com `git ls-tree HEAD`, salvo rota, imagem do compose e pacote do `composer.json`; cada `arquivo:linha`, data ao lado de rastro, citação e hash; links e âncoras; toda ADR Accepted linkada e nenhuma outra; cada serviço e cada imagem do compose no texto, e cada serviço nos diagramas; lista de termos extintos; nenhuma URL do GitHub). A parte de `arquivo:linha`, datas e citações virou a função `referencias`, sem mudar de conteúdo: com o HLD fora, as contagens das conferências que já existiam são iguais às do script antigo; a única diferença na saída é a falha nova `hld: existe`. Resultado: 374 caminhos e 38 links do HLD conferidos, sem falha, código de saída 0;
   - prova de que as conferências novas discriminam: 24 erros plantados, um por vez, numa cópia do HLD fora do repositório (seção fora de ordem e faltando, caminho inventado, caminho que só existe no histórico, caixa trocada, linha inexistente, linha vazia, intervalo de linhas, data errada ao lado de rastro, citação alterada, hash inexistente, link quebrado, âncora quebrada, ADR vigente sem link, ADR-002 linkada, serviço fora do texto, serviço fora do diagrama, imagem fora do texto, quatro termos extintos, URL do GitHub e arquivo ausente). Na primeira rodada um passou (item 28); depois da correção, os 24 são acusados e a cópia sem erro termina com código 0;
   - os dois blocos Mermaid foram extraídos do arquivo e renderizados em SVG e PNG com `npx -y @mermaid-js/mermaid-cli` (mermaid-cli 12.2.0), sem erro de sintaxe, e os PNGs foram olhados. O render do próprio GitHub só dá para ver depois do push;
   - os erros pegos nesta etapa estão na seção de erros (itens 28 a 30). Nenhuma inconsistência entre as ADRs ou o índice e o HEAD apareceu na leitura do código.
   - a pedido do autor, a aplicação passou a rodar (ver ferramentas de apoio). A sessão principal rodou no contêiner `app`, em 2026-12-15: `php artisan test` (60 testes, 161 asserções, todos passando), `php artisan route:list` (26 rotas), `php artisan schedule:list` (uma entrada) e `curl` em `/health` (200);
   - um segundo subagente, independente, revisou o commit `61b9795`. Segundo o relatório da revisão, ele montou o próprio retrato do código antes de comparar, leu as cerca de 370 referências `caminho:linha` do HLD, refez o schema a partir das 26 migrations e plantou 36 erros contra o script. Não apontou fato errado; apontou uma contradição entre dois riscos, um incidente citado sem o desfecho, omissões, repetição e dois furos nas conferências novas do script;
   - o subagente do HLD conferiu cada apontamento antes de aplicar e todos se confirmaram; as correções estão em um commit novo, o mesmo que traz esta versão do diário. Conferido com a aplicação rodando, sem escrever no banco nem no repositório: a lista de rotas comparada linha a linha com as tabelas do HLD (as 22 batem; a rota `/` aceita qualquer método, e o HLD dizia GET); as quatro rotas que vêm de pacotes (`sanctum/csrf-cookie` e três `_ignition/*`), com a condição de cada uma lida no código do pacote dentro do contêiner e, no caso do Ignition, a lista de rotas pedida de novo com `APP_DEBUG=false` (as três continuam registradas; o que muda é o middleware do pacote); o prazo padrão de `withoutOverlapping()` no `laravel/framework` v10.50.3 (1440 minutos); duas chamadas ao login da API com `X-Forwarded-For` diferente, que descontaram do mesmo contador; e os logs do `scheduler` e do `worker` no disparo das 08:10, com uma consulta `SELECT` no Postgres: cinco jobs, cinco lembretes pelo driver `log`, cinco agendamentos marcados, nenhum job falho. Uma tentativa de ler a configuração com `php artisan tinker` falhou (o usuário do contêiner não pode gravar o histórico do tinker) e foi trocada por `php artisan config:show`;
   - no HLD: a nota de que nada tinha sido executado virou o relato do que foi e do que não foi exercitado; entraram as rotas de pacotes, a frase sobre o que nenhuma rota cria, o disco padrão `local` que ninguém usa, a aresta do Sentry para o `scheduler` e três riscos novos (limite do login atrás de balanceador, rotas de depuração, trava de 24 horas), 22 no total; os riscos de lembrete repetido e de provedores foram reescritos (itens 31 e 32); o parágrafo de testes encolheu, e fatos repetidos (limite da API, URL temporária) ficaram em uma seção só;
   - no script: o serviço do compose precisa ser um nó do primeiro bloco Mermaid, o dos contêineres, e o link para ADR é reconhecido também com `./` na frente. Os dois casos da revisão foram plantados contra o script do commit `61b9795` (passavam, código 0) e contra o novo (acusados); com eles e com um terceiro caso acrescentado nesta correção (serviço citado só em seta, sem nó), o teste tem 27 erros plantados (24 + 3), todos acusados. Os dois blocos Mermaid foram renderizados de novo com o mermaid-cli, sem erro.
   - a pedido do autor, três conferências a mais antes do merge. A sessão principal viu no navegador, em 2026-12-15, que o diagrama de `docs/adrs/README.md` (na `main`) e os dois blocos Mermaid do HLD (na branch `issue-6-hld`) renderizam no GitHub; o de contêineres sai largo, com texto pequeno, legível com o zoom. A sessão principal também exercitou as três rotas do Ignition, passando as requisições pelo kernel HTTP dentro do contêiner `app` em quatro combinações de `APP_DEBUG` e `APP_ENV`: com depuração ligada e ambiente `local`, 200, 302 e 302; nas outras três (depuração desligada em `local`, ligada em `production`, desligada em `production`), 404 nas três rotas. O ambiente `development` e a variável `IGNITION_ENABLE_RUNNABLE_SOLUTIONS` não foram exercitados; foram lidos no código do pacote. E um terceiro subagente, independente, revisou o commit `839f675`: segundo o relatório, a condição das rotas do Ignition estava errada no HLD, o risco do lembrete repetido tinha um "só" a mais, o 401 da API valia apenas com um cabeçalho, o corte anterior tinha tirado os códigos 409 e 422 do contrato da API, e dois formatos de link escapavam do script;
   - o subagente do HLD conferiu cada apontamento antes de aplicar (o código do pacote no contêiner, as linhas dos dois canais, `curl` na API com e sem o cabeçalho `Accept`: 401 e 302) e todos se confirmaram; as correções estão em um commit novo, o mesmo que traz esta versão do diário. No HLD: a condição completa das rotas do Ignition e o que foi exercitado; o risco do lembrete repetido reescrito com os três caminhos de reenvio e os valores ajustados (30, 60 e 90 segundos); a frase de risco que faltava nos itens 12 e 14; os códigos 409 e 422 de volta na tabela da API; o 401 e o 302 sem token; a linha certa do log do listener; "fora dos testes" onde se dizia que só o seed cria; e a lista do que foi e não foi exercitado atualizada. No script: a conferência das ADRs linkadas reconhece o link com qualquer caminho até o arquivo da ADR e a definição de link por referência. Os dois casos (`adrs/../adrs/` e link por referência) passavam no script do commit `839f675` (código 0) e são acusados no novo; o teste tem agora 29 erros plantados, todos acusados, e no repositório o script termina com código 0. Os blocos Mermaid não mudaram.

9. C4 (issue nº 7), na branch `issue-7-c4`:
   - um subagente, seguindo a skill `ponytail`, leu o enunciado inteiro, a issue e o HLD, e releu o código que os diagramas afirmam: `docker-compose.yml`, `docker/Dockerfile`, `docker/nginx/default.conf`, `.env.example`, `composer.json` e as versões do `composer.lock`, `routes/`, `app/Http/Kernel.php`, os middlewares, os controllers (quem chama a agenda, os anexos e o hash do CPF), `app/Tenancy/`, `app/Models/`, `app/Lembretes/`, o job, o comando, o evento e os listeners, `app/Exceptions/Handler.php` e os arquivos de `config/` dos drivers (sessão, cache, fila, discos, banco, lembretes, Sentry);
   - de onde os diagramas saíram: o gerador de C4 do professor parte de um FDD, que este repositório não tem e que está fora do escopo. O gerador não foi usado. Os três arquivos foram escritos à mão, com o HLD como mapa e o código como fonte de cada elemento e de cada seta;
   - `docs/c4/horalis-c1.puml` (contexto): duas pessoas (equipe da clínica e paciente), a Horalis e cinco sistemas externos (app do paciente, WhatsApp Cloud API, Twilio, armazenamento S3 e Sentry), com 10 relações. O app do paciente entra como sistema externo, com a descrição dizendo que está fora do repositório;
   - `docs/c4/horalis-c2.puml` (containers): os sete serviços do compose com o nome do serviço e a versão da imagem, e 19 relações, todas com protocolo ou tecnologia. Uma nota no diagrama diz que o repositório só tem o ambiente de desenvolvimento, que o serviço `s3` (S3Mock) fica ali no lugar do armazenamento S3 e que a produção descrita pelos rastros não está desenhada porque não pode ser conferida. O `s3` fica fora da fronteira da Horalis, dentro de uma fronteira com o nome do sistema externo do C1;
   - `docs/c4/horalis-c3.puml` (componentes do container `app`): 15 componentes, cada um com o caminho do código, e 33 relações. A imagem é a mesma nos containers `app`, `worker` e `scheduler`; o diagrama tem uma fronteira só e marca com cor o que é executado só no `scheduler`, só no `worker` ou à mão, e uma nota explica;
   - compilação: o comando do avaliador, `java -jar plantuml.jar -checkonly "docs/c4/*.puml"` (PlantUML 1.2026.10), foi rodado quando só o C1 existia e de novo a cada nível, sempre com código 0. Para saber se ele discrimina: uma cópia do C1 fora do repositório com um parêntese a menos e outra com um macro que não existe terminaram com código 200;
   - os três foram renderizados em PNG fora do repositório (`-tpng -o` com caminho absoluto) e olhados. Nenhuma imagem foi versionada. O C1 se lê sem zoom; o C2 e o C3 saem largos (cerca de 2650 e 2970 pixels) e pedem zoom, com todos os elementos e rótulos presentes;
   - conferência: `docs/adrs/verifica-adrs.py` ganhou as conferências do C4, que não exigem Java (um arquivo por nível com a biblioteca do nível; cada serviço do compose como container do C2 com o mesmo nome; tecnologia em toda relação do C2; pontas de toda relação declaradas; termos extintos; caminhos na árvore do HEAD; pessoas, sistemas externos e containers com o mesmo nome entre os níveis; nenhuma URL do GitHub). Resultado: sem falha, código 0;
   - prova de que as conferências novas discriminam: 24 erros plantados, um por vez, numa cópia dos três arquivos fora do repositório (relação sem tecnologia de dois jeitos, serviço removido, renomeado e marcado como externo, biblioteca errada e ausente, quatro termos extintos, caminho inventado, caminho que só existe no histórico, caixa trocada, sistema externo e pessoa renomeados no C2, sistema externo do C1 ausente no C2 e renomeado no C3, container e fronteira do C3 que não existem no C2, ponta de relação não declarada, URL do GitHub, arquivo faltando e arquivo a mais); todos foram acusados, e a cópia sem erro termina com código 0;
   - nenhuma inconsistência entre o HLD e o código apareceu nesta leitura. O erro pego nesta etapa está na seção de erros (item 38).
   - um detalhe de ambiente: no shell do subagente (não é shell de login) o `java` não estava no PATH, e a primeira chamada do `-checkonly` falhou por isso, antes de ler qualquer diagrama. As chamadas passaram a pôr `/opt/homebrew/opt/openjdk/bin` no PATH;
   - um segundo subagente, independente, revisou o commit `f6a9224`. Segundo o relatório da revisão, ele compilou os três com o comando do avaliador (código 0), renderizou e olhou as três imagens, leu no código quem chama em cada uma das 33 relações do C3, testou variações de layout e plantou os próprios erros contra o script. Não apontou correção obrigatória; avaliou a posição do `s3` (fora da fronteira da Horalis, dentro da fronteira do armazenamento S3) e recomendou manter. Apontou uma chamada que faltava no C3, um rótulo incompleto, dois caminhos que faltavam em descrições, uma melhora de layout no C2 e quatro furos nas conferências novas do script;
   - o subagente do C4 conferiu cada apontamento antes de aplicar (`grep` de quem chama `tenant()` nos controllers, de quem usa `app/Rules/Cpf.php`, a linha do `withoutOverlapping` e o código da trava no pacote, lido no contêiner `app`); todos se confirmaram, e as correções estão em um commit novo, o mesmo que traz esta versão do diário. O relatório citava `app/Http/Controllers/Controller.php` nas linhas 19 a 22; o método está nas linhas 15 a 18, e o resto do apontamento confere;
   - nos diagramas: no C2, as duas setas de entrega do lembrete ao paciente passaram a subir (`Rel_U`), e com isso o paciente e o app ficam no alto e a seta do app até o `nginx` deixa de contornar a fronteira inteira; a imagem ficou mais larga (cerca de 3010 pixels) e mais simples de ler. No C2 e no C3, a relação do agendador com o `redis` passou a citar também a trava do comando agendado. No C3 entrou a relação do painel com a tenancy (34 relações), a da API passou a dizer que também lê a clínica do contexto, e as descrições ganharam `app/Rules/Cpf.php` (painel) e `app/Providers/AppServiceProvider.php` (cadeia de canais). O layout do C3 não mudou;
   - no script: os containers do C2 têm de ser exatamente os serviços do compose, nos dois sentidos; as versões das imagens do compose têm de aparecer no C2, e todo número de versão na tecnologia de um container do C2 ou do C3 tem de ser a versão (ou o começo da versão) de uma imagem do compose ou do `docker/Dockerfile`; a tecnologia de uma relação é o segundo texto posicional ou um `$techn` nomeado, e os outros argumentos nomeados não contam; a pasta dos diagramas só pode ter os três arquivos;
   - os casos da revisão foram plantados numa cópia fora do repositório, junto com os 24 de antes: container inventado, versão errada no C2 e no C3, versão do PHP errada (8.3; a 7.2 ainda passava, ver o item 43), versão ausente, relação só com `$tags`, com dois argumentos nomeados e com `$techn` vazio, e uma imagem na pasta (33 casos ao todo, todos acusados). Três deles (container inventado, relação só com `$tags` e versão errada) foram rodados também contra o script do commit `f6a9224`, que terminava com código 0. Uma relação com `$techn` preenchido continua passando, e no repositório o script termina com código 0. O `-checkonly` do avaliador foi rodado de novo (código 0), e os três foram renderizados e olhados outra vez. Os erros pegos pela revisão estão na seção de erros (itens 39 a 41).

   - a pedido do autor, um terceiro subagente, independente, fez uma segunda revisão, do commit `b9ab750`. Segundo o relatório da revisão, ele releu os trechos alterados contra o código e contra a trava do agendador no pacote do framework (lido no contêiner), fez uma passada pelos arquivos inteiros, compilou, renderizou e comparou com as imagens anteriores, e plantou 39 erros próprios contra o script. Não apontou nada a corrigir na entrega; apontou um rótulo do C3 mais largo que o código, um arquivo listado em componentes diferentes no HLD e no C3, um ajuste opcional de layout no C2 e cinco furos nas conferências do script. O relatório também registra um efeito colateral da própria revisão: um `php artisan tinker --execute` escreveu uma linha de erro no log da aplicação dentro do contêiner, fora do repositório;
   - o subagente do C4 conferiu cada apontamento antes de aplicar (as quatro rotas autenticadas da API lidas em `app/Http/Controllers/Api/V1/`, a linha do HLD, e os casos do script rodados contra o script do commit `b9ab750`); todos se confirmaram, e as correções estão em um commit novo, o mesmo que traz esta versão do diário;
   - nos diagramas: no C3, a relação da API com a tenancy passou a dizer em quais rotas a clínica do contexto é lida (listar horários e marcar), e a descrição da tenancy diz que o middleware que define o contexto está no componente do kernel HTTP (o HLD o lista junto da tenancy; o HLD não foi alterado). No C2, a tecnologia das duas relações do `worker` com os provedores encolheu para "(Guzzle)", e a linha que sobe do Twilio deixou de atravessar o texto; a imagem foi renderizada e olhada (cerca de 2980 pixels de largura);
   - no script: arquivos ocultos da pasta não contam, o que o git rastreia na pasta tem de ser só os três arquivos, e a pasta ausente vira falha em vez de erro do Python; a versão é conferida por produto (o número logo depois de nginx, PostgreSQL, Redis, S3Mock e PHP contra a imagem do compose ou do `docker/Dockerfile`, e o do Laravel contra o `composer.lock`), com ou sem ponto, e os outros números não são lidos; a relação pode ter comentário no fim da linha, e uma seta crua do PlantUML no C2 é falha; todo macro de container do C2, externo ou não, tem de ser serviço do compose, e toda pessoa, sistema ou fronteira de sistema do C2 e do C3 tem de existir no C1; o nível no nome do arquivo é conferido com âncora. Ficou documentado no código, sem correção: a relação escrita só com argumentos nomeados é recusada, e só são conferidos os produtos da lista, na tecnologia dos containers;
   - os casos da segunda revisão foram plantados junto com os de antes: 49 erros acusados (os 33 de antes mais PHP 7.2, PHP 2.8, Redis 6, Redis 16, Postgres 15, Laravel 11, relação sem tecnologia com comentário no fim, duas setas cruas, container externo inventado, sistema inventado, fronteira renomeada, subpasta, nome de arquivo sem âncora, pasta ausente e um arquivo a mais no índice do git) e 5 casos que têm de passar e passam (a cópia sem erro, `$techn` preenchido, um `.DS_Store` na pasta, "HTTP/1.1" ao lado da versão do nginx e comentário no fim de uma relação com tecnologia). A saída do script para as ADRs, o índice e o HLD é a mesma de antes da mudança (comparada com `diff`); no repositório ele termina com código 0, e o `-checkonly` do avaliador também. Os erros pegos pela segunda revisão estão na seção de erros (itens 42 a 44).

10. README do processo (issue nº 8), na branch `issue-8-readme`:
   - um subagente, seguindo a skill `ponytail`, leu o enunciado inteiro, a issue, este diário inteiro e o script de conferência, e conferiu no terminal o que o README afirma fora do diário: a lista de PRs e de issues (`gh pr list` e `gh issue list` com `--state all`), o `git log` desde o base (18 commits sem contar os merges, todos com a linha de co-autoria) e o último risco de `docs/HLD.md`;
   - o `README.md` da raiz, que era o enunciado, foi substituído por: onde está cada parte da entrega e a ordem de leitura, as ferramentas e os papéis, a ordem do trabalho com issue, PR e resultado de cada etapa, os prompts, seis erros da IA com evidência, quem pegou e correção, como conferir e os limites. Tudo o que ele diz do processo saiu deste diário, do git ou do GitHub;
   - prompts: seis dos prompts do autor, copiados da seção de prompts deste diário, e três trechos dos briefs que a sessão principal escreveu para os subagentes (implementação e revisão das ADRs, revisão do mapeamento). Os trechos de brief chegaram ao subagente em arquivos da sessão principal, fora do repositório, e foram inseridos por um comando que copia o arquivo, não redigitados; o README diz que não foram digitados pelo autor. No primeiro commit da etapa (`7e16632`) este diário não os guardava; depois da revisão eles estão na seção de briefs, abaixo dos prompts;
   - erros escolhidos entre os deste diário: itens 9, 10 e 13, 12 e 15, 11, 18, e 34 e 37. Antes de escrever, cada referência foi conferida de novo: `sed -n` nas linhas dos rastros, `git cat-file -e` com `^{commit}` e `git log -1` nos hashes, `git show 8aad430 -- config/lembretes.php`, e o estado atual das ADR-004, ADR-005 e ADR-011. A conta de quem pegou cada erro saiu de um `grep` nos títulos da seção de erros;
   - conferência: `docs/adrs/verifica-adrs.py` ganhou as conferências do README da raiz (não é o enunciado nem traz o título dele; a seção do mapa cita entre crases `docs/adrs/`, `docs/HLD.md`, `docs/c4/` e os três `.puml`; pelo menos dois blocos de código na parte dos prompts do autor, cada um igual a um bloco da seção de prompts deste diário; o total de erros escrito é o deste diário, e pelo menos dois vêm com evidência e correção; links relativos que resolvem no git, com âncora; texto entre crases com barra ou extensão é caminho da árvore do HEAD; hashes, `arquivo:linha` e citações como nos outros documentos; nenhuma URL do GitHub). A conferência de caminhos do HLD e a extração de hashes viraram funções, sem mudar de conteúdo: antes de o README ser trocado, a saída das conferências que já existiam era a mesma do script antigo, comparada com `diff` (muda só a posição de uma linha da contagem). No commit `7e16632` os trechos de brief não eram conferidos pelo script, porque não estavam no repositório; foram comparados com os arquivos recebidos por igualdade de texto. Resultado: sem falha, código de saída 0;
   - prova de que as conferências novas discriminam: com o enunciado ainda no lugar do README o script falhava; e, numa cópia do README fora do repositório, 29 erros plantados, um por vez (enunciado no lugar, título do enunciado colado, prompt com o erro de digitação corrigido, prompt com o espaço duplo normalizado, prompt inventado, seção de prompts renomeada, um prompt só, link quebrado, âncora quebrada em outro arquivo e no próprio, link com a caixa trocada, link externo, caminho inventado, caminho só do histórico, caminho com a caixa trocada, hash só de dígitos inexistente, hash inexistente dentro de um comando, hash de árvore, linha trocada, citação alterada, linha inexistente, aspas sem referência, URL do GitHub, mapa sem um `.puml`, sem o HLD e sem a pasta das ADRs, total de erros errado, erros sem evidência e arquivo ausente), todos acusados, e 2 casos que têm de passar e passam (a cópia sem erro e um bloco de código com linguagem fora dos prompts). Um erro a mais na cópia deste diário também é acusado, porque o total do README deixa de bater;
   - o que o README não tem porque este diário não tem: nenhum registro de erro pego pelo autor lendo o texto por conta própria (os erros foram pegos pelos subagentes, pelos scripts e pela sessão principal, no ciclo e nas conferências que o autor pediu), e, no commit `7e16632`, nenhum registro do texto dos briefs. Essa versão do README dizia que o diário não guardava os briefs e dizia quem pegou cada erro, item a item; não dizia com todas as letras que nenhum erro foi pego pelo autor (ver o item 48);
   - os erros pegos nesta etapa estão na seção de erros (itens 45 e 46). O `README.md` da raiz e os documentos da entrega não foram comparados entre si além do que o script confere.
   - um segundo subagente, independente, revisou o commit `7e16632`. Segundo o relatório da revisão, ele leu o README frase a frase contra este diário, o git e o GitHub, comparou os prompts do autor com os deste diário, rodou os três comandos da seção de conferência (os 60 testes passaram de novo) e plantou os próprios erros contra o script. Não achou fato inventado, e os prompts e os seis erros conferem; apontou frases que davam ao autor mais do que o registro mostra, uma admissão que faltava, trechos de brief que não dava para conferir pelo repositório, e conferências novas do script que passavam onde pareciam cobrir;
   - o subagente do README conferiu cada apontamento antes de aplicar (a seção de prompts e as etapas 5 a 9 deste diário, `git show` nos commits `c387feb`, `300ec22`, `196e223` e `f87450b`, e a busca das alternativas nos rastros); todos se confirmaram, e as correções estão em um commit novo, o mesmo que traz esta versão do diário;
   - no README: a frase que diz que nenhum erro foi pego pelo autor lendo o texto, e o que o autor fez; as conferências a mais do HLD contadas como aconteceram (o autor perguntou o que faltava testar, a sessão listou três conferências e o autor mandou fazer as três), com o prompt `sim, faça os três`; os diagramas escritos pelo subagente do C4, não "à mão"; a leitura dos 3 Es escrita pela IA no mapeamento; os erros plantados "da etapa das ADRs em diante"; o commit de cada correção nos seis erros; a busca do erro 2 feita nos rastros (hoje a busca em `docs/` acha este diário e as ADRs); o que os comandos de conferência exigem antes; a conferência do render no GitHub; e dois limites a mais (as 12 dúvidas do mapeamento sem resposta registrada do autor, e os números das revisões, que ninguém repetiu);
   - neste diário: a seção de briefs, o prompt que começou a issue nº 8, e as linhas do índice e do C4 na tabela de ferramentas, que faltavam;
   - no script: os títulos do README são comparados com uma lista fixa; o mapa precisa de uma linha de tabela por parte da entrega, incluído o índice, e da lista numerada da ordem de leitura; cada bloco das duas subseções de prompts tem de estar igual na seção correspondente deste diário, e bloco de código sem linguagem fora delas é falha; todo total de erros escrito tem de ser o deste diário, e a linha da conta de quem pegou tem de somar o total; e o link com âncora para uma pasta vira falha em vez de erro do Python;
   - os casos da revisão foram plantados junto com os de antes, numa cópia fora do repositório; o resultado está no fim desta etapa. Os erros pegos pela revisão estão na seção de erros (itens 47 a 49).
   - resultado do teste com erros plantados, um por vez, numa cópia do README: 42 erros acusados (os 29 de antes e 13 novos: prompt inventado numa subseção nova depois dos briefs, em outra seção e antes das subseções; título dos briefs trocado; seção de erros renomeada; total diferente em um lugar só; conta de quem pegou alterada; mapa sem a linha do índice; lista da ordem de leitura apagada; seção de ferramentas apagada; link com âncora para uma pasta; brief alterado e brief inventado) e os 2 casos que têm de passar. Contra o script do commit `7e16632`, 11 dos 13 novos terminavam com código 0, um derrubava o script (`IsADirectoryError`) e um já era acusado (o prompt antes das subseções). A saída do script para as ADRs, o índice, o HLD e o C4 é a mesma de antes da mudança (comparada com `diff`); no repositório ele termina com código 0.

11. Verificação final (issue nº 9), na branch `issue-9-verificacao-final`:
   - um subagente, seguindo a skill `ponytail`, leu o enunciado inteiro e a issue e percorreu o fluxo do avaliador e os critérios de aceite, um a um, em 2026-12-15. Nada foi conferido no checkout de trabalho: o fork foi confirmado como público (`gh repo view --json visibility`: `PUBLIC`) e clonado de novo do GitHub, sem `--depth`, numa pasta fora do repositório (`git rev-parse --is-shallow-repository`: `false`). A `main` do clone é o commit `9aafa1c`, o mesmo da `origin/main` local; é esse commit que foi verificado, antes do commit que traz esta versão do diário;
   - restrições: `git merge-base --is-ancestor 683762f main` terminou com código 0; `git diff --stat 683762f main -- . ':!docs/adrs' ':!docs/HLD.md' ':!docs/c4' ':!README.md'` não imprimiu nada; os 23 arquivos que mudaram desde o base estão todos nos quatro lugares permitidos (18 em `docs/adrs/`, 3 em `docs/c4/`, `docs/HLD.md` e `README.md`). Histórico do base: a `main` do repositório base (o pai do fork, lido com `git fetch`, sem gravar nada nele) é o próprio `683762f`, e a lista de `git rev-list` dele tem os mesmos 163 commits, com os mesmos hashes, no clone do fork e no base (a soma de verificação das duas listas é igual). A `main` do fork tem 191 commits: os 163 e 28 por cima;
   - script: `python3 docs/adrs/verifica-adrs.py` no clone terminou com código 0, com 51 linhas de saída, todas com 0 falhas, e `SEM FALHAS` no fim. Os números são da saída no commit `9aafa1c`: somando ADRs, índice, HLD e README da raiz, 128 hashes, 137 caminhos, 823 referências `arquivo:linha` e 184 citações; e 17 relações nas ADRs. Na ponta desta branch o total de hashes é 129, porque o README passou a citar `9aafa1c`;
   - conferência à mão, sem o script, com `ls`, `grep`, `sed`, `awk` e `git` no clone: 12 arquivos de ADR, todos no padrão de nome, numerados de 001 a 012 sem buraco, o número do título igual ao do arquivo, as 12 datas em ordem; 11 com status Accepted e a ADR-002 com Superseded; as seções de contexto, opções consideradas, decisão e consequências positivas e negativas nas 12; nenhuma linha de metadado fora de status, data, âncora e os seis termos de relação; nenhuma grafia de `Needs Input` diferente da exata (a ADR-002 é a única sem a marcação); os 57 hashes distintos entre crases das 12 ADRs, não só de três (66 citações contando cada ADR em separado), são commits e ancestrais da `main`; 115 pares ADR–caminho, de caminhos entre crases, voltam com `git log main --oneline -- <caminho>` não vazio; em cada ADR, um commit ou uma linha citada na âncora traz a data da ADR (os cinco commits citados em âncoras têm essa data no `git log`). Data e assunto de cada commit das ADR-002, ADR-004 e ADR-011 foram comparados com o `git log -1`, um a um (7, 6 e 11 commits), sem diferença. O par de substituição: a ADR-002 tem status Superseded e `superseded by` com link para a ADR-011, e a ADR-011 tem `supersedes` com link para a ADR-002. As 17 linhas de relação formam 11 pares, todos recíprocos;
   - índice: 12 linhas na linha do tempo, com número, data, título com link e status; o bloco Mermaid tem 12 nós e 11 setas, uma por par dos metadados e nenhuma a mais; 22 candidatos descartados, cada um com a linha dos 3 Es e com hash ou rastro citado; os links relativos resolvem no clone. HLD: as dez seções do enunciado, na ordem; links para as 11 ADRs com status Accepted e nenhum para a ADR-002; todos os alvos de link existem no clone; a busca por termos do que deixou de existir no HLD e nos três diagramas só acha o nome do arquivo da ADR-007 dentro de um link. C4: `/opt/homebrew/opt/openjdk/bin/java -jar ~/.local/share/plantuml/plantuml.jar -checkonly "docs/c4/*.puml"` (PlantUML 1.2026.10) terminou com código 0; um arquivo por nível, com `C4_Context`, `C4_Container` e `C4_Component`; os sete serviços do `docker-compose.yml` são os sete containers do C2, e as 19 relações do C2 têm tecnologia; 15 componentes no C3. README da raiz: as sete seções, com ferramentas e papéis, a ordem do trabalho, 7 prompts do autor e 3 trechos de brief em blocos de código, 6 erros com evidência e correção, e o mapa da entrega com a ordem de leitura;
   - o que este subagente não tem como conferir: os critérios que dependem da lista interna do avaliador (a cobertura de pelo menos 8 decisões, a janela da data de cada decisão, os casos que não pedem ADR, onde a lista espera `Needs Input` e divergência registrada, as relações que as fontes sustentam, e a leitura do HLD e do C4 contra o estado atual dessa lista); se o texto de cada ADR diz o que a fonte diz, além das citações literais (essa leitura foi feita nas etapas anteriores e não foi repetida aqui); e o render dos diagramas Mermaid e os links clicados no GitHub, que pedem o navegador;
   - a sessão principal conferiu no navegador, na `main` do GitHub, em 2026-12-15: o índice com o bloco Mermaid renderizado e os 16 links para o repositório respondendo 200; o HLD com os dois blocos Mermaid renderizados, 10 seções de nível 2 e os links para 11 ADRs respondendo 200; o README na página inicial com 7 seções, 3 tabelas, 11 blocos de código e os 3 alvos distintos de link respondendo 200. Dos diagramas, desta vez só se conferiu que o quadro renderizado está presente; as imagens foram olhadas antes do merge do HLD, e esses arquivos não mudaram desde então;
   - nenhum critério conferido falhou, e nenhum artefato da entrega foi alterado nesta etapa: o commit muda só este diário e o `README.md` da raiz (o número do PR da etapa 8, a linha da etapa 9 e o item da verificação final nos limites). O erro pego nesta etapa pelo próprio subagente está na seção de erros (item 50);
   - pendências que dependem do autor, relatadas à sessão principal: a issue nº 1 continua aberta, com a instalação dos plugins do professor por fazer; as 12 dúvidas do mapeamento continuam sem resposta registrada; e, depois do merge desta branch, os dois comandos de restrição precisam ser rodados de novo sobre a `main` nova, antes de enviar o link;
   - um segundo subagente, independente, revisou o commit `c6c3199`. Segundo o relatório da revisão, ele refez o fluxo num clone novo próprio, com os próprios scripts de conferência, e reproduziu os números; nenhum critério de aceite falhou. Os apontamentos são sobre o texto deste registro: dois números com o rótulo errado, uma frase larga demais sobre as âncoras e a última frase do item 50;
   - o subagente da verificação final conferiu cada apontamento antes de aplicar (a contagem de hashes distintos com `sort -u` sobre as 12 ADRs juntas, a de caminhos do mesmo jeito, a saída do script guardada do clone em `9aafa1c` e a da ponta da branch, e as linhas de âncora das ADR-001, ADR-002 e ADR-011); todos se confirmaram, e as correções estão em um commit novo, o mesmo que traz esta versão do diário: os números da etapa com o rótulo certo e o commit de onde saem, a frase das âncoras, o item 51 na seção de erros, o registro da conferência no navegador, o prompt que começou esta etapa, e, no `README.md`, o PR da etapa 9, os totais de erros e o item da verificação final nos limites;
   - entre `9aafa1c` e a ponta desta branch só mudam este diário e o `README.md`. O que depende desses dois arquivos (o script, os dois comandos de restrição e os critérios do README) foi rodado de novo sobre o conteúdo que este commit grava, antes de gravá-lo, com o mesmo resultado. A conferência da `main` depois do merge não cabe neste arquivo: fica no comentário de fechamento da issue nº 9.
   - os três pontos em aberto, decididos pelo autor em 2026-12-15, depois de aberto o PR desta etapa. O autor perguntou quais eram as recomendações; a sessão principal recomendou e o autor aceitou as três (os dois prompts estão na seção de prompts):
     1. fechar a issue nº 1 sem instalar os plugins do professor: o enunciado diz que a escolha de ferramentas é livre e chama os plugins de "um bom ponto de partida"; eles não são critério de aceite. A issue é fechada pela sessão principal, com um comentário que registra a decisão;
     2. manter `docs/adrs/ENUNCIADO.md` como cópia literal, com os dois links que ele traz nas linhas 25 e 49, porque é o próprio enunciado; nada do que foi escrito neste trabalho cita o link do desafio;
     3. confirmar as 12 dúvidas do mapeamento como as ADRs entregues já as resolvem: as doze seguem a recomendação do próprio mapeamento. Na dúvida 10, a leitura dos 3 Es escrita pela IA fica mantida por decisão do autor; não há registro de comparação com a aula do curso. As datas das ADR-001 e ADR-010 foram propostas pela sessão principal e aceitas pelo autor nessa data, junto com as outras dúvidas. O `docs/adrs/mapeamento-decisoes.md` ganhou um parágrafo com essa resposta, e a dúvida 7 passou a dizer quem definiu as duas datas.

Falta só enviar o link do fork.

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

Para fazer o merge do PR da issue nº 3 e implementar a issue nº 4 (a validação). É o mesmo texto do prompt anterior, repetido:

```
faça o merge do PR e faça o próximo issue
```

Para fazer o merge do PR da issue nº 4 e implementar a issue nº 5 (o índice). É o mesmo texto do prompt anterior, repetido:

```
faça o merge do PR e faça o próximo issue
```

Para fazer o merge do PR da issue nº 5 e implementar a issue nº 6 (o HLD). É o mesmo texto do prompt anterior, repetido:

```
faça o merge do PR e faça o próximo issue
```

Para instalar o PHP e rodar os testes da aplicação, durante a etapa do HLD:

```
installe php e rode os testes
```

Para saber o que ainda faltava conferir antes do merge do PR do HLD:

```
O que falta testar para antes to merge
```

Para mandar fazer as três conferências que a resposta listou (o render dos diagramas no GitHub, uma segunda revisão independente do commit de correções e as rotas do Ignition com a depuração desligada):

```
sim, faça os três
```

Para fazer o merge do PR da issue nº 6 (o HLD) e implementar a issue nº 7 (o C4). É o mesmo texto de antes, repetido:

```
faça o merge do PR e faça o próximo issue
```

Para pedir mais uma revisão do C4, depois de aberto o PR da issue nº 7:

```
faça um segunda revisão independente
```

Para fazer o merge do PR da issue nº 7 (o C4) e começar a issue nº 8 (o README do processo). É o mesmo texto de antes, repetido:

```
faça o merge do PR e faça o próximo issue
```

Para fazer o merge do PR da issue nº 8 (o README do processo) e fazer a issue nº 9 (a verificação final). É o mesmo texto de antes, repetido:

```
faça o merge do PR e faça o próximo issue
```

Para perguntar o que fazer com os pontos em aberto da verificação final, depois de aberto o PR da issue nº 9:

```
Quais as recomendações para esses pontos em aberto?
```

Para aceitar as recomendações e mandar fechar os pontos:

```
Gosatira de fechar esse pontos, alterando o código e docs quando necessário
```

## Briefs da sessão principal para os subagentes

Textos escritos pela sessão principal do Claude Code, em inglês, a partir dos prompts do autor; o autor não os digitou. São trechos, não os briefs inteiros, copiados dos arquivos em que a sessão principal os guardou.

Do brief do subagente de implementação da issue nº 3 (as ADRs):

```
Content rules — the core of the challenge:
- Each ADR is ONE decision. It records what was decided and why, as the sources tell it. No new decisions, no opinion on old ones, no recommendations, no risks you see today (those go to the HLD later).
- Every motive, alternative and consequence must come from a source and carry its reference inline (trace `file:line`, or commit hash, or code path). Prefer short literal quotes for motives. A consequence may be a fact observable in the code/history (cite it) or something a source states — not what "usually" follows from such a decision.
- Where the sources do not answer the why, the alternatives or a consequence, write the literal marker `Needs Input` (untranslated, exactly this spelling) and say what is missing to know and who/what could answer. E.g. if no alternatives are recorded, "Opções consideradas" lists the chosen option as the only one recorded and marks `Needs Input`. If no negative consequence is sourced, mark `Needs Input` rather than inventing one.
```

Do brief do subagente de revisão da issue nº 3 (as ADRs):

```
1. Paraphrase fidelity — the main risk. For EVERY sentence in Contexto, Opções consideradas, Decisão and Consequências of all 12 ADRs: does the cited source actually say that, in that sense? Open the cited line and its surrounding lines. Flag: claims with no reference; a quote that exists but is used to support something it doesn't say (out of context, different speaker, different topic, different date); causal links ("por isso", "para", "porque") that no source makes; consequences that are generic architecture wisdom rather than sourced facts; alternatives nobody in the sources considered; who-decided claims not in a source.
```

Do brief do subagente de revisão da issue nº 2 (o mapeamento):

```
Do your own independent pass over the evidence — do not just audit the document's internal consistency:
1. Walk the git history yourself (`git log --reverse --date=short --stat 683762f`, 163 commits) and read all traces (`contexto/`, `docs/ARQUITETURA.md`, `docs/postmortems/`, old README via `git show c6caa5f:README.md`). Build your own list of structural decisions BEFORE reading the map's conclusions closely, then compare.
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

### 14. "O código saiu do repositório" atribuído a um commit só (2026-12-14, subagente das ADRs; pego pelo subagente de validação)

- **O que aconteceu:** a ADR-002 dizia que o código do schema por clínica saiu do repositório em `827b1b7` e listava a pasta `database/migrations/tenant` entre os arquivos só do histórico, sem dizer quando ela saiu. A IA tomou a mensagem do commit ("remove schema por clínica") pelo conteúdo dele.
- **Evidência que denunciou:** `git show --name-status -M 08fab1a` mostra as 15 migrations saindo de `database/migrations/tenant` para `database/migrations` em 2022-06-09; `git show --name-status 827b1b7` apaga o middleware, o gerenciador de schemas e os dois comandos, e não toca na pasta.
- **Correção:** a ADR-002 passou a citar os dois commits, cada um com o que fez.

### 15. Rótulos e leituras que a fonte não faz, alguns em trechos já revisados (2026-12-14, subagente das ADRs; pego pelo subagente de validação)

- **O que aconteceu:** seis frases diziam mais do que a linha citada:
  - ADR-011, "O isolamento passou a depender do código." antes do risco de `contexto/atas/2022-05-20-reuniao-tenancy.md:59`; a ata fala de uma consulta que fuja do escopo global, e a mitigação estava resumida como "consultas que fujam do escopo" em vez do que a linha diz;
  - ADR-011, a resposta de Thiago Fonseca em 2023 descrita como "fala só da conta e não repete o motivo", omitindo que ela começa com "sim" (`contexto/slack/geral.md:104`). É o mesmo trecho do item 12: a correção anterior tirou uma interpretação e deixou outra;
  - ADR-006, "um header a mais em toda chamada"; `contexto/slack/arquitetura.md:95` diz "no login e no header X-Clinica", sem "toda chamada";
  - ADR-007, a ata "anota a hospedagem como coisa já resolvida"; `contexto/atas/2019-04-02-kickoff-tecnico.md:48` só a lista;
  - ADR-002, "Tabelas que não são de uma clínica só passaram a exigir a pergunta de onde ficam"; as duas linhas citadas trazem a pergunta, não a classificação das tabelas;
  - ADR-004, o número de faltas de 2023 "não é comparável" ao de 2020; a comparação é juízo de quem escreveu.
- **Evidência que denunciou:** a leitura de cada frase contra a linha citada e as vizinhas (`cat -n` dos rastros).
- **Correção:** cada frase ficou só com o que a linha diz. Na ADR-004 entraram os dois fatos (40 clínicas do piloto em `contexto/slack/geral.md:87`; uma clínica em `contexto/slack/arquitetura.md:47`) no lugar do juízo. Na ADR-001, o item sobre a falta de API em 2021 ganhou o rótulo "fato posterior, que nenhuma fonte comenta como custo", igual ao usado nas outras ADRs.

### 16. Palpite com ressalva fora de Needs Input (2026-12-14, subagente das ADRs; pego pelo subagente de validação)

- **O que aconteceu:** a ADR-007 dizia que três commits (`69b2887`, `d93c79b`, `3f8c39d`) "podem estar ligados à migração, mas nenhuma fonte faz a ligação". É o palpite do item 6, que sobreviveu com uma ressalva.
- **Evidência que denunciou:** as mensagens e os diffs dos três commits (`git show`), que não citam a AWS nem a migração.
- **Correção:** o trecho virou `Needs Input`, dizendo o que falta saber e quem poderia responder (os autores dos commits, tirados do `git log`).

### 17. Conferência que não podia falhar no script de validação (2026-12-14, subagente de validação; pego por ele mesmo)

- **O que aconteceu:** a primeira versão de `verifica-adrs.py` tinha uma conferência "numeração" que comparava a lista de números com ela mesma: os números eram gerados pela posição do arquivo, não lidos do nome, então o resultado era sempre "sem falha".
- **Evidência que denunciou:** o teste com erros plantados. O arquivo renomeado para fora da sequência foi acusado pela conferência "nome", e a "numeração" continuou passando.
- **Correção:** a linha foi apagada; a conferência "nome" já compara o número do arquivo com a posição dele na lista, o que cobre buraco e repetição.

### 18. Script de validação que pulava hashes só de dígitos (2026-12-14, subagente de validação; pego pelo subagente de revisão)

- **O que aconteceu:** para não confundir números com hashes, a expressão do `verifica-adrs.py` exigia pelo menos uma letra de `a` a `f` e um dígito. Dois hashes reais da ADR-003, `2187466` e `6252025`, só têm dígitos e nunca eram conferidos. O mesmo script aceitava como commit qualquer objeto do git (uma árvore, por exemplo).
- **Evidência que denunciou:** trocar `2187466` por `2187467` numa cópia da ADR-003 e rodar o script: passava. A contagem dizia 64 hashes, e são 66.
- **Correção:** todo hexadecimal de 7 a 40 caracteres entre crases é tratado como hash e conferido com `git cat-file -e <hash>^{commit}`. O erro plantado passou a ser acusado.

### 19. Caminho conferido no disco em vez de no git (2026-12-14, subagente de validação; pego pelo subagente de revisão)

- **O que aconteceu:** quando o `git log main -- <caminho>` voltava vazio, o script aceitava o caminho se ele existisse no disco. No macOS o disco não diferencia maiúsculas de minúsculas, então `App/Models/Paciente.php` passava, e um arquivo fora do git também; o comando do avaliador reprova os dois.
- **Evidência que denunciou:** trocar `app/Models/Paciente.php` por `App/Models/Paciente.php` numa cópia da ADR-010: passava.
- **Correção:** a segunda tentativa virou `git ls-tree HEAD -- <caminho>`. Os dois casos plantados (caixa trocada e arquivo fora do git) passaram a ser acusados.

### 20. Correção aplicada em um lugar e esquecida em outros dois (2026-12-14, subagente de validação; pego pelo subagente de revisão)

- **O que aconteceu:** o item 14 corrigiu a frase da ADR-002 que atribuía a saída do código a `827b1b7`, mas a mesma afirmação continuava na última linha da ADR-002 ("o código mudou em") e na ADR-011 ("O modelo antigo saiu em"). A IA corrigiu a frase que tinha lido e não procurou as outras.
- **Evidência que denunciou:** `grep -n 827b1b7` nas duas ADRs.
- **Correção:** as duas frases passaram a citar `08fab1a` (as migrations) e `827b1b7` (o middleware, o gerenciador de schemas e os dois comandos).

### 21. Data da ADR aceita por qualquer data de qualquer linha citada (2026-12-14, subagente de validação; pego pelo subagente de revisão)

- **O que aconteceu:** a conferência "data ancorada" juntava as datas de todos os commits e de todas as linhas de rastro citadas na ADR. Uma data errada passava se coincidisse com um prazo escrito numa linha citada por outro motivo.
- **Evidência que denunciou:** trocar a data da ADR-011 para 2022-06-17, prazo que aparece numa linha da ata citada no corpo: passava.
- **Correção:** a data é comparada só com os commits e rastros citados na linha "Âncora da data" dos metadados.

### 22. Pergunta citada como se fosse a afirmação (2026-12-15, subagente do índice; pego por ele mesmo)

- **O que aconteceu:** no descartado D11, o índice dizia que o bug do fuso veio da reescrita do comando na unificação e citava só `contexto/slack/geral.md:32`. Essa linha é uma pergunta de Marcos Teixeira; quem confirma é Juliana Prado, na linha seguinte.
- **Evidência que denunciou:** `sed -n 32,33p contexto/slack/geral.md`.
- **Correção:** o item passou a citar a pergunta (`contexto/slack/geral.md:32`) e a confirmação (`contexto/slack/geral.md:33`).

### 23. Tamanho de commit escrito de memória (2026-12-15, subagente do índice; pego por ele mesmo)

- **O que aconteceu:** no descartado D12, o índice dizia que `83763e2` muda duas linhas de um job e uma do compose. A IA escreveu o número sem olhar o commit.
- **Evidência que denunciou:** `git show --stat 83763e2`: 4 inserções e 2 remoções em `app/Jobs/EnviarLembreteAgendamento.php`, e uma linha trocada em `docker-compose.yml`.
- **Correção:** o texto passou a dizer seis linhas de um job e uma do compose. Os outros tamanhos citados no índice (D6, D13, D15, D22) foram conferidos do mesmo jeito.

### 24. Script de validação que só conferia o primeiro commit de cada linha (2026-12-15, script da etapa de validação; pego pelo subagente do índice)

- **O que aconteceu:** a conferência de data e assunto do `verifica-adrs.py` usava uma expressão que consumia o resto da linha depois do primeiro `hash` (data, assunto). Numa linha com vários commits, só o primeiro era comparado com o `git log`; isso valia também para as linhas de evidências das ADRs.
- **Evidência que denunciou:** a contagem. O índice tem 50 commits escritos com data e assunto, e o script dizia ter conferido 47 no total, 26 deles nas ADRs.
- **Correção:** o resto da linha foi para um lookahead, e cada commit passou a ser conferido: 120 no total, sem falha, nas ADRs e no índice. Um erro plantado na data do segundo commit de uma linha passou a ser acusado.

### 25. Regra declarada no índice e quebrada em cinco linhas da tabela (2026-12-15, subagente do índice; pego pelo subagente de revisão)

- **O que aconteceu:** o índice declara que faltar o porquê não tira ninguém, e é por isso que a ADR-007 é ADR. Mesmo assim, D6, D13, D15, D16 e D17 estavam marcados como falhando em evidente por não terem motivo, alternativa ou discussão em rastro, enquanto D8, D18 e D19, na mesma situação (commits, sem discussão), estavam com sim. Na mesma tabela, D12 e D19 se chamavam ajustes e estavam como estáveis, contra a definição escrita logo acima, e D20 estava como não estrutural ao lado do D5, que é do mesmo tipo e estava como estrutural.
- **Evidência que denunciou:** a leitura da tabela contra as duas regras e as três definições do próprio arquivo.
- **Correção:** as células e os textos foram alinhados (ver a etapa 7), e a tabela foi relida inteira: mesma situação, mesma célula; todo não tem o motivo no item.

### 26. Argumento de um descartado que contradizia outro descartado e uma ADR (2026-12-15, subagente do índice; pego pelo subagente de revisão)

- **O que aconteceu:** o D15 dizia que o scheduler em contêiner próprio não era estrutural por estar só no `docker-compose.yml`, que é o ambiente de desenvolvimento. O D10 chama de estrutural um buscador que também só aparece no compose, e a ADR-003 cita um commit do compose (`e4cf1d5`) como implementação.
- **Evidência que denunciou:** `git show d93c79b`, que mostra o que o commit faz de fato: um serviço a mais com a mesma imagem e o comando `php artisan schedule:work`.
- **Correção:** o motivo do D15 passou a ser esse: não entra tecnologia, banco nem integração nova. O mesmo tipo de correção foi feito no D4, que estava fora por falta de motivo nos anexos e passou a citar o que `33e9bfb` faz (um disco com o driver padrão).

### 27. Conferências do índice que deixavam passar três erros (2026-12-15, subagente do índice; pego pelo subagente de revisão)

- **O que aconteceu:** as conferências novas do `verifica-adrs.py` só olhavam o que casava com a expressão esperada. Passavam: uma seta sem rótulo entre barras, uma linha a mais na tabela fora do formato, um nó com o título de outra ADR e uma seta com o estilo de linha de outro termo.
- **Evidência que denunciou:** os erros plantados pela revisão numa cópia do índice: o script terminava com código 0.
- **Correção:** o script passou a exigir que toda linha do diagrama e toda linha de tabela que começa com o número de uma ADR sejam as esperadas, em vez de procurar só as que casam. Os quatro casos plantados passaram a ser acusados.

### 28. Conferência de termos extintos larga demais (2026-12-15, subagente do HLD; pego por ele mesmo)

- **O que aconteceu:** a primeira versão da conferência de termos extintos do `verifica-adrs.py` aceitava o termo em qualquer linha que tivesse um link para ADR. No HLD um parágrafo inteiro é uma linha, então quase todo parágrafo de arquitetura tem um link e ficava liberado.
- **Evidência que denunciou:** o teste com erros plantados. Trocar "com todas as tabelas no mesmo schema" por "com um schema por clínica" no parágrafo do modelo de dados, que linka a ADR-011: o script terminava com código 0.
- **Correção:** o termo só é aceito dentro do endereço do link para a ADR (o nome do arquivo da ADR-007 traz "vps"); no texto, nunca. O caso plantado passou a ser acusado, e o HLD continuou sem falha.

### 29. "Nenhum rastro posterior a 2024" escrito antes de ler o fim do canal (2026-12-15, subagente do HLD; pego por ele mesmo)

- **O que aconteceu:** a subseção de produção do HLD dizia que nenhum rastro posterior a 2024 descreve a produção. A IA tinha lido o #geral só até 2023 nesta etapa e escreveu a frase a partir do #arquitetura.
- **Evidência que denunciou:** `sed -n 107,127p contexto/slack/geral.md`: a linha 125, de 2025-02-03, fala em 900 clínicas ativas.
- **Correção:** a frase passou a dizer que nenhum rastro posterior a março de 2024 fala da infraestrutura de produção, e o número de clínicas de 2025 entrou na tabela, com a referência e a data.

### 30. Texto entre crases com cara de caminho que não é caminho do repositório (2026-12-15, subagente do HLD; pego por ele mesmo)

- **O que aconteceu:** o rascunho do HLD trazia, entre crases, `index.php` sem a pasta, o padrão de caminhos do CORS e o molde da chave dos anexos no S3. Nenhum dos três é arquivo do repositório; pelo comando do avaliador, seriam caminhos inexistentes.
- **Evidência que denunciou:** a releitura do rascunho contra a regra da conferência de caminhos, antes de rodar o script; `git ls-tree HEAD -- index.php` volta vazio (o arquivo é `public/index.php`).
- **Correção:** o primeiro virou `public/index.php`; os outros dois passaram a ser descritos em palavras, com a referência à linha do código (`config/cors.php:18` e `app/Anexos/ArmazenamentoAnexos.php:21`).

### 31. Dois riscos do HLD que se contradiziam (2026-12-15, subagente do HLD; pego pelo subagente de revisão)

- **O que aconteceu:** o risco dos provedores externos dizia que o repositório não tem reprocessamento automático. O risco do lembrete repetido, duas linhas acima, dizia que um agendamento sem marca é enfileirado de novo depois de 1 hora. As duas frases saíram da mesma leitura do comando e não foram comparadas.
- **Evidência que denunciou:** `app/Console/Commands/EnfileirarLembretes.php:28` (seleciona todo agendamento ainda sem lembrete) e `app/Console/Commands/EnfileirarLembretes.php:33` (a trava dura 1 hora).
- **Correção:** o risco passou a dizer o que não existe (alerta, reprocessamento de `failed_jobs`) e o que existe (o reenfileiramento, com mais 3 tentativas e mais uma linha em `failed_jobs` a cada rodada).

### 32. Incidente citado como prova de um mecanismo que já tinha sido ajustado (2026-12-15, subagente do HLD; pego pelo subagente de revisão)

- **O que aconteceu:** o risco do lembrete repetido citava o incidente de 2024 como prova de que o envio repetido acontece, sem dizer que a causa apontada na época foi outra (limite de tempo do job maior que o do worker) nem que os tempos foram ajustados em seguida.
- **Evidência que denunciou:** `contexto/slack/arquitetura.md:163`, `contexto/slack/arquitetura.md:164`, `contexto/slack/arquitetura.md:165` e `contexto/slack/arquitetura.md:169`, as linhas seguintes à que o HLD citava; os valores ajustados estão no HEAD (`app/Jobs/EnviarLembreteAgendamento.php:19`, `docker-compose.yml:42`).
- **Correção:** o risco conta o incidente, a causa apontada, o ajuste e o que continua igual no código: o job envia e só depois marca.

### 33. Conferência do diagrama que passava por acaso (2026-12-15, subagente do HLD; pego pelo subagente de revisão)

- **O que aconteceu:** a conferência de que todo serviço do compose está no diagrama procurava o nome em todos os blocos Mermaid juntos. O diagrama de sequência dos lembretes também traz `worker`, `scheduler`, `postgres` e `redis`, então tirar um deles do diagrama de contêineres não era acusado. Na mesma revisão: o link para a ADR-002 escrito com `./` na frente escapava da conferência de ADRs vigentes.
- **Evidência que denunciou:** os erros plantados pela revisão, repetidos aqui contra o script do commit `61b9795`: `worker` renomeado só no diagrama de contêineres e a ADR-002 linkada com `./`; os dois terminavam com código 0.
- **Correção:** a conferência olha só o primeiro bloco, o dos contêineres, e exige a definição do nó; o link para ADR é reconhecido com ou sem `./`. Os dois casos passaram a ser acusados.

### 34. Risco afirmando uma condição que o pacote não tem (2026-12-15, subagente do HLD; pego pelo subagente da segunda revisão e pela sessão principal)

- **O que aconteceu:** o HLD dizia que as rotas do Ignition respondem 404 "se a depuração está desligada ou o ambiente não é local", e o risco dizia que, com a depuração ligada, elas respondem sem autenticação. A IA tinha lido o código do pacote e resumiu a condição pela metade: faltavam o ambiente `development` e a variável que decide em qualquer ambiente, e a frase do risco é falsa para depuração ligada em ambiente `production`.
- **Evidência que denunciou:** a execução das três rotas em quatro combinações de depuração e ambiente (404 nas três com depuração ligada e `production`) e a releitura do `RunnableSolutionsGuard.php` do pacote, no contêiner.
- **Correção:** a tabela de rotas de pacotes traz a condição na ordem do código e separa o que foi exercitado do que foi só lido; o risco usa a condição completa.

### 35. Um "só" que o código não sustenta (2026-12-15, subagente do HLD; pego pelo subagente da segunda revisão)

- **O que aconteceu:** ao corrigir o risco do lembrete repetido (item 32), a IA escreveu que o segundo job "só envia de novo se o primeiro ainda estiver na fila ou em execução". Há outro caminho: o provedor aceita a mensagem, a chamada HTTP estoura o limite, o canal lança exceção e o job falha sem marcar; cada nova tentativa chama o provedor de novo.
- **Evidência que denunciou:** `app/Lembretes/Canais/SmsTwilio.php:30` e `app/Lembretes/Canais/WhatsAppCloud.php:33` (limite de 10 segundos), e `contexto/slack/arquitetura.md:163`, que descreve esse sintoma em 2024.
- **Correção:** o risco diz quando a execução seguinte não envia (a anterior já marcou) e os três casos em que envia de novo; o risco dos provedores passou a combinar com ele.

### 36. "401 sem token" medido com um cabeçalho que o texto não citava (2026-12-15, subagente do HLD; pego pelo subagente da segunda revisão)

- **O que aconteceu:** o HLD dizia que a API sem token responde 401. O `curl` que a IA rodou mandava `Accept: application/json`; sem esse cabeçalho a resposta é outra.
- **Evidência que denunciou:** `app/Http/Middleware/Authenticate.php:15` e dois `curl` em `/api/v1/agendamentos`: 401 com o cabeçalho, 302 para o login sem ele.
- **Correção:** o HLD diz os dois casos, na seção da API e na lista do que foi exercitado.

### 37. Teste das rotas do Ignition que não testava a variável trocada (2026-12-15, sessão principal; pego por ela mesma)

- **O que aconteceu:** a primeira tentativa de exercitar as rotas do Ignition com a depuração desligada usou `php artisan serve` com `APP_DEBUG=false` e recebeu 200, o que parecia desmentir o código do pacote. O `serve` não repassa `APP_DEBUG` ao servidor que ele inicia, então a aplicação continuava com a depuração ligada.
- **Evidência que denunciou:** imprimir a configuração efetiva junto com a resposta.
- **Correção:** as requisições passaram a ser feitas pelo kernel HTTP num script rodado no contêiner com as variáveis definidas, imprimindo a configuração efetiva; com a depuração desligada as três rotas respondem 404.

### 38. Nota do C2 que compilava e não aparecia na imagem (2026-12-15, subagente do C4; pego por ele mesmo)

- **O que aconteceu:** a explicação de desenvolvimento e produção do C2 foi escrita num bloco `legend` do PlantUML, depois do `SHOW_LEGEND()` da biblioteca C4. O `-checkonly` terminou com código 0, mas na imagem não saíram nem a explicação nem a legenda da biblioteca.
- **Evidência que denunciou:** o PNG do C2, olhado depois do render: o canto inferior estava em branco.
- **Correção:** a explicação virou uma nota solta (`note as`), declarada antes do `SHOW_LEGEND()`. No render seguinte as duas aparecem. O `-checkonly` prova que o arquivo compila, não que o que foi escrito chega à imagem.

### 39. Chamada real que faltava no C3 (2026-12-15, subagente do C4; pego pelo subagente de revisão)

- **O que aconteceu:** o C3 dizia que só o middleware e o login da API falam com a tenancy. Os controllers do painel e da API também leem a clínica do contexto, pelo método `tenant()` da classe base. A IA tinha visto esse método ao ler os controllers e deixou a relação de fora.
- **Evidência que denunciou:** `app/Http/Controllers/Controller.php:17` e quem o chama: `app/Http/Controllers/AgendaController.php:22`, `app/Http/Controllers/AgendamentoController.php:31`, `app/Http/Controllers/PacienteController.php:43`, `app/Http/Controllers/Api/V1/HorarioController.php:17` e `app/Http/Controllers/Api/V1/AgendamentoController.php:58`.
- **Correção:** entrou a relação do painel com a tenancy, e a da API passou a dizer que define a clínica no login e a lê nas demais rotas.

### 40. Rótulo que deixava de fora uma trava que o próprio HLD lista como risco (2026-12-15, subagente do C4; pego pelo subagente de revisão)

- **O que aconteceu:** no C2 e no C3, a relação do agendador com o `redis` falava só da trava de cada lembrete e do job na fila. O agendamento do comando também grava uma trava no cache, que é o Redis; é a trava do risco 15 do HLD.
- **Evidência que denunciou:** `app/Console/Kernel.php:15` (`withoutOverlapping()`), `config/cache.php:18` (o cache padrão é o Redis) e o HLD, que descreve essa trava na lista de riscos.
- **Correção:** o rótulo das duas relações passou a citar a trava do comando agendado e a de cada lembrete.

### 41. Conferência dos serviços do compose que só olhava um sentido (2026-12-15, subagente do C4; pego pelo subagente de revisão)

- **O que aconteceu:** a conferência nova do script perguntava se cada serviço do compose era container do C2, e não o contrário: um container inventado no C2 passava. Na mesma revisão: nenhuma conferência olhava as versões, e uma relação sem tecnologia passava se tivesse outro argumento nomeado entre aspas.
- **Evidência que denunciou:** os erros plantados pela revisão, repetidos aqui contra o script do commit `f6a9224`: um container de busca inventado, "PostgreSQL 15.2" e uma relação só com `$tags`; o script terminava com código 0.
- **Correção:** os containers do C2 têm de ser exatamente os serviços do compose; as versões vêm das imagens do compose e do `docker/Dockerfile`; só o segundo texto posicional ou um `$techn` conta como tecnologia. Os três casos passaram a ser acusados.

### 42. Rótulo mais largo que o código, escrito ao corrigir o item 39 (2026-12-15, subagente do C4; pego pelo subagente da segunda revisão)

- **O que aconteceu:** ao acrescentar que a API lê a clínica do contexto, a IA escreveu "nas demais rotas". Das quatro rotas autenticadas, só duas leem: a de horários e a de marcar. Listar e cancelar partem do paciente do token e não tocam no contexto.
- **Evidência que denunciou:** `app/Http/Controllers/Api/V1/HorarioController.php:17` e `app/Http/Controllers/Api/V1/AgendamentoController.php:58` leem; `app/Http/Controllers/Api/V1/AgendamentoController.php:22` e `app/Http/Controllers/Api/V1/AgendamentoController.php:85` não.
- **Correção:** o rótulo passou a dizer "ao listar horários e ao marcar".

### 43. Conferência de versões que aceitava a versão de outro produto (2026-12-15, subagente do C4; pego pelo subagente da segunda revisão)

- **O que aconteceu:** a conferência criada na correção anterior aceitava qualquer número que fosse o começo da versão de qualquer imagem. "PHP 7.2" passava, porque 7.2.16 é a versão do Redis; números sem ponto ("Redis 6") nem eram lidos; e um número legítimo que não é versão de imagem ("HTTP/1.1") seria acusado. O diário dizia que versão errada do PHP era acusada, o que só valia para o caso testado (8.3).
- **Evidência que denunciou:** os casos da revisão, repetidos contra o script do commit `b9ab750`: com "PHP 7.2" no C2 ele terminava com código 0.
- **Correção:** a versão é conferida por produto, com ou sem ponto, e os outros números são ignorados; a frase do diário foi corrigida.

### 44. Conferência da pasta que falharia por um arquivo oculto do sistema (2026-12-15, subagente do C4; pego pelo subagente da segunda revisão)

- **O que aconteceu:** a conferência de que a pasta dos diagramas só tem os três arquivos contava tudo o que o sistema de arquivos lista. Um `.DS_Store`, que o macOS cria ao abrir a pasta, faria o script falhar por um motivo sem relação com os diagramas, e a pasta ausente derrubava o script com erro do Python.
- **Evidência que denunciou:** um `.DS_Store` plantado numa cópia da pasta, contra o script do commit `b9ab750`: falha na conferência dos arquivos.
- **Correção:** só as entradas visíveis contam, o lado versionado é perguntado ao git, e a pasta ausente vira uma falha comum.

### 45. Rascunho do README com frases mais largas que o diário (2026-12-15, subagente do README; pego por ele mesmo)

- **O que aconteceu:** o primeiro rascunho do README dizia que o subagente de revisão plantou os próprios erros contra o script em todas as issues, que nenhuma etapa passou pela revisão sem correção, que os plugins do professor não foram "instalados nem avaliados", e resumia o erro do item 34 como "respondem sempre que a depuração está ligada". A IA escreveu o resumo de memória, depois de ler o diário, sem voltar a cada trecho.
- **Evidência que denunciou:** a releitura do rascunho contra este diário, antes de gravar o arquivo: a revisão só planta erros a partir da etapa 6 (validação), e nas etapas 3 a 5 o relatório fala de conferência de referências, lista própria de decisões e conferência mecânica; a revisão do mapeamento "não apontou correção obrigatória, só ajustes"; a linha dos plugins diz que a avaliação está pendente; e o item 34 dá a frase do risco, que fala de responder sem autenticação.
- **Correção:** as quatro frases foram trocadas pelo que o diário diz ("da validação em diante", "toda revisão levou a mudanças", "a avaliação do que aproveitar deles ficou pendente" e a frase do risco).

### 46. Conferência do mapa da entrega que não podia falhar (2026-12-15, subagente do README; pego por ele mesmo)

- **O que aconteceu:** a primeira versão da conferência do mapa procurava `docs/adrs/`, `docs/HLD.md` e `docs/c4/` no texto inteiro do README. O README cita arquivos de `docs/adrs/` em quase toda seção e linka o HLD na lista de limites, então tirar a pasta das ADRs ou o HLD do mapa não era acusado.
- **Evidência que denunciou:** os dois casos plantados contra essa versão do script (mapa sem o HLD, sobrando só o link, e mapa sem a pasta das ADRs): código 0 nos dois.
- **Correção:** a conferência olha só a seção do mapa e exige o caminho entre crases. Os dois casos passaram a ser acusados.

### 47. Frases do README que davam ao autor mais do que o registro mostra (2026-12-15, subagente do README; pego pelo subagente de revisão)

- **O que aconteceu:** o README do commit `7e16632`, escrito em primeira pessoa, dizia "pedi mais conferências antes do merge: instalar o PHP e rodar os testes, o que ainda faltava testar, e uma segunda revisão independente", e atribuía o item 34 às "conferências que pedi antes do merge do HLD". Dizia também que os diagramas "foram escritos à mão", que a leitura dos 3 Es "é minha", e que as conferências foram testadas com erros plantados "a cada etapa". A IA arredondou a favor de quem assina o arquivo.
- **Evidência que denunciou:** a seção de prompts deste diário: no HLD o autor perguntou "O que falta testar para antes to merge", a resposta listou três conferências e o autor respondeu "sim, faça os três"; só a segunda revisão do C4 foi pedida por ele com as próprias palavras. A etapa 9 diz quem escreveu os diagramas (o subagente do C4, sem o gerador). O mapeamento, onde a leitura dos 3 Es apareceu, foi escrito por um subagente (etapa 4). E as etapas 3 e 4 não registram teste com erros plantados; o primeiro é o da etapa 5.
- **Correção:** as cinco frases foram reescritas com o que o registro mostra, e o prompt "sim, faça os três" entrou na seção de prompts do README.

### 48. Diário dizendo que o README afirmava o que ele não afirmava (2026-12-15, subagente do README; pego pelo subagente de revisão)

- **O que aconteceu:** a etapa 10 deste diário dizia que não há registro de erro pego pelo autor lendo o texto e fechava com "O README diz as duas coisas". O README do commit `7e16632` dizia quem pegou cada um dos seis erros, mas em nenhum lugar dizia que nenhum foi pego pelo autor. A IA escreveu a frase do diário a partir do que pretendia ter escrito, sem reler o README.
- **Evidência que denunciou:** a leitura do README do commit `7e16632` contra essa frase: a seção de erros abre com a lista e a escolha dos seis, sem a admissão.
- **Correção:** a admissão entrou no README, logo depois da abertura da seção de erros, e a frase do diário passou a dizer o que a versão anterior dizia e o que não dizia.

### 49. Conferências do README que passavam onde pareciam cobrir (2026-12-15, subagente do README; pego pelo subagente de revisão)

- **O que aconteceu:** as conferências novas do `verifica-adrs.py` olhavam só os lugares esperados. Passavam: um prompt inventado como digitado pelo autor numa subseção nova depois dos briefs ou em outra seção; o título dos briefs trocado para "escritos por mim"; a seção de erros renomeada; um total de erros diferente em um lugar só; a frase da conta de quem pegou alterada; o mapa sem a linha do índice; a lista da ordem de leitura apagada; e a seção de ferramentas apagada. Um link com âncora para uma pasta derrubava o script com erro do Python. E os trechos de brief não eram conferidos contra nada.
- **Evidência que denunciou:** os erros plantados pela revisão numa cópia do README, repetidos aqui contra o script do commit `7e16632`: código 0 nos oito primeiros e `IsADirectoryError` no último.
- **Correção:** títulos comparados com uma lista fixa, mapa conferido linha a linha com a ordem de leitura, blocos de prompt e de brief conferidos contra as seções deste diário, todos os totais e a soma da conta conferidos, e o arquivo do link conferido antes de ser aberto. Os casos passaram a ser acusados.

### 50. Contagem escrita de memória no registro da verificação final (2026-12-15, subagente da verificação final; pego por ele mesmo)

- **O que aconteceu:** o rascunho da etapa 11 deste diário dizia que seis commits são citados nas linhas de âncora das ADRs. O número foi escrito de memória, sem contar na saída do comando.
- **Evidência que denunciou:** a releitura do rascunho contra a saída do comando que lista as âncoras, antes do commit: são cinco (`92b00f0`, `e4cf1d5`, `850b301`, `72295a3` e `16d93d2`).
- **Correção:** o texto diz cinco. Foi pego no rascunho; não há versão errada no histórico. A comparação dos outros números da etapa 11 com a saída dos comandos, feita em seguida, olhou o valor e não o rótulo, e deixou passar os dois do item 51.

### 51. Dois números certos com o rótulo errado no registro da verificação final (2026-12-15, subagente da verificação final; pego pelo subagente de revisão)

- **O que aconteceu:** a etapa 11 deste diário, no commit `c6c3199`, dizia "66 hashes distintos" nas 12 ADRs e dava os totais do script (128 hashes, 137 caminhos, 823 referências, 184 citações) como sendo "nas ADRs". O 66 é a soma dos distintos de cada ADR, e um commit citado em duas ADRs conta duas vezes; os totais do script somam quatro documentos. Os "115 caminhos" eram uma soma do mesmo tipo. O item 50 dizia que os outros números da etapa tinham sido comparados de novo, um a um.
- **Evidência que denunciou:** ``cat docs/adrs/ADR-*.md | grep -oE '`[0-9a-f]{7,40}`' | sort -u | wc -l`` volta 57; e o script chama a mesma conferência de hashes, caminhos, referências e citações para as ADRs, o índice, o HLD e o README da raiz, e imprime um total só por conferência.
- **Correção:** a etapa 11 diz 57 hashes distintos (66 citações contando cada ADR em separado), 115 pares ADR–caminho, e dá os totais do script como soma dos quatro documentos, com o commit de onde saíram. A última frase do item 50 foi reescrita.
