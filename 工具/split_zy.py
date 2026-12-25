# 指月录茶边细读（卷一到卷五，一卷一册）的拆页。用户 12-25 给的五册，照永嘉集的样子一讲一页、左侧目录。
# 五册讲次连排（第 1–152 讲），所以各讲不分册编号：a/zhiyue-001 … zhiyue-152；每册另有
#   zhiyue-juanN        本册首页：题图、课程地图（每回下面列出本回各讲）、卷首的话
#   zhiyue-juanN-words  随手查（字词）
#   zhiyue-juanN-end    合卷
#   zhiyue-juanN-yw     本卷原文（讲义自带全文，一页放完，左侧目录列各位祖师，锚点 #oN-M；每位名字后面有“讲义 →”，
#                       各讲末尾也有一行跳回原文，对应关系在 zhiyue_ren.py）
# 五册的总入口 a/zhiyue.html 由 build.py 的 hub_page 出。
# 版式：<header class="hero" id="top">、<section class="band map" id="map">、<nav class="nav">、
#   <main> 里依次是 <div class="rdiv" id="rN">（回目）和 <section class="lec" id="openN|lNNN">，
#   main 外 <section class="band words|next|orig" id="words|next|orig">，最后 <footer>。
import re

import side as SD
import zhiyue_ren as ZR
from split import E, _txt, _div_end, _relink
from split_cha import CENTER, _mark, _rlabel

BOOK = 'zhiyue'
# 卷次 → (篇名, 里面是谁, 讲次)；总入口的卡片、左侧目录里“五卷”一组用
VOLS = [
    ('卷一', '七佛 · 世尊', '七佛偈，释迦牟尼佛四十则，诸师拈颂诸经语句。', '第 1–24 讲'),
    ('卷二', '应化圣贤', '文殊、维摩、志公、傅大士、南岳慧思与天台智者、寒山拾得、布袋。', '第 25–60 讲'),
    ('卷三', '西天祖师', '迦叶、阿难到般若多罗，西天二十七代，一代一首传法偈。', '第 61–82 讲'),
    ('卷四', '东土祖师', '达磨、慧可、僧璨《信心铭》、道信、弘忍、六祖慧能。', '第 83–132 讲'),
    ('卷五', '南岳青原 · 马祖石头', '怀让、行思、马祖道一、石头希迁。', '第 133–152 讲'),
]
SLUGS = [f'{BOOK}-juan{i}' for i in range(1, len(VOLS) + 1)]

CSS = '''<style id="x-zy">
.x-pg{display:flex;justify-content:space-between;align-items:baseline;gap:10px 20px;margin:64px 0 8px;padding-top:18px;border-top:1px solid var(--rule);font-size:15px;line-height:1.6}
.x-pg a{color:var(--ink);text-decoration:none;border-bottom:1px solid var(--rule);padding-bottom:1px}
.x-pg a:hover,.x-pg a:focus-visible{color:var(--zhu);border-bottom-color:var(--zhu)}
.x-pg .n{margin-left:auto;text-align:right}
.x-pgw{max-width:46em;margin:0 auto}
.x-endpg{padding:0 max(5vw,16px) 24px}
.x-endpg .x-pg{margin-top:28px}
.rdiv.x-top{margin-top:34px}
.rdiv a[aria-current]{color:var(--ink);font-weight:600;text-decoration:none}
.leg li .x-ls{grid-column:2;margin:0 0 4px 3.9em;font-size:13.5px;line-height:1.7}
.leg li .x-ls a{display:inline;padding:0;margin-right:.9em;color:var(--qing);text-decoration:underline;text-decoration-color:var(--rule);text-underline-offset:3px}
.leg li .x-ls a:hover,.leg li .x-ls a:focus-visible{color:var(--zhu);text-decoration-color:var(--zhu)}
.map .x-more{display:flex;flex-wrap:wrap;gap:10px 12px;margin:26px 0 0}
.map .x-more a{color:var(--ink);text-decoration:none;border:1px solid var(--gold);border-radius:99px;padding:5px 16px;font-size:14.5px;line-height:1.6;background:var(--bg)}
.map .x-more a:hover,.map .x-more a:focus-visible{color:var(--zhu);border-color:var(--zhu)}
.rdiv .x-ren,.leg li .x-ls a.x-ren{display:inline-block;align-self:center;margin:0;padding:3px 13px;border:1px solid var(--zhu);border-radius:99px;font-size:14px;line-height:1.6;color:var(--zhu);text-decoration:none;white-space:nowrap}
.leg li .x-ls a.x-ren{display:block;width:fit-content;margin:6px 0 2px;padding:1px 11px;font-size:13px}
.rdiv .x-ren:hover,.leg li .x-ls a.x-ren:hover,.x-ren:focus-visible{background:var(--zhu);color:var(--bg)}
.orig .x-one{border-top:1px solid var(--rule);padding:14px 0 6px}
.orig .x-one>h3{margin:.4em 0 .2em;font-size:20px;line-height:1.5}
.orig .x-one>h3 .x-lk{margin-left:14px;font-weight:400;font-size:14px;letter-spacing:0;color:var(--qing);white-space:nowrap}
.x-yl{margin:48px 0 0;font-size:15px;line-height:1.8;color:var(--ink2)}
.x-yl a{margin-left:.8em;color:var(--qing);text-decoration:underline;text-decoration-color:var(--rule);text-underline-offset:3px}
.x-yl a:hover,.x-one .x-lk:hover{color:var(--zhu)}
.x-yl+.x-pg{margin-top:28px}
@media (max-width:1240px){.vols{grid-template-columns:repeat(auto-fit,minmax(13em,1fr))}}
</style>'''


