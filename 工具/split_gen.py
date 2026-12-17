# 版式各异的几份宗门讲义的拆页（用户 12-16 定：现有的宗门讲义都照永嘉集的样子拆）。
# 传心法要带读讲义、宛陵录带读、顿悟要门带读、佛法要领茶话研读，四份各是一种版式，用 CFG 说明各自的
#   home：只放在讲义首页的块（封面、规划图），unit：一讲一块（带 id），tail：紧跟在一讲后面、算这一讲的块，
#   toc：整本的目录（每页都留，标出当前一讲）。
# 拆法不动原稿的结构：每一页都是整本原稿，只把不属于这一页的块拿掉；正文里散落的 <style> 统统挪进页头，
# 页内锚点改到所在的页，再补上前后翻页。
# 传心法要·喝茶细读（51K）、功勋五位颂（28K）本来就轻，不拆。
import re

# 目录横排放不下时，把当前一讲滚到看得见的地方
CENTER = ('<script>try{document.querySelectorAll("nav a[aria-current]").forEach(function(a){var p=a.parentElement;'
          'while(p&&p!==document.body&&p.scrollWidth<=p.clientWidth+2)p=p.parentElement;'
          'if(p&&p!==document.body)p.scrollLeft+=a.getBoundingClientRect().left-p.getBoundingClientRect().left-p.clientWidth/2+a.offsetWidth/2})}catch(e){}</script>')

from split import E, href_for, _relink
import side as SD

# 左侧目录（用户 12-17 定，照永嘉集）：grp 是规划图里分组的标题（其后的各讲归这一组），没有分组的用 groups 手写（组名, 讲数）；
# ltoc 是原稿每讲自带的“本讲目录”，并进左侧目录当前一讲底下，原处用 hide 藏掉
CFG = {
    'chuanxin': dict(home=[r'<header class="hero pad">'], unit=r'<section class="lec" id="(l\d+)">', grp=r'<div class="pian">\s*<h3>',
                     ltoc=r'<nav class="toc"[^>]*>',
                     hide='.grid>.toc{display:none!important}@media(min-width:1080px){.grid{grid-template-columns:minmax(0,720px)!important}}'),
    'wanling': dict(home=[r'<header class="band hero">', r'<section class="band plan" id="plan">'],
                    unit=r'<section class="band lecture" id="(l\d+)">', tail=r'<section class="band end" id="l\d+-end">',
                    groups=[('问答 · 第一至八节', 5), ('上堂 · 第九、十节', 3)],
                    ltoc=r'<aside class="toc">', hide='.lec>.toc{display:none!important}'),
    'dunwu': dict(home=[r'<header class="band hero">', r'<section class="band map" id="plan">'],
                  unit=r'<article class="read" id="(l\d+)">', tail=r'<section class="end"(?: id="review")?>',
                  groups=[('前五讲 · 立根本', 5), ('中五讲 · 名相归心', 5), ('末两讲 · 收口', 2)]),
    'fofa': dict(home=[r'<header class="cover band" id="top">', r'<section class="plan band" id="plan">'],
                 unit=r'<article class="ke-wen" id="(L\d+)">', toc=r'<nav class="dh"[^>]*>', grp=r'<div class="dy">\s*<h3>'),
}

CSS = '''<style id="x-gen">
.x-gpg{box-sizing:border-box;max-width:780px;margin:48px auto 32px;padding:0 max(5vw,16px);font:15px/1.7 -apple-system,BlinkMacSystemFont,"PingFang SC","Hiragino Sans GB","Noto Sans SC","Microsoft YaHei",sans-serif;letter-spacing:.03em}
.x-gpg .x-pg{display:flex;justify-content:space-between;align-items:baseline;gap:10px 20px;padding-top:16px;border-top:1px solid #DCDAD0}
.x-gpg a{color:#252525;text-decoration:none;border-bottom:1px solid #DCDAD0;padding-bottom:1px}
.x-gpg a:hover,.x-gpg a:focus-visible{border-bottom-color:#252525}
.x-gpg .n{margin-left:auto;text-align:right}
.x-gpg .x-more{display:flex;flex-wrap:wrap;gap:10px 12px;margin:0 0 28px}
.x-gpg .x-more a{border:1px solid #252525;border-radius:99px;padding:3px 16px}
a[aria-current]{font-weight:600}
</style>'''


