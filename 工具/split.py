# 把“一页装下整本书”的长讲义拆成多页，读者按需加载。
# 拆法（用户 12-15 定，先做永嘉集）：
#   总入口 P.html 由 build.py 另写：书的简介 + 三个入口（讲义、全书原文目录、证道歌原文）；目录地图上只链这一页。
#   讲义首页 P-jiang = 原讲义的封面 + “开讲之前”（简介 + 全书地图，地图上每讲都能点进去）+ 原文、字词小注、合上书的入口
#   每篇篇首一页、每讲一页、合上书一页、字词小注一页；
#   原文也拆：原文目录一页（地图），原文各篇一页。
# 只适配永嘉集讲义的版式：<aside class="toc"> + <details class="toc-mobile"> + <main> 里一串 <section id=… class="sec …">，
# 原文在 <section id="orig"> 里，一篇一个 <details class="orig" id="opNN">。别的讲义版式不同，要另写。
import html
import re

import side as SD

E = html.escape


def _txt(x):
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', x))).strip()


def _sections(s):
    """main 里的顶层 section → [(id, class, html)]"""
    end = s.index('</main>')
    marks = [(m.group(1), m.group(2), m.start()) for m in re.finditer(r'<section id="([^"]+)" class="([^"]+)">', s)]
    out = []
    for i, (sid, cl, st) in enumerate(marks):
        en = marks[i + 1][2] if i + 1 < len(marks) else end
        out.append((sid, cl, s[st:en].strip()))
    return out


def _origs(sec):
    """原文 section 里的各篇 details → [(id, 标题, html)]"""
    out = []
    for m in re.finditer(r'<details class="orig" id="([^"]+)">(.*?)</details>', sec, re.S):
        summ = re.search(r'<summary>(.*?)</summary>', m.group(2), re.S)
        t = _txt(summ.group(1)) if summ else m.group(1)
        t = re.sub(r'展开|原文$', '', t).replace('《', '').replace('》', '').strip(' ·')
        out.append((m.group(1), t, m.group(0)))
    return out


def page_of(sid, P):
    if sid == 'open':  # 开讲之前 + 地图；P 本身留给总入口页（build.py hub_page）
        return f'{P}-jiang'
    if re.fullmatch(r'p\d+', sid):
        return f'{P}-{sid}'
    if re.fullmatch(r'l\d+', sid):
        return f'{P}-{sid[1:]}'
    return {'closing': f'{P}-end', 'gloss': f'{P}-gloss', 'orig': f'{P}-yw'}.get(sid)


def idmap(s, P):
    """锚点 → (页面, 是否页面本身)。别的讲义链到这本书的 #lNN 之类，也用它改链接。"""
    m = {}
    for sid, cl, h in _sections(s):
        pg = page_of(sid, P)
        if not pg:
            continue
        m[sid] = (pg, True)
        if sid == 'orig':
            for oid, t, oh in _origs(h):
                ypg = f'{P}-yw-{re.sub(r"\D", "", oid)}'
                m[oid] = (ypg, True)
                for i in re.findall(r'id="([^"]+)"', oh):
                    m.setdefault(i, (ypg, False))
            continue
        for i in re.findall(r'id="([^"]+)"', h):
            m.setdefault(i, (pg, False))
    return m


def href_for(m, anchor, here):
    pg, whole = m[anchor]
    if pg == here:
        return '#' + anchor
    return f'{pg}.html' if whole else f'{pg}.html#{anchor}'


def _relink(h, m, here):
    def sub(x):
        a = x.group(1)
        return f'href="{href_for(m, a, here)}"' if a in m else x.group(0)
    return re.sub(r'href="#([^"]+)"', sub, h)


def _mark_on(toc, here):
    return re.sub(rf'<a href="{re.escape(here)}\.html"', f'<a class="on" href="{here}.html"', toc, count=1)


def _short(t):
    """翻页按钮只要短名：『原文 · 第二篇 · 无相大师行状』→『原文第二篇』，『第二篇 · 无相…』→『第二篇』。"""
    parts = [x.strip() for x in t.split('·')]
    if parts[0] == '原文' and len(parts) > 1:
        return '原文' + parts[1]
    if parts[0].startswith('第') and len(parts) > 1:
        return parts[0]
    return parts[-1] if len(parts[-1]) <= 6 else parts[0]


def _pager(prev, nxt):
    a = f'<a href="{prev[0]}.html">← {E(_short(prev[1]))}</a>' if prev else '<span></span>'
    b = f'<a href="{nxt[0]}.html">{E(_short(nxt[1]))} →</a>' if nxt else '<span></span>'
    return f'<nav class="pager">{a}{b}</nav>'


def _div_end(s, i):
    depth = 0
    for t in re.finditer(r'<(/?)div\b[^>]*>', s[i:]):
        depth += -1 if t.group(1) else 1
        if depth == 0:
            return i + t.end()
    raise ValueError('div 不配对')


def _side(aside, m):
    """永嘉集原稿的目录 → 左侧目录的分组（side.py）：开讲之前；一篇一组、一讲一行；结业和两个附录另成一组"""
    groups = [dict(t=None, items=[])]
    for part, a, inner in re.findall(r'<li( class="part-h")?><a href="#([^"]+)">(.*?)</a></li>', aside, re.S):
        if a not in m:
            continue
        href = href_for(m, a, None)
        if part:
            groups.append(dict(t=_txt(inner), href=href, items=[]))
            continue
        if not re.fullmatch(r'l\d+|open', a) and groups[-1].get('t') != '附录':
            groups.append(dict(t='附录', items=[]))
        sp = re.search(r'<span>(.*?)</span>', inner)
        groups[-1]['items'].append(dict(href=href, k=_txt(sp.group(1)) if sp else '', t=_txt(re.sub(r'<span>.*?</span>', '', inner))))
    return groups