def _vol(P):
    return SLUGS.index(P)


def _part(s, cls):
    m = re.search(rf'<section class="band {cls}" id="{cls}">.*?</section>', s, re.S)
    return m.group(0)


def _units(s):
    """main 里的回目和各讲 → [(类, id, html)]"""
    a, b = s.index('<main>') + len('<main>'), s.index('</main>')
    out, pos = [], a
    for m in re.finditer(r'<div class="rdiv" id="([^"]+)">|<section class="lec" id="([^"]+)">', s[a:b]):
        st = a + m.start()
        if st < pos:
            continue
        en = _div_end(s, st) if m.group(1) else s.index('</section>', st) + len('</section>')
        out.append(('rdiv', m.group(1), s[st:en]) if m.group(1) else ('lec', m.group(2), s[st:en]))
        pos = en
    return out


def _page(i):
    return f'{BOOK}-{int(i[1:]):03d}'


def _rounds(units):
    """→ (卷首的话, [(回目单元, [本回各讲])])"""
    op, rounds = None, []
    for u in units:
        if u[0] == 'rdiv':
            rounds.append((u, []))
        elif re.fullmatch(r'l\d{3}', u[1]):
            rounds[-1][1].append(u)
        elif re.fullmatch(r'open\d?', u[1]) and op is None:
            op = u
        else:
            raise ValueError(f'不认识的段落：{u[1]}')
    return op, rounds


def idmap(s, P):
    """锚点 → (页面, 是否页面本身)"""
    op, rounds = _rounds(_units(s))
    m = {'top': (P, True), 'map': (P, False), op[1]: (P, False)}
    for rd, ls in rounds:
        m[rd[1]] = (_page(ls[0][1]), True)
        for _, i, h in ls:
            m[i] = (_page(i), True)
            for x in re.findall(r'\bid="([^"]+)"', h):
                m.setdefault(x, (_page(i), False))
    for cls, suf in (('words', 'words'), ('next', 'end'), ('orig', 'yw')):
        m[cls] = (f'{P}-{suf}', True)
        for x in re.findall(r'\bid="([^"]+)"', _part(s, cls)):
            m.setdefault(x, (f'{P}-{suf}', False))
    return m


def _pager(prev, nxt):
    def short(t):
        k, x = SD.kt(t)
        return x if k and len(t) > 16 else t
    a = f'<a class="p" href="{prev[0]}.html">← {E(short(prev[1]))}</a>' if prev else '<span></span>'
    b = f'<a class="n" href="{nxt[0]}.html">{E(short(nxt[1]))} →</a>' if nxt else ''
    return f'<!--nav--><nav class="x-pg" aria-label="翻页">{a}{b}</nav><!--/nav-->'


LEC = {a: i for a, _, i, _ in ZR.REN}
TAG = {i: (n, h) for n, (i, h) in ZR.CHU.items()}  # 第几讲 → 从这里出场的人


def _tag(i):
    """人名标签：某位祖师从这一讲出场，点进去是他的入口页"""
    return f'<!--nav--><a class="x-ren" href="{TAG[i][1]}.html">{E(TAG[i][0])} · 从这里出场</a><!--/nav-->' if i in TAG else ''