def _end(s, i):
    """从 s[i] 起的元素的结尾（同名标签配对）"""
    tag = re.match(r'<([a-zA-Z][a-zA-Z0-9]*)', s[i:]).group(1)
    d = 0
    for t in re.finditer(rf'<(/?){tag}\b[^>]*>', s[i:], re.I):
        d += -1 if t.group(1) else 1
        if d == 0:
            return i + t.end()
    raise ValueError(f'{tag} 不配对')


def _blocks(s, cfg):
    """→ home 块 [(起, 止)]，各讲 [(id, [(起, 止)…])]，目录 (起, 止) 或 None"""
    home = []
    for pat in cfg['home']:
        m = re.search(pat, s)
        home.append((m.start(), _end(s, m.start())))
    units = []
    for m in re.finditer(cfg['unit'], s):
        st, en = m.start(), _end(s, m.start())
        spans = [(st, en)]
        while cfg.get('tail'):
            t = re.compile(r'(?:\s|<!--.*?-->)*(' + cfg['tail'] + ')', re.S).match(s, spans[-1][1])
            if not t:
                break
            spans.append((t.start(1), _end(s, t.start(1))))
        units.append((m.group(1), spans))
    toc = None
    if cfg.get('toc'):
        m = re.search(cfg['toc'], s)
        toc = (m.start(), _end(s, m.start()))
    return home, units, toc


def _txt(x):
    import html
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', x))).strip()


def _label(s, uid, spans, toc):
    """一讲的名字：先取目录里的，没有就用这一讲的 h2（『第一讲　某某』→『第一讲 · 某某』）"""
    if toc:
        a = re.search(rf'<a href="#{uid}">(.*?)</a>', s[toc[0]:toc[1]], re.S)
        if a:
            return re.sub(r'\s+', ' · ', _txt(a.group(1)), count=1)
    h2 = re.search(r'<h2\b[^>]*>(.*?)</h2>', s[spans[0][0]:spans[0][1]], re.S)
    t = _txt(h2.group(1)) if h2 else uid
    return re.sub(r'^(第[一二三四五六七八九十]+讲)\s*', r'\1 · ', t, count=1)


def _short(t):
    t = re.split(r'[：:]', t)[0]
    if len(t) <= 12:
        return t
    return t.split(' · ')[0] if ' · ' in t else t[:10] + '…'


def _pager(prev, nxt):
    a = f'<a class="p" href="{prev[0]}.html">← {E(_short(prev[1]))}</a>' if prev else '<span></span>'
    b = f'<a class="n" href="{nxt[0]}.html">{E(_short(nxt[1]))} →</a>' if nxt else ''
    return f'<nav class="x-pg" aria-label="翻页">{a}{b}</nav>'


def _cut(s, spans):
    """把这些区段从 s 里拿掉"""
    out, pos = [], 0
    for a, b in sorted(spans):
        out.append(s[pos:a])
        pos = b
    out.append(s[pos:])
    return ''.join(out)


def idmap(s, P, extra=None):
    cfg = CFG[P]
    home, units, toc = _blocks(s, cfg)
    m = {}
    for a, b in home:
        for x in re.findall(r'\bid="([^"]+)"', s[a:b]):
            m.setdefault(x, (f'{P}-jiang', False))
    for uid, spans in units:
        pg = f'{P}-{int(re.sub(r"\D", "", uid)):02d}'
        m[uid] = (pg, True)
        for a, b in spans:
            for x in re.findall(r'\bid="([^"]+)"', s[a:b]):
                m.setdefault(x, (pg, False))
    m.update(extra or {})
    return m


