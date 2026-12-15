#!/usr/bin/env python3
"""Confere as ADRs como o avaliador: python3 docs/adrs/verifica-adrs.py (da raiz do repositório).

Confere também o índice (README.md da mesma pasta): linha do tempo igual ao título e aos metadados
de cada ADR, setas do diagrama Mermaid iguais às relações dos metadados, links e evidências.

Sai com código 1 se algo falhar. Opcional: outra pasta de ADRs como argumento (para testar o
próprio script numa cópia com erros plantados). Não confere se o texto diz o que a fonte diz
além das citações entre aspas: isso é leitura humana. Formas que o script não enxerga: intervalos
de linhas, referências sem crases, aspas curvas, links no corpo do texto, nomes de arquivo sem
extensão e sem barra, relações que não começam com "- " e seções vazias.
"""
import glob, os, re, subprocess, sys
from collections import Counter

PASTA = sys.argv[1] if len(sys.argv) > 1 else 'docs/adrs'
STATUS = {'Proposed', 'Accepted', 'Rejected', 'Deprecated', 'Superseded'}
INVERSA = {'supersedes': 'superseded by', 'superseded by': 'supersedes', 'amends': 'amended by',
           'amended by': 'amends', 'depends on': None, 'relates to': 'relates to'}
SECOES = ['## Contexto', '## Opções consideradas', '## Decisão', '## Consequências', '### Positivas', '### Negativas']
DATA = r'\d{4}-\d\d-\d\d'
REF = r'`([^`\s:]+):(\d+)`'  # `caminho:linha`
feitos, erros, cache = Counter(), [], {}


def git(*args):
    if args not in cache:
        cache[args] = subprocess.run(['git', *args], capture_output=True, text=True)
    return cache[args]


def confere(nome, ok, msg):
    feitos[nome] += 1
    if not ok:
        erros.append(f'[{nome}] {msg}')


def linha(caminho, n):
    """Linha n do arquivo no HEAD, ou None."""
    try:
        return open(caminho, encoding='utf-8').read().split('\n')[n - 1]
    except (OSError, IndexError):
        return None


def evidencias(nome, txt):
    """Hashes, caminhos, `arquivo:linha` e citações de um texto."""
    # hashes: entre crases, todo hexadecimal (há hashes só de dígitos); fora delas, só o que mistura letra e dígito
    hashes = set(re.findall(r'`([0-9a-f]{7,40})`', txt))
    hashes |= set(re.findall(r'(?<![\w/.-])(?=[0-9a-f]*[a-f])(?=[0-9a-f]*\d)[0-9a-f]{7,40}(?![\w-]|\.\w)', txt))
    confere('tem hash e caminho', hashes, f'{nome}: nenhum hash citado')
    for h in sorted(hashes):
        confere('hashes', git('cat-file', '-e', h + '^{commit}').returncode == 0, f'{nome}: hash {h} não é um commit do repositório')
    # `hash` (data, assunto): data e assunto são os do commit (o resto da linha fica no lookahead: há linhas com vários)
    for h, d, resto in re.findall(r'`([0-9a-f]{7,40})` (?=\((%s), ([^\n]*))' % DATA, txt):
        ad, _, assunto = git('log', '-1', '--date=short', '--format=%ad %s', h).stdout.strip().partition(' ')
        confere('data e assunto do commit', ad == d and resto.startswith(assunto + ')'), f'{nome}: {h} é ({ad}, {assunto})')
    for h, d in re.findall(r'`([0-9a-f]{7,40})`, de (%s)' % DATA, txt):
        confere('data e assunto do commit', d == git('log', '-1', '--date=short', '--format=%ad', h).stdout.strip(), f'{nome}: {h} não é de {d}')

    # caminhos: extração ingênua, dentro ou fora de crases (qualquer coisa com barra ou com extensão de arquivo)
    semlinks = re.sub(r'\]\([^)]*\)', ']', txt)
    cands = set(re.findall(r'[\w.<>*@~-]*(?:/[\w.<>*@~-]+)+/?', semlinks))
    cands |= set(re.findall(r'(?<![\w/.-])\.?[\w-]+(?:\.[\w-]+)*\.(?:php|md|json|ya?ml|js|css|conf|sh|example|lock|xml|env)\b(?![/\w])', semlinks))
    cands |= set(re.findall(r'(?<![\w/.-])\.[a-z][\w.-]*', semlinks))  # .env e parecidos
    cands = {c.rstrip('.') for c in cands if not re.fullmatch(r'[\d/.]+', c)}  # 17/05 é data, não caminho
    confere('tem hash e caminho', cands, f'{nome}: nenhum caminho citado')
    for c in sorted(cands):
        confere('caminhos', git('log', 'main', '--oneline', '--', c).stdout.strip() or git('ls-tree', 'HEAD', '--', c.rstrip('/')).stdout.strip(), f'{nome}: caminho sem histórico: {c}')

    # `arquivo:linha`: a linha existe e não é vazia; a data escrita ao lado é a da linha
    for c, n in re.findall(REF, txt):
        l = linha(c, int(n))
        confere('arquivo:linha', l and l.strip(), f'{nome}: {c}:{n} não existe ou é linha vazia')
    for c, n, d in re.findall(REF + r'(?: \(|, (?:de )?)(%s)' % DATA, txt):
        confere('data ao lado da referência', d in (linha(c, int(n)) or '') + c, f'{nome}: {c}:{n} não é de {d}')
    # citações: toda aspa vem depois de um `arquivo:linha` na mesma linha e é trecho literal dele
    for l in txt.split('\n'):
        for q in re.finditer(r'"([^"]+)"', l):
            refs = re.findall(REF, l[:q.start()])
            ok = refs and q.group(1) in (linha(refs[-1][0], int(refs[-1][1])) or '')
            confere('citações', ok, f'{nome}: "{q.group(1)[:60]}" não está em {":".join(refs[-1]) if refs else "nenhuma referência"}')