def split(s, P, book):
    """→ [(slug, 标题, 页面 html, 计字数否)]，第一项是首页。s 是已经改好外链的整本讲义。"""
    m = idmap(s, P)
    head = s[:re.search(r'<body[^>]*>', s).start()]
    hero = re.search(r'<header class="hero">.*?</header>', s, re.S).group(0)
    aside = re.search(r'<aside class="toc">.*?</aside>', s, re.S).group(0)
    tocm = re.search(r'<details class="toc-mobile">.*?</details>', s, re.S).group(0)
    foot = [f.group(0) for f in re.finditer(r'<footer>.*?</footer>', s, re.S)][-1]
    script = [x.group(0) for x in re.finditer(r'<script>.*?</script>', s, re.S)][-1]
    # 左侧目录换成各讲义共用的那一份（side.py，固定在左边、可隐藏）；原稿的侧栏和手机目录不要了，正文那一栏居中
    head += SD.HEAD + '<style id="x-yj-side">.wrap{grid-template-columns:minmax(0,720px)!important}</style>'
    groups = _side(aside, m)
    ywl = [(f'{P}-yw', '原文目录', '', [])]

    pages = []  # (slug, 标题, 内容, 是首页)
    for sid, cl, h in _sections(s):
        pg = page_of(sid, P)
        if not pg:
            continue
        if sid == 'orig':
            subt = '按“现代阅读”本，十三篇依次排；讲义作者已与 CBETA 本逐字对过'
            items = _origs(h)
            lis = ''.join(
                f'<a href="{P}-yw-{re.sub(r"[^0-9]", "", oid)}.html"><b>{E(t)}</b>'
                f'<span>约 {len(re.findall(r"[一-鿿]", _txt(oh))):,} 字</span></a>' for oid, t, oh in items)
            body = (f'<section id="orig" class="sec"><header class="sec-head"><span class="sec-label">原文</span>'
                    f'<h2>全书原文 · 目录</h2><p class="sec-sub">{subt}</p></header><div class="map">{lis}</div></section>')
            pages.append((pg, '原文目录', body, False))
            for oid, t, oh in items:
                one = oh.replace(f'<details class="orig" id="{oid}">', f'<details class="orig" id="{oid}" open>', 1)
                one, hd = SD.heads(one, f'{oid}-h')
                ywl.append((f'{P}-yw-{re.sub(r"[^0-9]", "", oid)}', SD.kt(t)[1], '', hd))
                body = (f'<section class="sec"><header class="sec-head"><span class="sec-label">原文</span>'
                        f'<h2>{E(t)}</h2></header>{one}</section>')
                pages.append((f'{P}-yw-{re.sub(r"[^0-9]", "", oid)}', f'原文 · {t}', body, False))
            continue
        if sid == 'open':
            t = book.split(' · ', 1)[-1]
        elif cl.endswith('part'):
            seal = re.search(r'<div class="seal">(.*?)</div>', h, re.S)
            t = (_txt(seal.group(1)).split('·')[-1].strip() + ' · ' if seal else '') + _txt(re.search(r'<h2>(.*?)</h2>', h, re.S).group(1))
        else:
            lab = re.search(r'<span class="sec-label">(.*?)</span>', h, re.S)
            lab = _txt(lab.group(1)).split('·')[0].strip() if lab else ''
            t = (lab + ' · ' if lab and lab not in ('结业', '附录一') else '') + _txt(re.search(r'<h2>(.*?)</h2>', h, re.S).group(1))
        if sid == 'open':  # 地图下面加原文、小注、结业的入口
            i = h.find('<div class="bookmap">')
            if i >= 0:
                j = _div_end(h, i)
                extra = ('<div class="map">'
                         f'<a href="#orig"><b>全书原文 · 十三篇</b><span>证道歌、行状、序与十门，按篇分页，先看目录</span></a>'
                         f'<a href="#gloss"><b>字词小注</b><span>随讲随添，按篇排</span></a>'
                         f'<a href="#closing"><b>合上书</b><span>五十七讲走完以后，十三篇回头看</span></a></div>')
                h = h[:j] + extra + h[j:]
        pages.append((pg, t, h, sid == 'open'))

    out = []
    order = [p for p in pages]
    for k, (pg, t, body, is_home) in enumerate(order):
        body = _relink(body, m, pg)
        if '<nav class="pager">' not in body:  # 篇首、结业、附录、原文各页补上前后页
            prev = order[k - 1][:2] if k > 0 else None
            nxt = order[k + 1][:2] if k + 1 < len(order) else None
            if pg.startswith(f'{P}-yw-') or pg == f'{P}-yw':
                nav = _pager(prev if prev and prev[0] != f'{P}-gloss' else (f'{P}', book.split(' · ')[0]), nxt)
            else:
                nav = _pager(prev, nxt)
            body = re.sub(r'</section>\s*$', nav + '</section>', body) if body.rstrip().endswith('</section>') else body + nav
        if pg.startswith(f'{P}-yw'):
            side = SD.render(SD.yw_groups(P, ywl, [(f'{P}-jiang.html', '回到讲义', '开讲之前 · 全书地图')]), pg)
        else:
            side = SD.render(groups, pg)
        doc = (head + '<body>\n<div id="progress"></div>\n' + (hero if is_home else '')
               + '<div class="wrap">\n<!--nav-->' + side + '<!--/nav-->\n<main>\n'
               + body + '\n</main>\n</div>\n' + foot + '\n' + script + '\n</body>\n</html>\n')
        out.append((pg, t, doc, not pg.startswith(f'{P}-yw')))
    return out