def _groups(s, P, cfg, home, seq, yw):
    """左侧目录的分组：[开讲之前] + 各组各讲 + [原文]"""
    lec = [(u[0], pg, t) for pg, t, u in seq if u]
    order = []  # (组名, [uid…])
    if cfg.get('grp'):
        hs = ''.join(s[a:b] for a, b in home)
        for x in re.finditer(cfg['grp'] + r'(.*?)</h3>|href="#((?:l|L)\d+)"', hs, re.S):
            if x.group(2) is None:
                t = _txt(re.sub(r'<(span|small)\b.*?</\1>', '', x.group(1), flags=re.S))  # 『上篇　直说一心』→『上篇 · 直说一心』
                order.append((t if '·' in t else t.replace(' ', ' · '), []))
            elif order and x.group(2) not in order[-1][1]:
                order[-1][1].append(x.group(2))
    elif cfg.get('groups'):
        i = 0
        for t, n in cfg['groups']:
            order.append((t, [u for u, _, _ in lec[i:i + n]]))
            i += n
    got = {u for _, us in order for u in us}
    if not order or got != {u for u, _, _ in lec}:  # 分组对不上就不分组
        if order:
            print(f'  {P}: 目录分组对不上，不分组')
        order = [('讲义', [u for u, _, _ in lec])]
    where = {u: (pg, t) for u, pg, t in lec}
    groups = [dict(t=None, items=[dict(href=f'{P}-jiang.html', k='开讲之前', t='课程规划')])]
    for t, us in order:
        groups.append(dict(t=t, href=f'{where[us[0]][0]}.html',
                           items=[dict(zip(('k', 't'), SD.kt(where[u][1])), href=f'{where[u][0]}.html', uid=u) for u in us]))
    groups.append(dict(t='附录', items=[dict(href=f'{yw[0][0]}.html', k='原文',
                                            t=f'原文目录 · {len(yw) - 1} 篇' if len(yw) > 1 else yw[0][1])]))
    return groups


def _ltoc(s, spans, cfg, m, pg):
    """原稿这一讲自带的“本讲目录” → 左侧目录当前一讲底下的小标题 [(锚点, 文字, 层级)]"""
    if not cfg.get('ltoc'):
        return []
    for a, b in spans:
        x = re.search(cfg['ltoc'], s[a:b])
        if x:
            st = a + x.start()
            t = s[st:_end(s, st)]
            return [(h, _txt(tx).replace('\u3000', ' '), 1 if 'sub' in (c or '') else 0)
                    for c, h, tx in re.findall(r'<a(?: class="([^"]*)")? href="#([^"]+)">(.*?)</a>', t, re.S)
                    if m.get(h, (None,))[0] == pg]
    return []