if git('rev-parse', '--verify', '-q', 'main^{commit}').returncode:
    sys.exit('falta a branch local main (git fetch origin main:main); rode da raiz do repositório')
arquivos = sorted(glob.glob(PASTA + '/ADR-*.md'))
confere('quantidade', 8 <= len(arquivos) <= 16, f'{len(arquivos)} ADRs (esperado 8 a 16)')
meta, anterior, indice = {}, '', []
for i, arq in enumerate(arquivos, 1):
    nome, txt = os.path.basename(arq), open(arq, encoding='utf-8').read()
    # o número esperado é a posição na lista: buraco ou repetição na numeração falha aqui
    confere('nome', re.fullmatch(r'ADR-%03d-[a-z0-9]+(-[a-z0-9]+)*\.md' % i, nome), f'{nome}: esperado ADR-{i:03d}-kebab-case.md')
    cab = txt.split('\n## ')[0]  # metadados: tudo antes da primeira seção
    status, data = re.findall(r'^- Status: (.*)$', cab, re.M), re.findall(r'^- Data: (.*)$', cab, re.M)
    confere('status', len(status) == 1 and status[0] in STATUS, f'{nome}: status {status}')
    confere('data', len(data) == 1 and re.fullmatch(DATA, data[0]), f'{nome}: data {data}')
    data = data[0] if data else ''
    confere('ordem das datas', data >= anterior, f'{nome}: {data} vem antes de {anterior}')
    anterior = data
    for s in SECOES:
        confere('seções', f'\n{s}\n' in txt, f'{nome}: falta "{s}"')
    confere('Needs Input', not re.search(r'(?i)needs[ _-]*input', txt.replace('Needs Input', '')), f'{nome}: grafia de Needs Input')

    # relações: toda linha de metadado que não é Status/Data/Âncora precisa ser termo do curso com link
    rels = []
    for chave, valor in re.findall(r'^- ([^:\n]+): (.*)$', cab, re.M):
        if chave in ('Status', 'Data', 'Âncora da data'):
            continue
        m = re.fullmatch(r'\[ADR-(\d{3})\]\((ADR-(\d{3})-[^)]+\.md)\)', valor)
        ok = chave in INVERSA and m and m.group(1) == m.group(3) and os.path.exists(f'{PASTA}/{m.group(2)}')
        confere('relações', ok, f'{nome}: "{chave}: {valor}" não é termo do curso com link que resolve')
        if ok:
            rels.append((chave, m.group(1)))
    meta[f'{i:03d}'] = (status[0] if status else '', rels)
    indice.append((f'{i:03d}', data, ''.join(re.findall(r'^# ADR-\d{3}: (.*)$', txt, re.M)), nome, status[0] if status else ''))

    evidencias(nome, txt)
    # a data da ADR é a de um commit ou rastro citado na linha "Âncora da data" (rastro: data da linha ou do nome do arquivo)
    ancora = ''.join(re.findall(r'^- Âncora da data: (.*)$', cab, re.M))
    datas = {git('log', '-1', '--date=short', '--format=%ad', h).stdout.strip() for h in re.findall(r'`([0-9a-f]{7,40})`', ancora)}
    for c, n in re.findall(REF, ancora):
        datas |= set(re.findall(DATA, (linha(c, int(n)) or '') + c))
    confere('data ancorada', data in datas, f'{nome}: data {data} não é a de nenhum commit ou rastro citado na âncora')