def _yl(n):
    """第 n 讲讲到的几位（几部经）→ 讲末一行，跳回他们在本卷原文里的位置"""
    who = [(a, t) for a, t, i, j in ZR.REN if i <= n <= j]
    if not who:
        return ''
    return '<!--nav--><p class="x-yl">这一讲的原文' + ''.join(f'<a href="{ZR.yuan(a)}">{E(t)}</a>' for a, t in who) + '</p><!--/nav-->'


def _yuan(sec):
    """原文一节：折叠的 details 摊开成小节，组名和各篇按先后排 → (html, [(锚点, 标题, 层级)])"""
    heads = []

    def sub(x):
        if x['grp'] is not None:
            i = f'g{sum(1 for h in heads if h[2] == 0) + 1}'
            heads.append((i, _txt(x['grp']), 0))
            return f'<h3 class="grp" id="{i}">{x["grp"]}</h3>'
        heads.append((x['id'], _txt(x['name']), 1))
        lk = f'<!--nav--><a class="x-lk" href="{ZR.lec(LEC[x["id"]])}.html">讲义 →</a><!--/nav-->' if x['id'] in LEC else ''
        return f'<div class="x-one" id="{x["id"]}"><h3>{x["name"]}{lk}</h3>{x["body"]}</div>'
    pat = (r'<h3 class="grp">(?P<grp>.*?)</h3>'
           r'|<details id="(?P<id>[^"]+)"[^>]*><summary>(?P<name>.*?)</summary>(?P<body>.*?)</details>')
    return re.sub(pat, sub, sec, flags=re.S), heads


