#!/usr/bin/env python3
"""Confere as ADRs como o avaliador: python3 docs/adrs/verifica-adrs.py (da raiz do repositório).

Confere também o índice (README.md da mesma pasta): linha do tempo igual ao título e aos metadados
de cada ADR, setas do diagrama Mermaid iguais às relações dos metadados, links e evidências.
E o HLD (docs/HLD.md, ou o segundo argumento): as dez seções em ordem, caminhos que existem na árvore
do HEAD, `arquivo:linha`, links, ADRs vigentes linkadas, serviços do compose e termos do que deixou
de existir (lista fixa em EXTINTOS; o que não está nela, o script não pega).
E os diagramas C4 (docs/c4, ou o terceiro argumento): um .puml por nível com a biblioteca C4 do nível,
só os três arquivos na pasta, containers do C2 iguais aos serviços do compose, versões das imagens,
tecnologia em toda relação do C2, pontas das relações declaradas, termos extintos, caminhos na árvore do HEAD e nomes iguais entre os três níveis. Não
compila os diagramas (não exige Java); isso é o comando do avaliador, à parte:
java -jar plantuml.jar -checkonly "docs/c4/*.puml" (tem de terminar com código 0).
E o README da raiz (README.md, ou o quarto argumento): não é o enunciado, os títulos são os de
SECOES_README e SUB_PROMPTS, o mapa da entrega tem uma linha por parte e a ordem de leitura, cada bloco
de prompt ou de brief está igual na seção correspondente do diário, os totais de erros são os do
diário, links, caminhos, hashes, `arquivo:linha` e citações. Não confere se as frases do README dizem
o que o diário diz: isso é leitura.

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


def hashes(nome, txt):
    """Confere e devolve os hashes de um texto."""
    # entre crases, todo hexadecimal (há hashes só de dígitos); fora delas, só o que mistura letra e dígito
    hs = set(re.findall(r'`([0-9a-f]{7,40})`', txt))
    hs |= set(re.findall(r'(?<![\w/.-])(?=[0-9a-f]*[a-f])(?=[0-9a-f]*\d)[0-9a-f]{7,40}(?![\w-]|\.\w)', txt))
    for h in sorted(hs):
        confere('hashes', git('cat-file', '-e', h + '^{commit}').returncode == 0, f'{nome}: hash {h} não é um commit do repositório')
    return hs


def caminhos_head(rotulo, nome, prosa, fora):
    """Todo texto entre crases, sem espaço, com barra ou extensão de arquivo é caminho (ou caminho:linha) da árvore do HEAD."""
    for t in sorted({t for t in re.findall(r'`([^`]+)`', prosa) if not re.search(r'\s', t)}):
        if t.startswith('/') or t in fora or not ('/' in t or re.search(r'\.(php|md|json|ya?ml|sh|conf|ini|sql|xml|example|lock|py|puml|css)(:|$)', t)):
            continue
        c = re.sub(r':\d+$', '', t).rstrip('/')
        confere(f'{rotulo}: caminhos no HEAD', git('ls-tree', 'HEAD', '--', c).stdout.strip(), f'{nome}: {t} não é caminho (ou caminho:linha) da árvore do HEAD')


def ancoras(txt):
    """Âncoras que o GitHub gera para os títulos de um Markdown."""
    return {re.sub(r'[^\w\- ]', '', t.lower()).replace(' ', '-') for t in re.findall(r'^#+ (.*)$', re.sub(r'```.*?```', '', txt, flags=re.S), re.M)}


def evidencias(nome, txt):
    """Hashes e caminhos de um texto, mais o que referencias() confere."""
    confere('tem hash e caminho', hashes(nome, txt), f'{nome}: nenhum hash citado')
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
compose, composer = open('docker-compose.yml', encoding='utf-8').read(), open('composer.json', encoding='utf-8').read()
imagens = re.findall(r'image: (\S+)', compose)
servicos = re.findall(r'^  ([\w-]+):\s*$', compose.split('\nservices:')[1].split('\nvolumes:')[0], re.M)
# com barra e sem ser caminho: só imagem do compose e pacote do composer.json; rota começa com barra
fora = set(imagens) | set(re.findall(r'"([\w.-]+/[\w.-]+)":', composer))
if hld:
    diagrama = (re.findall(r'```mermaid\n(.*?)```', hld, re.S) + [''])[0]  # o primeiro bloco Mermaid é o dos contêineres
    prosa = re.sub(r'```.*?```', '', hld, flags=re.S)
    confere('hld: seções', re.findall(r'^## (.*)$', prosa, re.M) == SECOES_HLD, 'HLD: os títulos "## " não são, em ordem, as dez seções')
    for sv in servicos:
        confere('hld: serviços do compose', f'`{sv}`' in prosa and re.search(r'^\s*%s[\[(]' % sv, diagrama, re.M), f'HLD: serviço {sv} do compose falta no texto ou não é nó do diagrama de contêineres')
    for im in imagens:
        confere('hld: serviços do compose', f'`{im}`' in prosa, f'HLD: imagem {im} do compose não aparece')
    caminhos_head('hld', 'HLD', prosa, fora)
    for h in sorted(set(re.findall(r'`([0-9a-f]{7,40})`', prosa))):
        confere('hashes', git('cat-file', '-e', h + '^{commit}').returncode == 0, f'HLD: hash {h} não é um commit do repositório')
    referencias('HLD', prosa)
    for alvo in re.findall(r'\]\(([^)]*)\)', prosa):
        ok = alvo[1:] in ancoras(hld) if alvo.startswith('#') else os.path.isfile(os.path.join(os.path.dirname(HLD), alvo))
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

# C4: um .puml por nível, lidos como texto (compilar é com o -checkonly do avaliador, ver o cabeçalho)
C4 = sys.argv[3] if len(sys.argv) > 3 else 'docs/c4'
# shortcut: só enxerga caminho que começa por uma destas pastas ou é um destes arquivos da raiz; ampliar se os diagramas citarem outros
CAMINHO_C4 = r'(?<![\w/.-])(?:(?:app|config|routes|resources|docker|database|public|tests|docs|contexto)/[\w./-]*[\w/]|docker-compose\.yml|\.env\.example|composer\.json)'


def elementos(txt, macro):
    """{alias: nome} dos elementos de um diagrama cujo macro casa com a expressão."""
    return dict(re.findall(r'^\s*(?:%s)\((\w+),\s*"([^"]*)"' % macro, txt, re.M))


pumls, c4 = glob.glob(C4 + '/*.puml'), {}
visiveis = [f for f in os.listdir(C4) if not f.startswith('.')] if os.path.isdir(C4) else []  # .DS_Store não conta
confere('c4: um arquivo por nível', len(pumls) == 3 == len(visiveis), f'{C4}: {len(pumls)} arquivos .puml e {len(visiveis)} entradas visíveis (esperado 3 e 3)')
rastreados = git('ls-files', '--', C4)  # fora do repositório (cópia de teste) o git recusa e a conferência não se aplica
confere('c4: um arquivo por nível', rastreados.returncode or sorted(rastreados.stdout.split()) == sorted(pumls), f'{C4}: o git rastreia {rastreados.stdout.split()}, não só os três .puml')
# versão de cada produto: imagens do compose e do Dockerfile (nginx:1.27.5-alpine dá nginx 1.27.5) e o Laravel do composer.lock
versoes = dict(re.findall(r'([\w-]+):(\d[\d.]*\d)', ' '.join(imagens + re.findall(r'^FROM (\S+)', open('docker/Dockerfile', encoding='utf-8').read(), re.M))))
versoes['laravel'] = ''.join(re.findall(r'"name": "laravel/framework",\s*"version": "v?([\d.]+)"', open('composer.lock', encoding='utf-8').read()))
PRODUTOS = {'nginx': 'nginx', 'postgresql': 'postgres', 'postgres': 'postgres', 'redis': 'redis', 's3mock': 's3mock', 'php': 'php', 'laravel': 'laravel'}
for n, lib in (('1', 'C4_Context'), ('2', 'C4_Container'), ('3', 'C4_Component')):
    arqs = [a for a in pumls if re.search(r'(?<![a-z0-9])c%s\.puml$' % n, a)]
    confere('c4: um arquivo por nível', len(arqs) == 1, f'{C4}: {len(arqs)} arquivos com c{n} no nome')
    c4[n] = txt = open(arqs[0], encoding='utf-8').read() if arqs else ''
    confere('c4: biblioteca do nível', re.search(r'^!include\w*\s+\S*\b%s\b' % lib, txt, re.M), f'C{n}: falta o !include de {lib}')
    todos = elementos(txt, r'\w+')
    # o número logo depois do nome de um produto é a versão dele ou o começo dela (8.2 de 8.2.34); outros números não são lidos
    # shortcut: só os produtos de PRODUTOS, e só na tecnologia dos containers; produto com outro nome ou versão na descrição não é visto
    for tec in re.findall(r'^\s*Container\w*\(\w+,\s*"[^"]*",\s*"([^"]*)"', txt, re.M):
        for prod, v in re.findall(r'(?i)\b(%s)\s+(\d+(?:\.\d+)*)' % '|'.join(PRODUTOS), tec):
            certa = versoes.get(PRODUTOS[prod.lower()], '')
            confere('c4: versões das imagens', (certa + '.').startswith(v + '.'), f'C{n}: {prod} {v} em "{tec}"; a versão é {certa}')
    # shortcut: a forma toda nomeada (Rel(a, b, $label="x", $techn="y")) é recusada; os diagramas usam a posicional
    for args in re.findall(r"^\s*(?:Bi)?Rel(?:_\w+)?\((.*?)\)\s*(?:'.*)?$", txt, re.M):
        # tecnologia: o segundo texto posicional ou um $techn="..."; os outros argumentos nomeados não contam
        pontas, textos = re.findall(r'\w+', args.split('"')[0])[:2], re.findall(r'"([^"]*)"', re.sub(r'\$\w+="[^"]*"', '', args))
        textos = textos[:1] + (textos[1:2] or re.findall(r'\$techn="([^"]*)"', args))
        confere('c4: pontas das relações', len(pontas) == 2 and all(a in todos for a in pontas), f'C{n}: relação com ponta não declarada: {args[:60]}')
        if n == '2':
            confere('c4: tecnologia nas relações do C2', len(textos) >= 2 and textos[1].strip(), f'C2: relação sem tecnologia: {args[:60]}')
    for i, l in enumerate(txt.split('\n'), 1):
        # seta crua do PlantUML (app --> postgres : grava) escapa dos macros e da conferência de tecnologia
        confere('c4: tecnologia nas relações do C2', n != '2' or not re.match(r'\s*\w+\s*\S*(?:--|->|\.\.|\.>)\S*\s*\w+\s*(?::.*)?$', l), f'C2 linha {i}: seta fora dos macros Rel: {l.strip()[:60]}')
        m = re.search(EXTINTOS, l)
        confere('c4: nada extinto', not m, f'C{n} linha {i}: "{m and m.group(0)}"')
    for c in sorted(set(re.findall(CAMINHO_C4, txt))):
        confere('c4: caminhos no HEAD', git('ls-tree', 'HEAD', '--', c.rstrip('/')).stdout.strip(), f'C{n}: {c} não é caminho da árvore do HEAD')
    confere('c4: sem URL do desafio', 'github.com' not in txt, f'C{n}: traz URL do GitHub')
containers = elementos(c4['2'], r'Container(?:Db|Queue)?')
# todo macro de container do C2, externo ou não, tem de ser serviço do compose; e o serviço tem de ser container não externo
for sv in sorted(set(servicos) | set(elementos(c4['2'], r'Container(?!_Boundary)\w*'))):
    confere('c4: serviços do compose no C2', sv in servicos and containers.get(sv) == sv, f'C2: {sv} não é, ao mesmo tempo, serviço do compose e container com esse nome')
for v in sorted(set(re.findall(r':(\d[\d.]*\d)', ' '.join(imagens)))):
    confere('c4: versões das imagens', re.search(r'(?<![\d.])%s(?![\d.])' % re.escape(v), c4['2']), f'C2: falta a versão {v} de uma imagem do compose')
# pessoas e sistemas (e fronteiras de sistema): os do C2 e do C3 existem no C1 com o mesmo nome, e todos os do C1 aparecem no C2
fora_c1 = set(elementos(c4['1'], r'Person\w*|System\w*').values())
for n in '23':
    for nome in sorted(set(elementos(c4[n], r'Person\w*|System\w*').values()) - fora_c1):
        confere('c4: nomes entre os níveis', False, f'C{n}: pessoa ou sistema "{nome}" não existe no C1')
for nome in sorted(fora_c1 - set(elementos(c4['2'], r'\w+').values())):
    confere('c4: nomes entre os níveis', False, f'C1: "{nome}" não aparece no C2')
# containers citados no C3 (o da fronteira e os de fora dela) existem no C2 com o mesmo nome
for nome in sorted(set(elementos(c4['3'], r'Container\w*_Ext|Container_Boundary').values()) - set(containers.values())):
    confere('c4: nomes entre os níveis', False, f'C3: container "{nome}" não existe no C2')
confere('c4: nomes entre os níveis', elementos(c4['3'], 'Container_Boundary') and elementos(c4['3'], 'Component'), 'C3: falta a fronteira do container ou os componentes')

# README da raiz: a história do processo. O arquivo mora na raiz, então links e caminhos contam a partir dela
LEIAME = sys.argv[4] if len(sys.argv) > 4 else 'README.md'
SECOES_README = ['Onde está cada parte da entrega e ordem de leitura', 'Ferramentas de IA e o papel de cada uma', 'Como o trabalho foi organizado',
                 'Prompts', 'Erros da IA que foram pegos', 'Como conferir', 'Limites']
# subseção de prompts do README -> seção do diário onde cada bloco dela tem de estar igual, e o mínimo de blocos
SUB_PROMPTS = {'Prompts digitados por mim': ('Prompts usados', 2),
               'Briefs escritos pela sessão principal para os subagentes': ('Briefs da sessão principal para os subagentes', 1)}
leiame = open(LEIAME, encoding='utf-8').read() if os.path.exists(LEIAME) else ''
enunciado, diario = (open(f'{PASTA}/{a}', encoding='utf-8').read() for a in ('ENUNCIADO.md', 'diario-processo.md'))
blocos = lambda t: re.findall(r'^```(\w*)\n(.*?)^```$', t, re.S | re.M)  # blocos de código, em ordem: (linguagem, texto)
secao = lambda t, titulo, nivel='##': (t.split(f'\n{nivel} {titulo}\n') + [''])[1].split(f'\n{nivel} ')[0]
prosa = re.sub(r'```.*?```', '', leiame, flags=re.S)
confere('readme: não é o enunciado', leiame and leiame != enunciado and enunciado.split('\n')[0][2:] not in leiame, f'{LEIAME}: não existe ou ainda é o enunciado')
confere('readme: seções', re.findall(r'^## (.*)$', prosa, re.M) == SECOES_README and re.findall(r'^### (.*)$', prosa, re.M) == list(SUB_PROMPTS),
        'README da raiz: os títulos "## " e "### " não são, em ordem, os de SECOES_README e SUB_PROMPTS')
# mapa: uma linha de tabela por parte da entrega, os três .puml e a lista numerada da ordem de leitura
mapa = secao(leiame, SECOES_README[0])
for alvo in ['docs/adrs/README.md', 'docs/adrs/', 'docs/HLD.md', 'docs/c4/']:
    confere('readme: mapa da entrega', f'\n| `{alvo}` |' in mapa, f'README da raiz: o mapa da entrega não tem a linha de {alvo}')
for alvo in sorted('docs/c4/' + os.path.basename(a) for a in pumls):
    confere('readme: mapa da entrega', f'`{alvo}`' in mapa, f'README da raiz: o mapa da entrega não cita {alvo}')
confere('readme: mapa da entrega', len(re.findall(r'^\d+\. ', mapa.partition('Ordem sugerida de leitura')[2], re.M)) >= 5, 'README da raiz: falta a lista numerada da ordem sugerida de leitura')
# prompts: cada bloco de uma subseção está igual na seção correspondente do diário; fora das duas subseções não há bloco de prompt
prompts, vistos = secao(leiame, 'Prompts'), 0
for sub, (no_diario, minimo) in SUB_PROMPTS.items():
    daqui, la = ([b for _, b in blocos(t)] for t in (secao(prompts, sub, '###'), secao(diario, no_diario)))
    vistos += len(daqui)
    confere('readme: prompts', len(daqui) >= minimo, f'README da raiz: {len(daqui)} blocos em "{sub}" (mínimo {minimo})')
    for b in daqui:
        confere('readme: prompts', b in la, f'README da raiz: bloco de "{sub}" que não está igual em "{no_diario}" do diário: {b.strip()[:50]}')
confere('readme: prompts', vistos == len(blocos(prompts)), 'README da raiz: bloco de código na seção de prompts fora das duas subseções')
# fora da seção de prompts, bloco de código só com linguagem (comando); o bloco sem linguagem é prompt e mora na seção
confere('readme: prompts', all(lang for lang, _ in blocos(leiame.replace(prompts, ''))), 'README da raiz: bloco de código sem linguagem fora da seção de prompts')
# erros: todo total escrito é o do diário, a linha da conta de quem pegou soma o total, e pelo menos dois vêm com evidência e correção
# shortcut: todo "N erros" da prosa é lido como total do diário; se o README precisar de outro número de erros, escrever de outro jeito
n = len(re.findall(r'^### \d+\. ', diario, re.M))
totais = re.findall(r'(\d+) erros', prosa)
confere('readme: erros da IA', totais and set(totais) == {str(n)}, f'README da raiz: os totais de erros escritos são {totais}; o do diário é {n}')
conta = [[int(x) for x in re.findall(r'\b\d+\b', l)] for l in prosa.split('\n') if re.match(r'Dos \d+ erros do diário', l)]
confere('readme: erros da IA', len(conta) == 1 and sum(conta[0][1:]) == n, f'README da raiz: a linha "Dos N erros do diário" falta ou as parcelas dela não somam {n}')
confere('readme: erros da IA', min(len(re.findall(r'^- %s:' % r, prosa, re.M)) for r in ('Evidência', 'Correção')) >= 2, 'README da raiz: menos de 2 erros com "- Evidência:" e "- Correção:"')
for alvo in re.findall(r'\]\(([^)]*)\)', prosa):
    arq, _, anc = alvo.partition('#')
    # o arquivo é perguntado ao git (o disco do macOS não diferencia a caixa); link com esquema (http:) não é relativo e falha
    ok = not arq or (not re.match(r'\w+:', arq) and os.path.isfile(arq) and git('ls-tree', 'HEAD', '--', arq).stdout.startswith('100'))
    confere('readme: links', ok and (not anc or anc in ancoras(open(arq, encoding='utf-8').read() if arq else leiame)), f'README da raiz: link não resolve: {alvo}')
caminhos_head('readme', 'README da raiz', prosa, fora)
hashes('README da raiz', prosa)
referencias('README da raiz', prosa)
confere('readme: sem URL do desafio', 'github.com' not in leiame, 'README da raiz: traz URL do GitHub')

for nome, n in feitos.items():
    print(f'{nome}: {n} conferidos, {sum(e.startswith(f"[{nome}]") for e in erros)} falhas')
print('\n'.join(erros) or 'SEM FALHAS')
sys.exit(1 if erros else 0)