def split(s, P, book, yw, yw_extra=None):
    """→ [(slug, 标题, 页面 html, 计字数否)]；yw：原文页 [(slug, 标题, body)]，body 里的 <!--PG--> 换成翻页"""
    cfg = CFG[P]
    # 正文里散落的样式挪进页头
    styles = []
    bi = re.search(r'<body[^>]*>', s).end()
    def grab(x):
        styles.append(x.group(0))
        return ''
    s = s[:bi] + re.sub(r'<style\b[^>]*>.*?</style>', grab, s[bi:], flags=re.S)
    head_add = ''.join(styles) + CSS + SD.HEAD + (f'<style id="x-gen-hide">{cfg["hide"]}</style>' if cfg.get('hide') else '')
    s = s.replace('</head>', head_add + '</head>', 1) if re.search(r'</head>', s[:bi]) else s[:bi] + head_add + s[bi:]

    home, units, toc = _blocks(s, cfg)
    m = idmap(s, P, yw_extra)
    short = book.split(' · ')[0]
    ytitle = '原文' if len(yw) == 1 else f'原文 · {len(yw) - 1} 篇'
    seq = [(f'{P}-jiang', '课程地图', None)]
    for uid, spans in units:
        seq.append((f'{P}-{int(re.sub(r"[^0-9]", "", uid)):02d}', _label(s, uid, spans, toc), (uid, spans)))
    all_units = [sp for _, sps in units for sp in sps]
    groups = _groups(s, P, cfg, home, seq, yw)

    out = []
    for k, (pg, t, u) in enumerate(seq):
        prev = seq[k - 1][:2] if k else (P, short)
        nx = seq[k + 1][:2] if k + 1 < len(seq) else (yw[0][0], ytitle)
        more = f'<p class="x-more"><a href="{yw[0][0]}.html">{E(ytitle)}</a></p>' if u is None else ''
        pgr = f'<!--nav--><div class="x-gpg">{more}{_pager(prev, nx)}</div><!--/nav-->'
        if u is None:
            keep_end = max(b for _, b in home)
            drop = list(all_units)
        else:
            keep_end = u[1][-1][1]
            drop = list(home) + [sp for sp in all_units if sp not in u[1]]
        doc = s[:keep_end] + '\x00PG\x00' + s[keep_end:]  # 先占位，再拿掉别的块（拿掉的都不跨这个位置）
        shift = len('\x00PG\x00')
        drop = [(a + (shift if a >= keep_end else 0), b + (shift if b > keep_end else 0)) for a, b in drop]
        doc = _cut(doc, drop)
        if toc:
            ts = doc.index(s[toc[0]:toc[0] + 40])
            te = _end(doc, ts)
            tt = doc[ts:te]
            if u:
                tt = tt.replace(f'<a href="#{u[0]}">', f'<a class="on" aria-current="page" href="#{u[0]}">', 1)
            doc = doc[:ts] + '<!--nav-->' + tt + '<!--/nav-->' + doc[te:]
        if k + 1 < len(seq):  # 页脚每页都留，字数只在最后一讲那页算一次
            doc = re.sub(r'<footer\b.*?</footer>', lambda x: '<!--nav-->' + x.group(0) + '<!--/nav-->', doc, flags=re.S)
        b0 = re.search(r'<body[^>]*>', doc).end()
        for g in groups:
            for it in g['items']:
                it['sub'] = _ltoc(s, u[1], cfg, m, pg) if u and it.get('uid') == u[0] else []
        doc = doc[:b0] + '<!--nav-->' + SD.render(groups, pg) + '<!--/nav-->' + _relink(doc[b0:], m, pg)
        doc = doc.replace('\x00PG\x00', pgr)
        if u is not None:  # 讲义页没有封面，原稿脚本里找封面元素的，找不到就跳过
            doc = re.sub(r'<script>(?!try\{)(.*?)</script>', lambda x: '<script>try{' + x.group(1) + '\n}catch(e){}</script>', doc, flags=re.S)
        if toc and u is not None:
            i = doc.rindex('</body>') if '</body>' in doc else len(doc)
            doc = doc[:i] + CENTER + doc[i:]
        out.append((pg, t, doc, True))

    # 原文页：原稿的页头和样式，正文换成原文
    b0 = re.search(r'<body[^>]*>', s)
    tail = s[s.rindex('</body>'):] if '</body>' in s else '</body></html>'
    yg = SD.yw_groups(P, yw, [(f'{P}-jiang.html', '回到讲义', '课程规划')])
    for k, (pg, t, b) in enumerate(x[:3] for x in yw):
        prev = yw[k - 1][:2] if k else (P, short)
        nx = yw[k + 1][:2] if k + 1 < len(yw) else None
        b = b.replace('<!--PG-->', '<!--nav-->' + _pager(prev, nx) + '<!--/nav-->')
        doc = s[:b0.end()] + '<!--nav-->' + SD.render(yg, pg) + '<!--/nav-->\n' + b + '\n' + tail
        out.append((pg, t, doc, False))
    return out
