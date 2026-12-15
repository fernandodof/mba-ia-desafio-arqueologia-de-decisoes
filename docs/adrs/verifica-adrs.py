#!/usr/bin/env python3
"""Confere as ADRs como o avaliador: python3 docs/adrs/verifica-adrs.py (da raiz do repositório).

Confere também o índice (README.md da mesma pasta): linha do tempo igual ao título e aos metadados
de cada ADR, setas do diagrama Mermaid iguais às relações dos metadados, links e evidências.
E o HLD (docs/HLD.md, ou o segundo argumento): as dez seções em ordem, caminhos que existem na árvore
do HEAD, `arquivo:linha`, links, ADRs vigentes linkadas, serviços do compose e termos do que deixou
de existir (lista fixa em EXTINTOS; o que não está nela, o script não pega).

Sai com código 1 se algo falhar. Opcional: outra pasta de ADRs como argumento (para testar o
próprio script numa cópia com erros plantados; a cópia precisa do README.md e dos arquivos que
ele linka). Não confere se o texto diz o que a fonte diz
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
ESTILO = {'supersedes': '==>', 'amends': '-->', 'depends on': '-->', 'relates to': '-.-'}  # seta de cada termo no diagrama do índice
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
    """Hashes e caminhos de um texto, mais o que referencias() confere."""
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

    referencias(nome, txt)


def referencias(nome, txt):
    """`arquivo:linha`, a data ao lado e as citações de um texto."""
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
tabela = [f'| ADR-{n} | {d} | [{t}]({a}) | {s} |' for n, d, t, a, s in indice]
confere('índice: linha do tempo', [l for l in readme.split('\n') if l.startswith('| ADR-')] == tabela, 'README.md: as linhas "| ADR-" não são, em ordem, número, data, título com link e status das ADRs')
mermaid = ''.join(re.findall(r'```mermaid\n(.*?)```', readme, re.S))
# depois do cabeçalho, toda linha do diagrama é um nó A001["ADR-001 título"] ou uma seta A001 -->|termo| A002 no estilo da legenda
nos, setas = [], []
for l in mermaid.strip().split('\n')[1:]:
    no, seta = re.fullmatch(r'\s*A(\d{3})\["(.*)"\]', l), re.fullmatch(r'\s*A(\d{3}) (\S+)\|([^|]+)\| A(\d{3})', l)
    confere('índice: linhas do diagrama', no or (seta and ESTILO.get(seta[3]) == seta[2]), f'README.md: linha do diagrama que não é nó nem seta no estilo da legenda: {l.strip()}')
    if no:
        nos.append(no.groups())
    elif seta:
        a, _, t, b = seta.groups()
        setas.append((min(a, b), t, max(a, b)) if t == 'relates to' else (a, t, b))
confere('índice: nós do diagrama', nos == [(n, f'ADR-{n} {t}') for n, _, t, _, _ in indice], 'README.md: os nós do diagrama não são, em ordem, as ADRs da pasta com o título de cada uma')
# um par por relação, no sentido do termo direto: (origem, termo, destino); relates to não tem sentido
pares = {(o, INVERSA[t], n) if t.endswith(' by') else (min(n, o), t, max(n, o)) if t == 'relates to' else (n, t, o)
         for n, (_, rels) in meta.items() for t, o in rels}
for a, t, b in sorted(pares ^ set(setas)):
    confere('índice: setas do diagrama', False, f'README.md: ADR-{a} {t} ADR-{b} ' + ('falta no diagrama' if (a, t, b) in pares else 'não está nos metadados'))
confere('índice: setas do diagrama', len(setas) == len(set(setas)), 'README.md: seta repetida no diagrama')
for alvo in re.findall(r'\]\(([^)]*)\)', readme):
    confere('índice: links', os.path.isfile(f'{PASTA}/{alvo}'), f'README.md: link não resolve na pasta: {alvo}')
confere('índice: sem URL do desafio', 'github.com' not in readme, 'README.md: traz URL do GitHub')
evidencias('README.md', readme.replace(mermaid, ''))

# HLD: retrato do HEAD. Caminho entre crases tem de estar na árvore do HEAD; ter só histórico não basta
HLD = sys.argv[2] if len(sys.argv) > 2 else 'docs/HLD.md'
SECOES_HLD = ['Objetivo técnico', 'Arquitetura geral', 'Componentes', 'Fluxo de requisição', 'Modelo de dados',
              'Interfaces públicas', 'Escalabilidade', 'Segurança', 'Observabilidade', 'Riscos']
# o que deixou de existir: só pode aparecer dentro do endereço de um link para ADR (o nome do arquivo da ADR-007 traz "vps")
EXTINTOS = (r'(?i)definirschematenant|mailhog|\bminio\b|meilisearch|\bscout\b|x-clinica|\bjwt\b|graphql|tenants:(migrate|criar)'
            r'|clinica_<|\bscripts/|storage/app/anexos|storage/framework/sessions|lembretes:enviar|supervisor|\bvps\b|\bsmtp\b'
            r'|schemas? por clínica|schemas? de clínica|canal de e-mail|lembretes? por e-mail|disco local|sess(ão|ões) em arquivo'
            r'|microsserviço|react native')
hld = open(HLD, encoding='utf-8').read() if os.path.exists(HLD) else ''
confere('hld: existe', hld, f'{HLD}: não existe')
if hld:
    diagrama = (re.findall(r'```mermaid\n(.*?)```', hld, re.S) + [''])[0]  # o primeiro bloco Mermaid é o dos contêineres
    prosa = re.sub(r'```.*?```', '', hld, flags=re.S)
    titulos = re.findall(r'^#+ (.*)$', prosa, re.M)
    confere('hld: seções', re.findall(r'^## (.*)$', prosa, re.M) == SECOES_HLD, 'HLD: os títulos "## " não são, em ordem, as dez seções')
    compose, composer = open('docker-compose.yml', encoding='utf-8').read(), open('composer.json', encoding='utf-8').read()
    imagens = re.findall(r'image: (\S+)', compose)
    servicos = re.findall(r'^  ([\w-]+):\s*$', compose.split('\nservices:')[1].split('\nvolumes:')[0], re.M)
    for sv in servicos:
        confere('hld: serviços do compose', f'`{sv}`' in prosa and re.search(r'^\s*%s[\[(]' % sv, diagrama, re.M), f'HLD: serviço {sv} do compose falta no texto ou não é nó do diagrama de contêineres')
    for im in imagens:
        confere('hld: serviços do compose', f'`{im}`' in prosa, f'HLD: imagem {im} do compose não aparece')
    # com barra e sem ser caminho: só imagem do compose e pacote do composer.json; rota começa com barra
    fora = set(imagens) | set(re.findall(r'"([\w.-]+/[\w.-]+)":', composer))
    for t in sorted({t for t in re.findall(r'`([^`]+)`', prosa) if not re.search(r'\s', t)}):
        if t.startswith('/') or t in fora or not ('/' in t or re.search(r'\.(php|md|json|ya?ml|sh|conf|ini|sql|xml|example|lock|py|puml|css)(:|$)', t)):
            continue
        c = re.sub(r':\d+$', '', t).rstrip('/')
        confere('hld: caminhos no HEAD', git('ls-tree', 'HEAD', '--', c).stdout.strip(), f'HLD: {t} não é caminho (ou caminho:linha) da árvore do HEAD')
    for h in sorted(set(re.findall(r'`([0-9a-f]{7,40})`', prosa))):
        confere('hashes', git('cat-file', '-e', h + '^{commit}').returncode == 0, f'HLD: hash {h} não é um commit do repositório')
    referencias('HLD', prosa)
    ancoras = {re.sub(r'[^\w\- ]', '', t.lower()).replace(' ', '-') for t in titulos}
    for alvo in re.findall(r'\]\(([^)]*)\)', prosa):
        ok = alvo[1:] in ancoras if alvo.startswith('#') else os.path.isfile(os.path.join(os.path.dirname(HLD), alvo))
        confere('hld: links', ok, f'HLD: link não resolve: {alvo}')
    # toda ADR Accepted é linkada; a que não está em vigor (Superseded) não é
    # link direto com qualquer caminho até o arquivo da ADR, ou definição de link por referência ([rótulo]: destino)
    linkadas = set(re.findall(r'(?:\]\(|^\[[^\]]+\]:\s*)[^)\s]*ADR-(\d{3})-', prosa, re.M))
    for num, (status, _) in meta.items():
        confere('hld: ADRs vigentes', (num in linkadas) == (status == 'Accepted'), f'HLD: ADR-{num} ({status}) ' + ('linkada como atual' if num in linkadas else 'sem link'))
    for i, l in enumerate(hld.split('\n'), 1):
        m = re.search(EXTINTOS, re.sub(r'\]\((?:\./)?adrs/ADR-[^)]*\)', '', l))
        confere('hld: nada extinto como atual', not m, f'HLD linha {i}: "{m and m.group(0)}" aparece no texto; o que deixou de existir fica nas ADRs')
    confere('hld: sem URL do desafio', 'github.com' not in hld, 'HLD: traz URL do GitHub')

for nome, n in feitos.items():
    print(f'{nome}: {n} conferidos, {sum(e.startswith(f"[{nome}]") for e in erros)} falhas')
print('\n'.join(erros) or 'SEM FALHAS')
sys.exit(1 if erros else 0)
