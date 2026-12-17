# 正式网站构建的最后一步：python3 -I localize.py <out>
# 样站（Claude artifact）文件数有限，字体走 Google、马赛克图写进页面；正式网站改成全部放在本站：
# 1. 页面里所有 Google 字体（网站自己的思源宋体，和讲义各自用的马善政、霞鹜文楷之类）下载到 fonts/，
#    照 Google 的分片存（浏览器只下载用到的字），链接改成相对路径。国内打不开 Google，这样国内能加载，断网也能看。
#    下载过的放在本脚本旁的 fonts/ 里（连同 fonts.json 记录每款字要了哪些字重），下次构建直接拷，不重复下载。
# 2. 样站用的 <meta name="claude:search"> 改成普通网页的 <meta name="description">。
# 3. 报告还指向站外的资源（样式、脚本、图片、字体），和双击打开时会失效的链接（以 / 开头、以 / 结尾）。
# 字体许可：Google Fonts 上的中文字体都是 SIL Open Font License，每款字的 OFL.txt 放在它自己的目录里，随站发布。
import json, os, re, shutil, sys, urllib.parse, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, 'fonts')
OUT = sys.argv[1]
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36'

LINK = re.compile(r'<link\b[^>]*\bhref="(https://fonts\.googleapis\.com/css2?\?[^"]+)"[^>]*>\s*')
PRE = re.compile(r'<link\b[^>]*\brel="preconnect"[^>]*\bhref="https://fonts\.(?:googleapis|gstatic)\.com"[^>]*>\s*')
META = re.compile(r'<meta name="claude:search" content=')


def slug(fam):
    return re.sub(r'[^a-z0-9]+', '-', fam.lower()).strip('-')


def families(url):
    """css2?family=A:wght@500;700&family=B → {'A': {500, 700}, 'B': {400}}"""
    q = urllib.parse.parse_qs(urllib.parse.urlparse(url.replace('&amp;', '&')).query)
    out = {}
    for f in q.get('family', []):
        name, _, spec = f.partition(':')
        ws = set()
        if spec.startswith('wght@'):
            for w in spec[5:].split(';'):
                if '..' in w:
                    a, b = map(int, w.split('..'))
                    ws |= {a, b}
                else:
                    ws.add(int(w))
        elif spec:
            print(f'  ! 不认识的字体参数，按常规字重下载：{f}')
        out[name] = ws or {400}
    return out


def get(url, path=None):
    req = urllib.request.Request(url, headers={'User-Agent': UA})
    data = urllib.request.urlopen(req, timeout=60).read()
    if path:
        open(path, 'wb').write(data)
    return data


