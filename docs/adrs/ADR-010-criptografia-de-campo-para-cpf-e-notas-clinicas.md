# ADR-010: Criptografia de campo para CPF e notas clínicas

- Status: Accepted
- Data: 2022-05-03
- Âncora da data: e-mail da DPO (`contexto/emails/2022-05-03-dpo-criptografia.md:7`, 2022-05-03)

## Contexto

Em 2022 o time avaliava deixar de separar as clínicas por schema (ADR-002) e consultou a encarregada de dados, Paula Mendes. A resposta dela, por escrito: `contexto/emails/2022-05-03-dpo-criptografia.md:14` — "isso não é proibido, mas muda o nível de proteção que hoje vem".

A consulta teve uma call em 2022-05-02 e um resumo enviado depois (`contexto/emails/2022-05-03-dpo-criptografia.md:12`). Nenhum dos dois está nas fontes; o que há é a resposta e o aceite.

## Opções consideradas

1. **Criptografar CPF e notas clínicas campo a campo, pela aplicação, antes de qualquer unificação** (escolhida).
2. **Ficar só com a criptografia em repouso do banco gerenciado.** Descartada pela DPO: `contexto/emails/2022-05-03-dpo-criptografia.md:19` — "A criptografia em repouso do banco gerenciado não basta."; `contexto/emails/2022-05-03-dpo-criptografia.md:20` — "Não protege contra acesso pela aplicação nem contra consultas".
3. **Criptografar junto com a unificação, ou depois.** Descartada pela DPO: `contexto/emails/2022-05-03-dpo-criptografia.md:26` — "Não recomendo fazer as duas coisas ao mesmo tempo nem".

Needs Input: por que a técnica foi o cast `encrypted` do Laravel e HMAC-SHA256, e não outra. O e-mail descreve o que precisa acontecer, não a ferramenta; a ata de 2022-05-20 só registra a escolha já feita (`contexto/atas/2022-05-20-reuniao-tenancy.md:68`, `contexto/atas/2022-05-20-reuniao-tenancy.md:69`). Quem poderia responder: Rafael Lima e Juliana Prado, que a ata aponta como autores (`contexto/atas/2022-05-20-reuniao-tenancy.md:72`).

## Decisão

Seguir a orientação da DPO: `contexto/emails/2022-05-03-dpo-criptografia.md:16` — "Notas clínicas e CPF precisam de criptografia em nível de campo." O aceite é do dia seguinte: `contexto/emails/2022-05-03-dpo-criptografia.md:52` — "Vamos fazer a criptografia de CPF e notas clínicas antes de qualquer unificação, com o hash para a busca por CPF do jeito que você descreveu."

O que a orientação pede:

- os dois campos gravados já criptografados: `contexto/emails/2022-05-03-dpo-criptografia.md:17` — "quem olhar diretamente a tabela vê apenas um texto embaralhado, e só a aplicação, com a chave, consegue ler";
- um hash com chave ao lado do CPF, para a busca: `contexto/emails/2022-05-03-dpo-criptografia.md:23` — "o CPF criptografado não pode ser pesquisado diretamente";
- os dados existentes convertidos antes de unificar (`contexto/emails/2022-05-03-dpo-criptografia.md:26`).

No HEAD: os casts em `app/Models/Paciente.php:36` e `app/Models/Agendamento.php:52`, e o hash em `app/Criptografia/HashCpf.php:15`.

## Consequências

### Positivas

- A recepção continua buscando paciente por CPF, pelo hash (`contexto/emails/2022-05-03-dpo-criptografia.md:23`, commit `98ff77d`).
- Cumpriu a condição posta para a unificação dos schemas (ADR-011): `contexto/atas/2022-05-20-reuniao-tenancy.md:66` — "A unificação só começa depois que estiver em produção a criptografia de campos pedida pela DPO".
- Em produção duas semanas depois do e-mail: `contexto/atas/2022-05-20-reuniao-tenancy.md:72` — "já estão em produção desde 17/05".

### Negativas

- A busca direta pelo CPF deixou de ser possível, e passou a existir uma coluna e uma chave a mais: `contexto/emails/2022-05-03-dpo-criptografia.md:23` — "A chave desse cálculo deve ficar separada do banco, como a chave de criptografia."
- Os dados que já existiam precisaram ser convertidos por um comando, em todos os schemas (`1896d92`). Na data da ata isso ainda estava em aberto: `contexto/atas/2022-05-20-reuniao-tenancy.md:72` — "Falta confirmar que o comando de conversão rodou em todos os schemas sem pendência."
- Needs Input: nenhuma fonte registra a confirmação dessa conversão (a ata dá o prazo de 2022-05-27 em `contexto/atas/2022-05-20-reuniao-tenancy.md:78`), nem outro custo da decisão. Quem poderia responder: Juliana Prado, responsável pelo item.

## Evidências

- Commits: `1be1d22` (2022-05-10, feat: criptografia de cpf e notas clínicas); `98ff77d` (2022-05-12, feat: busca de paciente por cpf com hash); `1896d92` (2022-05-17, chore: comando para criptografar dados existentes); `0b019de` (2022-05-24, test: criptografia de campos e busca por cpf).
- Arquivos no HEAD: `app/Models/Paciente.php`, `app/Models/Agendamento.php`, `app/Criptografia/HashCpf.php`, `app/Console/Commands/CriptografarDadosPacientes.php`, `database/migrations/2022_05_10_142000_altera_cpf_para_text_em_pacientes.php`, `database/migrations/2022_05_12_110000_add_cpf_hash_to_pacientes_table.php`, `tests/Feature/CriptografiaTest.php`.
- Rastros: `contexto/emails/2022-05-03-dpo-criptografia.md:14` a `contexto/emails/2022-05-03-dpo-criptografia.md:26` (orientação), `contexto/emails/2022-05-03-dpo-criptografia.md:47` e `contexto/emails/2022-05-03-dpo-criptografia.md:52` (aceite, 2022-05-04), `contexto/atas/2022-05-20-reuniao-tenancy.md:66` a `contexto/atas/2022-05-20-reuniao-tenancy.md:72` (condição e escolha da técnica).
- Fato sobre as datas: a data é a do e-mail com a orientação; o aceite é de 2022-05-04 e o primeiro commit, de 2022-05-10.
