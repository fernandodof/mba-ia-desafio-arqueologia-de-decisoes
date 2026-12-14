# ADR-008: Anexos no S3 com URL pré-assinada

- Status: Accepted
- Data: 2021-08-10
- Âncora da data: mensagem no #arquitetura (`contexto/slack/arquitetura.md:121`, 2021-08-10); o commit `72295a3` é do mesmo dia
- depends on: [ADR-007](ADR-007-migracao-da-vps-para-a-aws.md)
- relates to: [ADR-009](ADR-009-sessoes-no-redis.md)

## Contexto

Desde 2019 os anexos ficavam no disco do servidor: `docs/ARQUITETURA.md:55` — "Exames e documentos enviados pela recepção ficam no disco local do servidor" (commit `33e9bfb`).

Já na AWS (ADR-007), a aplicação ganhou uma segunda instância: `contexto/slack/arquitetura.md:113` — "a segunda instância da aplicação atrás do balanceador". No dia seguinte uma clínica reclamou que um exame enviado de manhã dava 404 (`contexto/slack/arquitetura.md:114`). A causa: `contexto/slack/arquitetura.md:116` — "upload caiu numa instância e o download na outra".

## Opções consideradas

1. **Anexos num bucket S3, com download por URL pré-assinada** (escolhida; a única opção de armazenamento registrada).

A outra medida citada foi provisória, não uma alternativa: `contexto/slack/arquitetura.md:119` — "tira a segunda instância por enquanto".

Needs Input: o canal não registra outra opção de armazenamento (um volume compartilhado entre as instâncias, por exemplo) nem outra forma de entregar o arquivo. Falta saber se alguma foi avaliada; quem poderia responder: Rafael Lima, autor da decisão, e Thiago Fonseca, que criou o bucket.

## Decisão

`contexto/slack/arquitetura.md:121` — "anexos vão pro S3". O download passa a ser por URL temporária, e o motivo registrado para isso é: `contexto/slack/arquitetura.md:121` — "o arquivo nunca fica público". O bucket é privado (`contexto/slack/arquitetura.md:123` — "com bloqueio de acesso público e criptografia"). Os arquivos que já existiam foram copiados por um comando (`contexto/slack/arquitetura.md:128`, commit `220dd2e`).

No HEAD: o disco em `app/Anexos/ArmazenamentoAnexos.php:14` e a URL temporária em `app/Anexos/ArmazenamentoAnexos.php:43`.

## Consequências

### Positivas

- A segunda instância pôde voltar: `contexto/slack/arquitetura.md:131` (2021-08-18) — "duas instâncias de volta no balanceador"; `contexto/slack/arquitetura.md:132` — "testei upload e download alternando instância, tudo ok".
- O arquivo não fica público (`contexto/slack/arquitetura.md:121`).

### Negativas

Fatos do histórico, que nenhuma fonte comenta como custo:

- foi preciso copiar os arquivos existentes: `contexto/slack/arquitetura.md:131` — "anexos copiados (uns 41 mil arquivos)";
- o ambiente de desenvolvimento ganhou um serviço a mais, um S3 local (`72295a3`; `docker-compose.yml:71`);
- duas semanas depois houve uma correção: `6ac7756` (2021-08-24, fix: content-type dos anexos).

Needs Input: nenhuma fonte registra uma consequência negativa desta decisão. Falta saber o que ela custou em operação e em conta de armazenamento; quem poderia responder é Thiago Fonseca.

### Diferenças entre o rastro e o código

- O rastro fala em MinIO no ambiente de desenvolvimento (`contexto/slack/arquitetura.md:125` — "minio no compose de dev"). Era assim em `72295a3`; o commit `23ac85a` (2025-07-08, chore(infra): bucket criado na subida do s3 local) trocou a imagem, e o HEAD tem `docker-compose.yml:72` — "image: adobe/s3mock:4.7.0".

## Evidências

- Commits: `72295a3` (2021-08-10, feat: disco s3 e serviço s3 local no compose); `1eec607` (2021-08-11, feat: anexos no s3 com url temporária); `220dd2e` (2021-08-12, chore: comando para migrar anexos locais para o s3); `6ac7756` (2021-08-24, fix: content-type dos anexos). Estado anterior: `33e9bfb` (2019-06-07, upload de anexos no agendamento).
- Arquivos no HEAD: `app/Anexos/ArmazenamentoAnexos.php`, `app/Http/Controllers/AnexoController.php`, `config/filesystems.php`, `docker-compose.yml`.
- Arquivo só no histórico: `app/Console/Commands/MigrarAnexosParaS3.php`, apagado em `d7a7363` (2022-08-09, chore: remove comandos de migração já executados); o mesmo commit tirou o disco local dos anexos de `config/filesystems.php`.
- Rastros: `contexto/slack/arquitetura.md:113` a `contexto/slack/arquitetura.md:125` (problema e decisão), `contexto/slack/arquitetura.md:128`, `contexto/slack/arquitetura.md:131`, `contexto/slack/arquitetura.md:132`, `docs/ARQUITETURA.md:55`.