for num, (status, rels) in meta.items():
    for termo, outra in rels:
        inv = INVERSA[termo]
        confere('reciprocidade', inv is None or (inv, num) in meta.get(outra, ('', []))[1], f'ADR-{num} {termo} ADR-{outra}: falta "{inv}" na ADR-{outra}')
    substituida = any(t == 'superseded by' for t, _ in rels)
    confere('status Superseded', (status == 'Superseded') == substituida, f'ADR-{num}: status {status} não combina com "superseded by"')

# índice: linha do tempo e diagrama saem dos metadados acima; o resto é evidência como nas ADRs
readme = open(PASTA + '/README.md', encoding='utf-8').read() if os.path.exists(PASTA + '/README.md') else ''
confere('índice: linha do tempo', re.findall(r'^\| ADR-(\d{3}) \| (\S+) \| \[(.+)\]\((\S+)\) \| (\w+) \|$', readme, re.M) == indice, 'README.md: as linhas da tabela não são, em ordem, número, data, título, link e status das ADRs')
mermaid = ''.join(re.findall(r'```mermaid\n(.*?)```', readme, re.S))
confere('índice: nós do diagrama', sorted(re.findall(r'^\s*A(\d{3})\[', mermaid, re.M)) == sorted(meta), 'README.md: os nós do diagrama não são as ADRs da pasta')
# um par por relação, no sentido do termo direto: (origem, termo, destino); relates to não tem sentido
pares = {(o, INVERSA[t], n) if t.endswith(' by') else (min(n, o), t, max(n, o)) if t == 'relates to' else (n, t, o)
         for n, (_, rels) in meta.items() for t, o in rels}
setas = {(min(a, b), t, max(a, b)) if t == 'relates to' else (a, t, b)
         for a, t, b in re.findall(r'^\s*A(\d{3}) \S+\|([^|]+)\| A(\d{3})$', mermaid, re.M)}
for a, t, b in sorted(pares ^ setas):
    confere('índice: setas do diagrama', False, f'README.md: ADR-{a} {t} ADR-{b} ' + ('falta no diagrama' if (a, t, b) in pares else 'não está nos metadados'))
confere('índice: setas do diagrama', len(setas) == mermaid.count('|') // 2, 'README.md: há seta no diagrama fora da forma "A001 -->|termo| A002"')
for alvo in re.findall(r'\]\(([^)]*)\)', readme):
    confere('índice: links', os.path.isfile(f'{PASTA}/{alvo}'), f'README.md: link não resolve na pasta: {alvo}')
confere('índice: sem URL do desafio', 'github.com' not in readme, 'README.md: traz URL do GitHub')
evidencias('README.md', readme.replace(mermaid, ''))

for nome, n in feitos.items():
    print(f'{nome}: {n} conferidos, {sum(e.startswith(f"[{nome}]") for e in erros)} falhas')
print('\n'.join(erros) or 'SEM FALHAS')
sys.exit(1 if erros else 0)
