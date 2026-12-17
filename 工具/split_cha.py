# 茶边细读一类讲义的拆页。用户 12-16 定：现有的宗门讲义都照永嘉集的样子拆（南师讲法专题那 8 份先不动）。
# 版式（临济、二祖、云门、道信、少室、曹山、最上乘、洞山、百丈、马祖十份）：
#   <header class="band" id="map">：书名、课程地图 ol.route（一回一格）
#   <nav class="toc">：目录（有的列全每一讲，有的只列回次；只用来取各讲短名，页面上换成 side.py 的左侧目录）
#   <main><div class="col"> 里依次是 <div class="rdiv" id="rN|sN">（回目）和 <section class="lec" id="open|preN|lN|words">
#   main 外面还有 <section class="next" id="next">（结业），最后 <footer>
# 拆法：
#   P-jiang  课程地图（每回下面列出本回各讲，点得进去）+ 开场闲话；地图下另有原文、词语表、结业的入口
#   P-NN     PER='jiang'（现用）：一讲一页，NN 是讲次；本回的回目放在每一讲的页顶，回前小叙（preN）放在本回第一讲那一页。
#            PER='hui'：一回一页（一回超过四讲再匀成几页），NN 是页序。12-16 为样站 512 个文件的上限试做过，
#            用户定仍要一讲一页，样站放不下的先整本一页（见 build.py SAMPLE_WHOLE），这个开关留着备用。
#   P-words  词语表；P-end 结业
#   原文页的内容由 build.py 给（yw_pages），这里只套外壳：一篇的直接是 P-yw，多篇的 P-yw 是目录，P-yw-NN 各篇
import re

# 目录横排放不下时，把当前一讲滚到看得见的地方
CENTER = ('<script>try{document.querySelectorAll("nav a[aria-current]").forEach(function(a){var p=a.parentElement;'
          'while(p&&p!==document.body&&p.scrollWidth<=p.clientWidth+2)p=p.parentElement;'
          'if(p&&p!==document.body)p.scrollLeft+=a.getBoundingClientRect().left-p.getBoundingClientRect().left-p.clientWidth/2+a.offsetWidth/2})}catch(e){}</script>')

from split import E, _txt, _div_end, href_for, _relink
import side as SD

PER = 'jiang'


def is_cha(s):
    return '<header class="band" id="map">' in s and '<section class="lec" id="open">' in s


def _units(s):
    """main .col 里的回目和各讲 → [(类, id, html)]；另返回 main 外的结业 section"""
    a = s.index('<div class="col">', s.index('<main'))
    b = s.index('</main>')
    out, pos = [], a + len('<div class="col">')
    for m in re.finditer(r'<div class="rdiv" id="([^"]+)">|<section class="lec" id="([^"]+)">', s[a:b]):
        st = a + m.start()
        if st < pos:  # 落在上一个单元里面的，不算
            continue
        if m.group(1):
            en = _div_end(s, st)
            out.append(('rdiv', m.group(1), s[st:en]))
        else:
            en = s.index('</section>', st) + len('</section>')
            out.append(('lec', m.group(2), s[st:en]))
        pos = en
    nx = re.search(r'<section class="next" id="next">.*?</section>', s[b:], re.S)
    return out, (nx.group(0) if nx else '')


def _plan(units):
    """→ [(页名后缀, [单元…], 回目 id, 本回第几页, 本回共几页)]：开场闲话一页，一回（或一讲）一页，词语表一页"""
    if PER == 'hui':
        return _plan_hui(units)
    return [p + (0, 1) for p in _plan_jiang(units)]


def _plan_jiang(units):
    pages, rd, pending = [], None, []
    for u in units:
        k, i, h = u
        if k == 'rdiv':
            rd, pending = u, []
        elif i == 'open':
            pages.append(('jiang', [u], None))
        elif i == 'words':
            pages.append(('words', [u], None))
        elif re.fullmatch(r'pre\d+', i):
            pending.append(u)
        elif re.fullmatch(r'l\d+', i):
            pages.append((f'{int(i[1:]):02d}', ([rd] if rd else []) + pending + [u], rd[1] if rd else None))
            pending = []
        else:
            raise ValueError(f'不认识的段落：{i}')
    return pages


MAXL = 4  # 一回超过四讲（少室六门有一门七八讲的），再匀成几页