def split(s, P, book):
    """→ [(slug, 标题, 页面 html, 计字数否)]，第一页就是本册首页（slug=P）。s 是已经改好外链的整册讲义。"""
    v = _vol(P)
    op, rounds = _rounds(_units(s))
    m = idmap(s, P)
    head = s[:re.search(r'<body[^>]*>', s).start()].replace('</head>', CSS + SD.HEAD + '</head>', 1)
    hero = re.search(r'<header class="hero" id="top">.*?</header>', s, re.S).group(0)
    band = _part(s, 'map')
    foot = re.findall(r'<footer>.*?</footer>', s, re.S)[-1]
    lab = {}
    for rd, ls in rounds:
        lab[rd[1]] = _rlabel(rd[2])
        for a, t in re.findall(r'<a href="#([^"]+)">(.*?)</a>', rd[2], re.S):
            lab[a] = _txt(t)
    cn = VOLS[v][0]

    # 课程地图：每一回底下列出本回各讲；地图下面加原文、随手查、合卷的入口
    for rd, ls in rounds:
        pat = re.compile(rf'(<li\b[^>]*><a href="#{rd[1]}">.*?</a>)(</li>)', re.S)
        links = ''.join(f'<a href="#{i}">{E(lab[i])}</a>' for _, i, _ in ls) + ''.join(_tag(int(i[1:])) for _, i, _ in ls)
        band, n = pat.subn(lambda x: f'{x.group(1)}<!--nav--><p class="x-ls">{links}</p><!--/nav-->{x.group(2)}', band, count=1)
        if not n:
            print(f'  {P}: 课程地图里找不到 {rd[1]}')
    more = f'<!--nav--><p class="x-more"><a href="#orig">{cn}原文</a><a href="#words">随手查</a><a href="#next">合卷</a></p><!--/nav-->\n'
    band = band.replace('<details class="plan">', more + '<details class="plan">', 1)

    # 左侧目录：本册首页、一回一组一讲一行、附录、五卷
    groups = [dict(t=f'指月录 · {cn}', href=None, items=[dict(href=f'{P}.html', k='开讲之前', t='课程地图与卷首的话')])]
    for rd, ls in rounds:
        groups.append(dict(t=lab[rd[1]], href=f'{_page(ls[0][1])}.html',
                           items=[dict(zip(('k', 't'), SD.kt(lab[i])), href=f'{_page(i)}.html') for _, i, _ in ls]))
    groups.append(dict(t='附录', items=[dict(href=f'{P}-words.html', k='', t='随手查'), dict(href=f'{P}-end.html', k='', t='合卷'),
                                        dict(href=f'{P}-yw.html', k='原文', t=f'{cn}原文')]))
    vols = dict(t='五卷', href=f'{BOOK}.html', items=[dict(href=f'{x}.html', k=VOLS[i][0], t=VOLS[i][1])
                                                    for i, x in enumerate(SLUGS) if i != v])
    groups.append(vols)

    # 页序：本册首页 → 各讲 → 随手查 → 合卷 → 下一册
    seq = [(P, f'{cn} · {VOLS[v][1]}', None)]
    for rd, ls in rounds:
        seq += [(_page(u[1]), lab[u[1]], (rd, u, k == 0)) for k, u in enumerate(ls)]
    seq += [(f'{P}-words', '随手查', None), (f'{P}-end', '合卷', None)]
    before = (BOOK, '指月录') if v == 0 else (f'{SLUGS[v - 1]}-end', f'{VOLS[v - 1][0]}合卷')
    after = (SLUGS[v + 1], f'{VOLS[v + 1][0]} · {VOLS[v + 1][1]}') if v + 1 < len(SLUGS) else (f'{P}-yw', f'{cn}原文')
    counted = ' '.join(f'{x[0]}.html' for x in seq[1:])  # 数字数时把各讲加到本册首页上；原文页不算

    out = []
    for k, (pg, t, u) in enumerate(seq):
        prev = seq[k - 1][:2] if k else before
        nx = seq[k + 1][:2] if k + 1 < len(seq) else after
        pager = _pager(prev, nx)
        side = f'<!--nav-->{SD.render(groups, pg)}<!--/nav-->\n'
        h = head
        if pg == P:
            h = head.replace('</head>', f'<meta name="x-parts" content="{counted}"></head>', 1)
            body = (side + _relink(hero, m, pg) + '\n' + _relink(band, m, pg) + f'\n<main>\n{_relink(op[2], m, pg)}\n'
                    f'<div class="x-pgw">{pager}</div>\n</main>\n')
        elif u:
            rd, lec, first = u
            top = _relink(_mark(rd[2], {lec[1]}), m, pg).replace('class="rdiv"', 'class="rdiv x-top"', 1)
            top = top.replace('</b>', '</b>' + _tag(int(lec[1][1:])), 1)
            top = top if first else f'<!--nav-->{top}<!--/nav-->'  # 本回第二讲起，页顶重复的回目不计字数
            body = side + f'<main>\n{top}\n{_relink(lec[2], m, pg)}\n<div class="x-pgw">{_yl(int(lec[1][1:]))}{pager}</div>\n</main>\n'
        else:
            sec = _part(s, 'words' if pg.endswith('-words') else 'next')
            body = side + _relink(sec, m, pg) + f'\n<div class="x-endpg"><div class="x-pgw">{pager}</div></div>\n'
        f = foot if pg == P else f'<!--nav-->{foot}<!--/nav-->'
        out.append((pg, t, h + '<body>\n' + body + _relink(f, m, pg) + '\n' + CENTER + '\n</body>\n</html>\n', True))

    # 原文：一卷一页，左侧目录列各位祖师
    pg = f'{P}-yw'
    sec, heads = _yuan(_part(s, 'orig'))
    yg = [dict(t=f'{cn}原文', href=None, items=[dict(href=f'{pg}.html', k='', t=VOLS[v][1], sub=heads)]),
          dict(t='五卷原文', href=None, items=[dict(href=f'{x}-yw.html', k=VOLS[i][0], t=VOLS[i][1])
                                            for i, x in enumerate(SLUGS) if i != v]),
          dict(t='讲义', href=None, items=[dict(href=f'{P}.html', k='回到讲义', t='课程地图与卷首的话')])]
    pager = _pager((f'{SLUGS[v - 1]}-yw', f'{VOLS[v - 1][0]}原文') if v else (P, '回到讲义'),
                   (f'{SLUGS[v + 1]}-yw', f'{VOLS[v + 1][0]}原文') if v + 1 < len(SLUGS) else None)
    body = (f'<!--nav-->{SD.render(yg, pg)}<!--/nav-->\n' + _relink(sec, m, pg)
            + f'\n<div class="x-endpg"><div class="x-pgw">{pager}</div></div>\n<!--nav-->{_relink(foot, m, pg)}<!--/nav-->')
    out.append((pg, f'{cn}原文', head + '<body>\n' + body + '\n</body>\n</html>\n', False))
    return out