def fetch(fam, weights):
    """下载一款字：Google 的 css 里每个分片一个 @font-face；同一文件给几个字重的（可变字体）合成一条，写成 font-weight: 小 大。"""
    s = slug(fam)
    ws = sorted(weights)
    q = urllib.parse.quote_plus(fam) + (':wght@' + ';'.join(map(str, ws)) if ws != [400] else '')
    try:
        css = get(f'https://fonts.googleapis.com/css2?family={q}&display=swap').decode()
    except urllib.error.HTTPError:  # 要的字重这款字没有：只取它有的
        print(f'  ! {fam} 没有字重 {ws}，改取默认字重')
        css = get(f'https://fonts.googleapis.com/css2?family={urllib.parse.quote_plus(fam)}&display=swap').decode()
    faces = {}
    for body in re.findall(r'@font-face\s*\{(.*?)\}', css, re.S):
        url = re.search(r'url\((https://[^)]+)\)', body).group(1)
        w = int(re.search(r'font-weight:\s*(\d+)', body).group(1))
        st = re.search(r'font-style:\s*(\w+)', body).group(1)
        rng = re.search(r'unicode-range:\s*([^;]+);', body)
        k = (url, st)
        if k not in faces:
            faces[k] = [w, w, rng.group(1).replace(', ', ',') if rng else None]
        faces[k][0] = min(faces[k][0], w)
        faces[k][1] = max(faces[k][1], w)
    d = os.path.join(CACHE, s)
    shutil.rmtree(d, ignore_errors=True)
    os.makedirs(d)
    try:  # 每款字的许可证（含版权行）跟字放在一起
        get(f'https://raw.githubusercontent.com/google/fonts/main/ofl/{fam.lower().replace(" ", "")}/OFL.txt', os.path.join(d, 'OFL.txt'))
    except urllib.error.HTTPError:
        print(f'  ! 没找到 {fam} 的 OFL.txt，记得手动补')
    lines = [f'/* {fam}，SIL Open Font License 1.1（见 {s}/OFL.txt）。照 Google Fonts 的分片放在本站，浏览器只下载页面上用到的字。 */']
    for i, ((url, st), (lo, hi, rng)) in enumerate(faces.items()):
        fn = f'{i:03d}.woff2'
        get(url, os.path.join(d, fn))
        w = f'{lo}' if lo == hi else f'{lo} {hi}'
        r = f';unicode-range:{rng}' if rng else ''
        lines.append(f"@font-face{{font-family:'{fam}';font-style:{st};font-weight:{w};font-display:swap;"
                     f"src:url({s}/{fn}) format('woff2'){r}}}")
    open(os.path.join(CACHE, s + '.css'), 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
    print(f'  下载 {fam}（{"、".join(map(str, ws))}）：{len(faces)} 个分片')


pages = []
for r, _, fs in os.walk(OUT):
    pages += [os.path.join(r, f) for f in fs if f.endswith('.html')]

# 先数全站每款字要哪些字重，缺的才下载
need = {}
for p in pages:
    for url in LINK.findall(open(p, encoding='utf-8').read()):
        for fam, ws in families(url).items():
            need.setdefault(fam, set()).update(ws)
os.makedirs(CACHE, exist_ok=True)
mf = os.path.join(CACHE, 'fonts.json')
have = json.load(open(mf, encoding='utf-8')) if os.path.exists(mf) else {}
for fam, ws in sorted(need.items()):
    old = set(have.get(fam, []))
    if not ws <= old or not os.path.exists(os.path.join(CACHE, slug(fam) + '.css')):
        fetch(fam, ws | old)
        have[fam] = sorted(ws | old)
json.dump(have, open(mf, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

# 改页面
ext = {}
bad = {}
for p in pages:
    s = open(p, encoding='utf-8').read()
    up = '../' * os.path.relpath(p, OUT).count(os.sep)

    def local(m):
        return ''.join(f'<link href="{up}fonts/{slug(f)}.css" rel="stylesheet">\n' for f in families(m.group(1)))
    t = PRE.sub('', s)
    t = LINK.sub(local, t)
    t = META.sub('<meta name="description" content=', t)
    if t != s:
        open(p, 'w', encoding='utf-8').write(t)
    rel = os.path.relpath(p, OUT)
    for u in re.findall(r'<(?:link|script|img|source|iframe)\b[^>]*\b(?:href|src)="(https?:[^"]+)"', t):
        ext.setdefault(urllib.parse.urlparse(u).netloc, set()).add(rel)
    for u in re.findall(r'url\((["\']?)(https?:[^)"\']+)\1\)', t):
        ext.setdefault(urllib.parse.urlparse(u[1]).netloc, set()).add(rel)
    for u in re.findall(r'\b(?:href|src)="([^"#?:]*)"', t):
        if u.startswith('/') or (u.endswith('/') and u):
            bad.setdefault(u, set()).add(rel)

# 拷字体（只拷这次用到的）
dst = os.path.join(OUT, 'fonts')
shutil.rmtree(dst, ignore_errors=True)
os.makedirs(dst)
for fam in need:
    s = slug(fam)
    shutil.copy(os.path.join(CACHE, s + '.css'), dst)
    shutil.copytree(os.path.join(CACHE, s), os.path.join(dst, s))

n = sum(len(fs) for _, _, fs in os.walk(dst))
print(f'localize: {len(pages)} 页；字体 {len(need)} 款（{"、".join(sorted(need))}），fonts/ 共 {n} 个文件')
for host, ps in sorted(ext.items()):
    print(f'  站外资源 {host}：{len(ps)} 页，如 {sorted(ps)[0]}')
for u, ps in sorted(bad.items()):
    print(f'  双击打开会失效的链接 {u}：{len(ps)} 页，如 {sorted(ps)[0]}')