def _plan_hui(units):
    rounds, cur, pages = [], None, []
    for u in units:
        k, i, h = u
        if k == 'rdiv':
            cur = (u, [])
            rounds.append(cur)
        elif i == 'open':  # 第一回的回目有的排在开场闲话前面，回目仍归第一回
            pages.append(('jiang', [u], None, 0, 1))
        elif i == 'words':
            pages.append(('words', [u], None, 0, 1))
            cur = None
        elif re.fullmatch(r'pre\d+|l\d+', i):
            if cur is None:
                raise ValueError(f'{i} 前面没有回目')
            cur[1].append(u)
        else:
            raise ValueError(f'不认识的段落：{i}')
    n = 0
    for rd, us in rounds:
        lec = [j for j, u in enumerate(us) if u[0] == 'lec' and re.fullmatch(r'l\d+', u[1])]
        c = -(-len(lec) // MAXL) or 1
        size = [len(lec) // c + (1 if j < len(lec) % c else 0) for j in range(c)]
        cuts, acc = [0], 0
        for z in size[:-1]:
            acc += z
            cuts.append(lec[acc])
        cuts.append(len(us))
        for j in range(c):
            n += 1
            pages.append((f'{n:02d}', [rd] + us[cuts[j]:cuts[j + 1]], rd[1], j, c))
    # 词语表放回最后（开场闲话 split() 里会挪到最前）
    return [p for p in pages if p[0] != 'words'] + [p for p in pages if p[0] == 'words']


def idmap(s, P, extra=None):
    """锚点 → (页面, 是否页面本身)。别的讲义链到 linji.html#l05 之类，也用它改链接。"""
    units, nxt = _units(s)
    m = {'map': (f'{P}-jiang', True)}
    for suf, us, rd, _, _ in _plan(units):
        pg = f'{P}-{suf}'
        for k, i, h in us:
            if k == 'rdiv' and i in m:  # 回目只认本回第一讲那一页
                continue
            whole = k == 'rdiv' or i == 'words' or (PER != 'hui' and bool(re.fullmatch(r'l\d+', i)))
            m.setdefault(i, (pg, whole))
            for x in re.findall(r'\bid="([^"]+)"', h):
                m.setdefault(x, (pg, False))
    m['next'] = (f'{P}-end', True)
    for x in re.findall(r'\bid="([^"]+)"', nxt):
        m.setdefault(x, (f'{P}-end', False))
    m.update(extra or {})
    return m


def _rlabel(h):
    sp = re.search(r'<span class="brush">(.*?)</span>', h, re.S)
    b = re.search(r'<b>(.*?)</b>', h, re.S)
    return ' · '.join(_txt(x.group(1)) for x in (sp, b) if x)


def _labels(s, units):
    """各讲的短名：先取目录里的，再取回目下的小目录，都没有就用讲次 + 标题"""
    lab = {}
    toc = re.search(r'<nav class="toc".*?</nav>', s, re.S).group(0)
    for a, t in re.findall(r'<a[^>]*href="#([^"]+)"[^>]*>(.*?)</a>', toc, re.S):
        if not re.fullmatch(r'l\d+', a) or len(_txt(t)) > 3:  # 只列回次的目录，回次链接是一个字，不要
            lab[a] = _txt(t)
    for k, i, h in units:
        if k == 'rdiv':
            lab[i] = _rlabel(h)
            for a, t in re.findall(r'<a href="#([^"]+)">(.*?)</a>', h, re.S):
                lab.setdefault(a, _txt(t))
    for k, i, h in units:
        if k == 'lec' and i not in lab:
            kk = re.search(r'<p class="kicker[^"]*">(.*?)</p>', h, re.S)
            h2 = re.search(r'<h2>(.*?)</h2>', h, re.S)
            t2 = re.split(r'[：:]', _txt(h2.group(1)))[0] if h2 else ''
            kt = _txt(kk.group(1)) if kk else ''
            lab[i] = ' · '.join(x for x in (kt, t2) if x) if re.fullmatch(r'l\d+', i) else (kt or t2)
    return lab


CSS = '''<style id="x-cha">
.x-pg{display:flex;justify-content:space-between;align-items:baseline;gap:10px 20px;margin:64px 0 8px;padding-top:18px;border-top:1px solid var(--line);font-size:15px;line-height:1.6}
.x-pg a{color:var(--ink);text-decoration:none;border-bottom:1px solid var(--line);padding-bottom:1px}
.x-pg a:hover,.x-pg a:focus-visible{color:var(--zhu);border-bottom-color:var(--zhu)}
.x-pg .n{margin-left:auto;text-align:right}
.x-endpg{max-width:740px;margin:0 auto;padding:0 max(5vw,16px) 8px}
.x-endpg .x-pg{margin-top:36px}
nav.toc a[aria-current]{color:var(--zhu);font-weight:600}
.rlinks a[aria-current]{color:var(--ink);font-weight:600;text-decoration:none}
.route .x-ls{display:flex;flex-wrap:wrap;gap:0 14px;margin:6px 0 0;font-size:13.5px;line-height:1.75}
.route .x-ls a{color:var(--bandink);text-decoration:underline;text-decoration-color:rgba(255,255,255,.28);text-underline-offset:3px}
.route .x-ls a:hover,.route .x-ls a:focus-visible{color:#e8806a;text-decoration-color:#e8806a}
.band .x-more{display:flex;flex-wrap:wrap;gap:10px 12px;margin:30px 0 0;padding:0}
.band .x-more a{color:var(--bandink);text-decoration:none;border:1px solid rgba(255,255,255,.35);border-radius:99px;padding:4px 16px;font-size:14px;line-height:1.6}
.band .x-more a:hover,.band .x-more a:focus-visible{border-color:#e8806a;color:#e8806a}
.band .x-more small{color:var(--bandsoft);font-size:12px;margin-left:6px}
</style>'''


def _short(t):
    if len(t) <= 12:
        return t
    return t.split(' · ')[0] if ' · ' in t else t[:10] + '…'


def _pager(prev, nxt):
    a = f'<a class="p" href="{prev[0]}.html">← {E(_short(prev[1]))}</a>' if prev else '<span></span>'
    b = f'<a class="n" href="{nxt[0]}.html">{E(_short(nxt[1]))} →</a>' if nxt else ''
    return f'<!--nav--><nav class="x-pg" aria-label="翻页">{a}{b}</nav><!--/nav-->'


def _mark(h, anchors):
    """原锚点落在本页的链接加 aria-current（在改链接之前做）"""
    def sub(x):
        tag = x.group(0)
        hv = re.search(r'href="#([^"]+)"', tag)
        if hv and hv.group(1) in anchors and 'aria-current' not in tag:
            return tag[:-1] + ' aria-current="page">'
        return tag
    return re.sub(r'<a\b[^>]*>', sub, h)


def split(s, P, book, yw, yw_extra=None):
    """→ [(slug, 标题, 页面 html, 计字数否)]。s 是已经改好外链的整本讲义；
    yw 是原文页 [(slug, 标题, body)]，body 里的 <!--PG--> 换成翻页；yw_extra：原文附录锚点 → (原文页, True)"""
    units, nxt = _units(s)
    plan = _plan(units)
    lab = _labels(s, units)
    m = idmap(s, P, yw_extra)
    head = s[:re.search(r'<body[^>]*>', s).start()]
    head = head.replace('</head>', CSS + SD.HEAD + '</head>', 1) if '</head>' in head else head + CSS + SD.HEAD
    band = re.search(r'<header class="band" id="map">.*?</header>', s, re.S).group(0)
    foot = [f.group(0) for f in re.finditer(r'<footer>.*?</footer>', s, re.S)][-1]
    short = book.split(' · ')[0]

    # 每一回有哪几讲
    rounds, cur = [], None
    for k, i, h in units:
        if k == 'rdiv':
            cur = (i, [])
            rounds.append(cur)
        elif cur and re.fullmatch(r'l\d+', i):
            cur[1].append(i)
    ytitle = '原文' if len(yw) == 1 else f'原文 · {len(yw) - 1} 篇'

    # 课程地图：每一回底下列出本回各讲；地图下面加原文、词语表、结业的入口
    lis = list(re.finditer(r'<li\b[^>]*>.*?</li>', band, re.S))
    if len(lis) == len(rounds):
        for li, (rid, ls) in reversed(list(zip(lis, rounds))):
            links = ''.join(f'<a href="#{l}">{E(lab[l])}</a>' for l in ls)
            new = li.group(0)[:-5] + f'<!--nav--><p class="x-ls">{links}</p><!--/nav--></li>'
            band = band[:li.start()] + new + band[li.end():]
    else:
        print(f'  {P}: 课程地图 {len(lis)} 格，回目 {len(rounds)} 个，对不上，地图下不列各讲')
    more = (f'<!--nav--><p class="x-more"><a href="{yw[0][0]}.html">{E(ytitle)}</a>'
            f'<a href="#words">{E(lab.get("words", "词语表"))}</a>'
            f'<a href="#next">{E(lab.get("next") or "结业")}</a></p><!--/nav-->')
    i = band.rfind('</ol>')
    band = band[:i + 5] + more + band[i + 5:]

    # 页序
    seq = []  # (slug, 标题, [单元], 回目 id)
    for suf, us, rd, j, c in plan:
        t = {'jiang': '课程地图与开场闲话', 'words': lab.get('words') or '词语表'}.get(suf) or (
            lab[rd] + ('' if c == 1 else f'（{("上下" if c == 2 else "上中下" if c == 3 else "一二三四五六七八九")[j]}）')
            if PER == 'hui' and rd else lab[us[-1][1]])
        seq.append((f'{P}-{suf}', t, us, rd))
    tnext = re.search(r'<h2>(.*?)</h2>', nxt, re.S)
    seq.append((f'{P}-end', '结业' + (' · ' + _txt(tnext.group(1)) if tnext else ''), None, None))

    # 左侧目录（用户 12-17 定，照永嘉集）：课程地图，一回一组、一讲一行，最后词语表、结业、原文
    groups = [dict(t=None, items=[dict(href=f'{P}-jiang.html', k='开讲之前', t='课程地图与开场闲话')])]
    for rid, ls in rounds:
        groups.append(dict(t=lab[rid], href=f'{m[rid][0]}.html' if rid in m else None,
                           items=[dict(zip(('k', 't'), SD.kt(lab[l])), href=f'{m[l][0]}.html') for l in ls]))
    groups.append(dict(t='附录', items=[
        dict(href=f'{P}-words.html', k='', t=lab.get('words') or '词语表'),
        dict(href=f'{P}-end.html', k='结业', t=_txt(tnext.group(1)) if tnext else '合上书'),
        dict(href=f'{yw[0][0]}.html', k='原文', t=f'原文目录 · {len(yw) - 1} 篇' if len(yw) > 1 else yw[0][1])]))
    if seq[0][0] != f'{P}-jiang':  # 开场闲话一定在最前
        j = [x[0] for x in seq].index(f'{P}-jiang')
        seq.insert(0, seq.pop(j))

    out = []
    for k, (pg, t, us, rd) in enumerate(seq):
        prev = seq[k - 1][:2] if k else (P, short)
        nx = seq[k + 1][:2] if k + 1 < len(seq) else (yw[0][0], ytitle)
        own = {x[1] for x in us} if us else {'next'}
        if pg.endswith('-jiang'):
            own |= {'map'}
        side = SD.render(groups, pg)
        if us is None:  # 结业：main 外的深色一段，下面接翻页
            body = (f'<!--nav-->{side}<!--/nav-->\n'
                    + _relink(nxt, m, pg) + f'\n<div class="x-endpg">{_pager(prev, nx)}</div>\n')
        else:
            # 本回第二讲起，页顶重复的回目不计字数
            first = rd is None or m.get(rd, (None,))[0] == pg
            mk = (lambda h: h) if PER == 'hui' else (lambda h: _mark(h, own))
            inner = '\n\n'.join(('{}' if first or kk != 'rdiv' else '<!--nav-->{}<!--/nav-->').format(_relink(mk(h), m, pg))
                                  for kk, _, h in us)
            body = ((_relink(band, m, pg) + '\n' if pg.endswith('-jiang') else '')
                    + f'<!--nav-->{side}<!--/nav-->\n<main>\n<div class="col">\n{inner}\n{_pager(prev, nx)}\n</div>\n</main>\n')
        doc = head + '<body>\n' + body + (foot if us is None else f'<!--nav-->{foot}<!--/nav-->') + '\n' + CENTER + '\n</body>\n</html>\n'
        out.append((pg, t, doc, True))

    # 原文：外壳同讲义，左侧目录列原文各篇和本页小标题
    yg = SD.yw_groups(P, yw, [(f'{P}-jiang.html', '回到讲义', '课程地图与开场闲话')])
    for k, (pg, t, b) in enumerate(x[:3] for x in yw):
        prev = yw[k - 1][:2] if k else (P, short)
        nx = yw[k + 1][:2] if k + 1 < len(yw) else None
        b = b.replace('<!--PG-->', _pager(prev, nx))
        side = SD.render(yg, pg)
        doc = head + '<body>\n' + f'<!--nav-->{side}<!--/nav-->\n' + b + '\n' + foot + '\n</body>\n</html>\n'
        out.append((pg, t, doc, False))
    return out
