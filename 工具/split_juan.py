# 一卷一份的讲义（《宗镜录》一百卷，《大智度论》卷一到五十和一百）拆成一讲一页。用户 12-26 定：一卷三四十讲放在一个网页上太卡，
# 点进一卷先是这一卷的目录，左边的目录固定、可以隐藏（side.py），一次只加载一讲。
# （下面以宗镜录为例，大智度论是 dazhidu-NNN…）
#   zongjing-NNN        本卷首页：题图、路线图（总目）、开场
#   zongjing-NNN-LL     一讲一页，LL 是讲次
#   zongjing-NNN-end    收尾（合卷），-words 随手查，-next 接下去读什么，-yw 讲义自带的原文，-fu 附记（哪一卷有就出哪一页）
# 讲义每卷各有各的样子，骨架只有两种：
#   长卷：<header id="top">、<section id="map">、<nav>，<main> 里依次是 #open、回目 <div id="rN">、各讲 <section class="lec" id="lN">、#close，
#         main 外还有 #words 之类；大智度论卷三十一到五十把 <main> 和原稿自己的左侧目录一起套在一个分栏的 <div> 里，拆法一样（_unwrap）
#   册页：一讲一个 <article>（或 <section class="lec">）#jN / #lN，各有自己的题图和翻页，头一个（#mu、#j00、#l00、#j0）是总目
# 每页都带上本卷原稿的样式和脚本（脚本里管整卷目录的那几样藏起来，换成左侧目录）；题图、图片、字体照旧只在用到的那一页。
import re

import side as SD
from split import E, _txt

SETS = {'zongjing', 'dazhidu'}  # 哪几套这样拆

VOID = set('area base br col embed hr img input link meta source track wbr '
           'p li dt dd tr td th thead tbody option rt rp'.split())  # 后一行收尾标签可省，不当层级
TOK = re.compile(r'<!--.*?-->|<(script|style|svg|title|textarea)\b[^>]*>.*?</\1\s*>'
                 r'|<(/?)([a-zA-Z][\w-]*)\b((?:"[^"]*"|\'[^\']*\'|[^>"\'])*)>', re.S)
CN = '零一二三四五六七八九'
LINK = re.compile(r'href="#[jl]\d+"')

SUF = {'close': ('end', '收尾'), 'words': ('words', '随手查'), 'next': ('next', '接下去'), 'orig': ('yw', '原文'), 'fu': ('fu', '附记')}


def cnum(n):
    if n == 100:
        return '一百'
    t, u = divmod(n, 10)
    return CN[u] if not t else (CN[t] if t > 1 else '') + '十' + (CN[u] if u else '')


def _children(s, a, b):
    """s[a:b] 的直接子元素 → [(标签, 开头标签, 起, 止)]"""
    out, st = [], []
    for m in TOK.finditer(s, a, b):
        if m.group(1):
            if not st:
                out.append((m.group(1), m.group(0)[:m.group(0).index('>') + 1], m.start(), m.end()))
            continue
        t = (m.group(3) or '').lower()
        if not t or t in VOID:
            continue
        if m.group(2):
            if any(x[0] == t for x in st):
                while True:
                    x = st.pop()
                    if x[0] == t:
                        break
                if not st:
                    out.append((x[0], x[1], x[2], m.end()))
        elif not m.group(4).endswith('/'):
            st.append((t, m.group(0), m.start()))
    if st:
        raise ValueError(f'标签没有收尾：{st[0][1][:80]}')
    return out


def _id(tag):
    m = re.search(r'\bid="([^"]+)"', tag)
    return m.group(1) if m else ''


def _ids(h):
    return re.findall(r'\sid="([^"]+)"', h)


def _clean(h):
    """小标题里的图和给屏幕阅读器藏起来的东西去掉，只留字"""
    h = re.sub(r'<svg.*?</svg>|<(\w+)[^>]*aria-hidden="true"[^>]*>.*?</\1>', '', h, flags=re.S)
    return re.sub(r'\s*　\s*', ' · ', re.sub(r'<br\s*/?>', '，', h))


def _t(h):
    x = re.sub(r'<br\s*/?>', '，', h)
    x = re.sub(r'<svg.*?</svg>', '', x, flags=re.S)
    x = re.sub(r'<[^>]+>', '', x)
    x = re.sub(r'\s+', ' ', _txt(x)).strip()
    return re.sub(r'([，、。？！：；])，', r'\1', x)


class Juan:
    """一卷讲义拆开的各部分"""

    def __init__(self, s, P, n):
        self.P, self.n = P, n
        b = re.search(r'<body[^>]*>', s)
        e = s.rindex('</body>')
        self.head, self.body = s[:b.start()], b.group(0)
        self.top = [(t, tag, s[x:y]) for t, tag, x, y in _children(s, b.end(), e)]
        self.wrap, self.shell, self.dir, self.menu = ('', ''), '', '', []  # 正文外面套的分栏；原稿目录的空壳；分栏里的原稿目录、它的 id（开关它的按钮要藏起来）
        b = re.search(r'<a id="back"[^>]*>.*?</a>|<p class="jie"[^>]*>.*?</p>', s, re.S)
        self.back = re.sub(r'href="[^"]*"', 'href="#"', b.group(0)) if b else ''  # 『接着上次』的链接
        self.long = any(_id(tag) == 'map' for _, tag, _ in self.top) or any(t == 'div' and '<main' in h for t, _, h in self.top)
        self.home, self.lecs, self.extra, self.chrome = [], [], [], []  # 首页的块；[(讲次, 组名, 回目, html)]；[(id, html)]；每页都带的零件 [(标签, 开头标签, html, 是不是排在正文后面（页尾的山水之类）)]
        (self._long if self.long else self._ce)(s)
        self.groups = []  # 左侧目录的分组：[(组名, [讲次…])]
        for k, g, _, _ in self.lecs:
            if not self.groups or self.groups[-1][0] != g:
                self.groups.append((g, []))
            self.groups[-1][1].append(k)
        self.defs = self._defs(s)

    # ---- 长卷 ----
    def _long(self, s):
        self.foot, self.inner = '', set()  # inner：本来写在正文（分栏或 main）里面的附录
        for t, tag, h in self._unwrap(self.top):
            i = _id(tag)
            if t == 'main':
                inner = h[h.index('>') + 1:h.rindex('</main>')]
                self.main = tag
                rd = None
                for t2, tag2, x, y in _children(inner, 0, len(inner)):
                    i2, h2 = _id(tag2), inner[x:y]
                    if t2 == 'div' and (re.fullmatch(r'[rh]\d+', i2) or 'class="cheng"' in tag2):
                        rd = (i2 or f'r-{len(self.lecs)}', h2)
                    elif re.fullmatch(r'l\d+', i2):
                        self.lecs.append((int(i2[1:]), rd[0], rd[1], h2))
                    elif i2 in ('words', 'cha'):
                        self._more('words', h2)
                        self.inner.add('words')
                    elif t2 == 'footer':
                        self.foot = h2
                    elif i2 in ('open', 'bai') or not self.lecs and (t2 == 'a' or 'class="kai"' in tag2):
                        self.home.append(('main', h2))
                    elif i2 in ('close', 'review', 'he'):  # 卷四十二收尾有一行回目 #close，正文在 #review
                        self._more('close', h2)
                    else:
                        raise ValueError(f'{self.P}: 不认识的段落 {tag2[:80]}')
            elif i in ('words', 'next', 'orig') or 'band next' in tag:
                self._more(i or 'next', h)
            elif t == 'nav':  # 横排的各讲目录，换成左侧目录；留个空壳，原稿脚本要找它
                self.shell = re.sub(r'<(a|b)\b[^>]*>.*?</\1>', '', h, flags=re.S).replace('<nav', '<nav hidden style="display:none"', 1)
            elif t == 'footer':
                self.foot = h
            elif i in ('top', 'map') or tag.startswith('<div class="hero"'):
                self.home.append((i or 'top', h))
            else:
                self.chrome.append((t, tag, h, bool(self.lecs)))
        self.first = {}
        for k, r, _, _ in self.lecs:
            self.first.setdefault(r, k)
        self.gname = {r: self._gname(h) for _, r, h, _ in self.lecs}
        self.title = {}
        for k, _, _, h in self.lecs:
            self.title[k] = _t(re.search(r'<h2\b[^>]*>(.*?)</h2>', h, re.S).group(1))

    def _unwrap(self, top):
        """分栏的 <div>（原稿目录 + main）拆开：目录留空壳，外面的 <div> 记下来，每页照样套上，只是改成一栏"""
        k = next((k for k, x in enumerate(top) if x[0] == 'div' and '<main' in x[2]), None)
        if k is None:
            return top
        tag, h = top[k][1:]
        kids = [(t, g, h[x:y]) for t, g, x, y in _children(h, len(tag), h.rindex('</div'))]
        out = []
        for t, g, x in kids:
            if t in ('nav', 'aside', 'div') and '<main' not in x and len(LINK.findall(x)) >= 5:
                self.menu = re.findall(r'\sid="([^"]+)"', x)
                self.dir = x
            else:
                out.append((t, g, x))
                if _id(g) == 'words':
                    self.inner.add('words')
        cls = re.search(r'class="([\w-]+)', tag)
        col = re.findall(rf'\.{cls.group(1)}\s*\{{[^}}]*grid-template-columns:([^;}}]+)', self.head) if cls else []
        col = col[-1].split(' ')[-1] if col else 'minmax(0,1fr)'
        self.wrap = (tag[:-1] + f' style="grid-template-columns:{col}">' + self.wrap[0], self.wrap[1] + '</div>')
        return self._unwrap([*top[:k], *out, *top[k + 1:]])

    def _more(self, i, h):
        for k, x in enumerate(self.extra):
            if x[0] == i:
                self.extra[k] = (i, x[1] + '\n' + h)
                return
        self.extra.append((i, h))

    @staticmethod
    def _gname(h):
        """回目：『第一段』+ 题目，写法各卷不同"""
        m = re.search(r'<p>([^<]+)<small>(第.{1,3}程)，[^<]*</small></p>', h)  # 大智度论卷四十三
        if m:
            return f'{m.group(2)} · {m.group(1)}'
        h = re.sub(r'<small>(.*?)</small>', r'\1 · ', _clean(h))
        got = []
        for m in re.finditer(r'<i>(.*?)</i>|<(\w+)[^>]*class="(?:brush|kai|pq)"[^>]*>(.*?)</\2>|<h[23][^>]*>(.*?)</h[23]>|<b>(.*?)</b>', h, re.S):
            x = _t(m.group(1) or m.group(3) or m.group(4) or m.group(5) or '')
            if x and x not in got:
                got.append(x)
        got.sort(key=lambda x: not re.match(r'^第.{1,3}[回段程问难章]$', x))  # 『第几段』放前头
        return ' · '.join(got)

    # ---- 册页 ----
    def _ce(self, s):
        units, self.foot, self.shell = [], '', ''
        for t, tag, h in self.top:
            i = _id(tag)
            if t in ('article', 'section'):
                units.append((i, tag, h))
            elif t == 'footer':
                self.foot = h
            else:
                self.chrome.append((t, tag, h, bool(units)))
        home = units[0][2]
        self.home = [('mu', home)]
        # 分段和各讲的题目：原稿有整卷目录面板的看面板，没有的看总目页上的路线图
        panel = next((h for t, _, h, _ in self.chrome if t in ('nav', 'dialog', 'div') and len(LINK.findall(h)) >= 5), None)
        where, titles = self._outline(panel or home)
        self.title = {}
        for i, tag, h in units[1:]:
            if i == 'fu':
                self.extra.append((i, h))
                continue
            k = int(re.fullmatch(r'[jl](\d+)', i).group(1))
            self.title[k] = titles.get(k) or _t(re.search(r'<h1\b[^>]*>(.*?)</h1>', h, re.S).group(1))
            self.lecs.append((k, where.get(k, ''), None, h))
        self.gname = {x[1]: x[1] for x in self.lecs}
        if len(self.gname) == 1:  # 总目只有一串，没有分段
            self.gname = {x: '各讲' for x in self.gname}

    @staticmethod
    def _outline(h):
        """→ ({讲次: 组名}, {讲次: 题目})"""
        g, where, titles = '', {}, {}
        for m in re.finditer(r'<h([23])\b[^>]*>(?P<h>(?:(?!<a\b).)*?)</h\1>|<li class="c">(?P<c>.*?)</li>|<b>(?P<b>[^<]*)</b>'
                             r'|<a\b[^>]*href="#[jl](?P<k>\d+)"[^>]*>(?P<a>.*?)</a>', h, re.S):
            if m.group('k') is None:
                g = _t(_clean(re.sub(r'<(small|em|p)\b.*?</\1>', '', m.group('h') or m.group('c') or m.group('b') or '', flags=re.S))).replace('·', ' · ').replace('  ', ' ')
                continue
            k, a = int(m.group('k')), m.group('a')
            b = re.search(r'<b>(.*?)</b>', a, re.S)
            t = _t(b.group(1) if b else re.sub(r'<(i|small|span)\b.*?</\1>', '', a, flags=re.S))
            if k and (k not in titles or b):  # 『从第一讲读起』这种不在路线图里的链接，后面的路线图会盖掉它
                where[k], titles[k] = g, t
        return where, titles

    # ---- 共用 ----
    def _defs(self, s):
        """svg 里供别处引用的图形（<symbol>、渐变、遮罩…）：id → html。引用的和被引用的拆到两页时要带过去"""
        out = {}
        for m in re.finditer(r'<(symbol|linearGradient|radialGradient|clipPath|mask|filter|pattern|marker|g|path|circle|ellipse|rect|use)\b[^>]*?\sid="([^"]+)"[^>]*?(/?)>', s):
            t, i = m.group(1), m.group(2)
            if m.group(3):
                out.setdefault(i, m.group(0))
                continue
            depth = 0
            for x in re.finditer(rf'<(/?){t}\b[^>]*?(/?)>', s[m.start():]):
                depth += -1 if x.group(1) else (0 if x.group(2) else 1)
                if depth == 0:
                    out.setdefault(i, s[m.start():m.start() + x.end()])
                    break
        return out

    def need(self, page):
        """这一页引用了、却落在别页的图形 → 一段看不见的 svg"""
        got, add, todo = set(_ids(page)), [], page
        while True:
            refs = set(re.findall(r'(?:xlink:)?href="#([^"]+)"', ''.join(re.findall(r'<use\b[^>]*>|<(?:linear|radial)Gradient\b[^>]*>', todo))))
            refs |= set(re.findall(r'url\((?:&quot;|["\'])?#([^)"\'&]+)', todo))
            new = [i for i in sorted(refs) if i not in got and i in self.defs]
            if not new:
                break
            todo = ''.join(self.defs[i] for i in new)
            add.append(todo)
            got |= set(_ids(todo))
        return f'<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>{"".join(add)}</defs></svg>\n' if add else ''

    def hide(self, page):
        """原稿脚本要找、这一页又没有的零件，藏在页尾：原稿的横排目录留空壳；分栏里的目录只留指到这一页的链接（脚本认得『读到哪一讲』）"""
        out = self.shell
        if self.dir:
            ids = _ids(page)
            here = set(ids)
            d = re.sub(r'<a\b[^>]*href="#([^"]+)"[^>]*>.*?</a>', lambda x: x.group(0) if x.group(1) in here else '', self.dir, flags=re.S)
            if '<a' not in d:  # 随手查这种不在原稿目录里的页，给它一条
                a = re.search(r'<a\b[^>]*href="#[^"]+"[^>]*>.*?</a>', self.dir, re.S).group(0)
                k = self.dir.index(a)
                first = next(i for i in ids if i in ('words', 'cha') or re.match(r'[a-z]+\d*$', i))
                d = re.sub(r'<a\b[^>]*href="#[^"]+"[^>]*>.*?</a>', '', self.dir[:k], flags=re.S) + re.sub(r'href="#[^"]+"', f'href="#{first}"', a) + re.sub(
                    r'<a\b[^>]*href="#[^"]+"[^>]*>.*?</a>', '', self.dir[k + len(a):], flags=re.S)
            d = re.sub(r'<li\b[^>]*>\s*</li>', '', d)
            back = self.back if 'id="back"' not in page and '<p class="jie"' not in page else ''
            out += f'<div hidden style="display:none!important">{d}{back}</div>'
        return f'<!--nav-->{out}<!--/nav-->' if out else ''

    def page(self, k):
        return f'{self.P}-{k:02d}'

    def label(self, k):
        return f'第{cnum(k)}讲'


def idmap(s, P, n):
    """锚点 → (页面, 是否页面本身)"""
    return _idmap(Juan(s, P, n))


def _idmap(j):
    m = {}
    for i, h in j.home:
        for x in _ids(h):
            m.setdefault(x, (j.P, False))
    for x in ('top', 'mu', 'j00', 'l00', 'j0'):
        if x in m:
            m[x] = (j.P, True)
    for k, r, rh, h in j.lecs:
        if j.long and j.first[r] == k:
            m[r] = (j.page(k), True)
        ids = _ids(h)
        m[ids[0]] = (j.page(k), True)
        for x in ids[1:]:
            m.setdefault(x, (j.page(k), False))
    for i, h in j.extra:
        pg = f'{j.P}-{SUF[i][0]}'
        ids = _ids(h)
        for x in ids:
            m.setdefault(x, (pg, x in (i, 'close')))
    return m


CSS = '''<style id="x-jn2">
button#mb,button#mub,.b-mu,a.hui,.gong>a,a.hop,.home0,a#jie,#go,p.jie,p.again,nav.ti{display:none!important}
.x-pg{display:flex;justify-content:space-between;align-items:baseline;gap:10px 24px;max-width:46em;margin:56px auto 8px;padding-top:18px;border-top:1px solid;border-color:color-mix(in srgb,currentColor 22%,transparent);font-size:16px;line-height:1.6}
.x-pg a{color:inherit;text-decoration:none;border:0;white-space:normal;min-width:0}
.x-pg a:hover,.x-pg a:focus-visible{text-decoration:underline;text-underline-offset:5px}
.x-pg .n{margin-left:auto;text-align:right}
.x-pg small{display:block;font-size:13px;opacity:.7}
.x-pgo{padding:0 max(5vw,16px) 32px}
.x-last{box-sizing:border-box;max-width:46em;margin:28px auto;padding:0 20px;font-size:16px}
.x-last a{color:inherit;text-underline-offset:5px}
@media(min-width:1000px){html.x-side-on .rail,html.x-side-on nav.toc{display:none!important}}
/* 页面换成夜色时，左侧目录跟着换 */
html.x-dark .x-side,html.x-dark .x-show{background:#181b1d;border-color:#363c3f;color:#b3b8b7}
html.x-dark .x-side a,html.x-dark .x-side .x-sh b,html.x-dark .x-side .x-hide{color:#b3b8b7;border-color:#363c3f}
html.x-dark .x-side .x-sub,html.x-dark .x-side .x-i>a{border-color:#363c3f}
html.x-dark .x-side .x-sub a{color:#969d9c}
html.x-dark .x-side a:hover,html.x-dark .x-side a:focus-visible{color:#fff}
html.x-dark .x-side .x-g,html.x-dark .x-side .x-g a,html.x-dark .x-side .x-i>a.on,html.x-dark .x-side .x-i>a.at,html.x-dark .x-side .x-sub a.at{color:#e59a72;border-color:#e59a72}
@media print{.x-pg,.x-last{display:none!important}}
</style>'''

# 看页面底色是深是浅，左侧目录跟着换；记住这一卷读到第几讲，回到本卷首页时给一条“接着读”
JS = '''<script>(function(){try{var d=document.documentElement;function lum(e){var c=getComputedStyle(e).backgroundColor,x=document.createElement("canvas").getContext("2d");
x.fillStyle="#fff";x.fillRect(0,0,1,1);x.fillStyle=c;x.fillRect(0,0,1,1);var p=x.getImageData(0,0,1,1).data;return(p[0]*3+p[1]*6+p[2])/10}
function f(){d.classList.toggle("x-dark",Math.min(lum(d),lum(document.body))<110)}f();
new MutationObserver(function(){f();setTimeout(f,700)}).observe(d,{attributes:true,attributeFilter:["data-theme","data-t","style"]});
new MutationObserver(function(){f();setTimeout(f,700)}).observe(document.body,{attributes:true,attributeFilter:["class","data-theme"]});
var c=d.className;new MutationObserver(function(){var n=d.className.replace(/\\bx-\\S+/g,"").trim();if(n!==c){c=n;f();setTimeout(f,700)}}).observe(d,{attributes:true,attributeFilter:["class"]});
matchMedia("(prefers-color-scheme:dark)").addEventListener("change",f)}catch(e){}
try{var m=document.querySelector("meta[name=x-jiang]").content.split("|"),K="x-last:"+m[0];if(m[1])localStorage.setItem(K,m[1]+"|"+m[2]);
else{var v=(localStorage.getItem(K)||"").split("|");if(v[1])document.addEventListener("DOMContentLoaded",function(){var p=document.querySelector(".x-last");
if(p){p.firstChild.href=v[0]+".html";p.firstChild.textContent="上回读到"+v[1]+"，接着读\u00a0→";p.hidden=false}})}}catch(e){}})()</script>'''


def _go(j, m, s):
    """以前一卷一页时的老链接（zongjing-024.html#j05）：开在本卷首页时，转到那一讲。讲次按数字算；原稿里链接指到的别的地方（回目、收尾、随手查、讲里的一条）列一张表"""
    pre = _ids(j.lecs[0][3])[0]
    a = pre[0]
    at = [x for x in dict.fromkeys(['close', 'words', 'next', 'orig', 'fu', *re.findall(r'href="#([^"]+)"', s)])
          if x in m and m[x][0] != j.P and not re.match(rf'{a}\d+(?:-|$)', x)]
    ex = ','.join(f'"{x}":"{m[x][0][len(j.P) + 1:]}.html{"" if m[x][1] else "#" + x}"' for x in at)
    return (f'<script>(function(){{var h=location.hash.slice(1),m=/^{a}(\\d+)(?:-|$)/.exec(h),e={{{ex}}}[h];'
            f'if(m&&+m[1]>0&&+m[1]<={j.lecs[-1][0]})location.replace("{j.P}-"+("0"+(+m[1])).slice(-2)+".html"+(/-/.test(h)?"#"+h:""));'
            f'else if(e)location.replace("{j.P}-"+e)}})()</script>')


def _strip(j):
    """每页都带的零件：原稿的目录面板清空（换成左侧目录，留个空壳免得脚本找不到），按钮、脚本照旧"""
    out = []
    for t, tag, h, _ in j.chrome:
        if t in ('nav', 'dialog', 'div') and len(LINK.findall(h)) >= 5:
            h = re.sub(r'<(ol|ul|h3|b|i|a)\b[^>]*>(?:(?!<\1\b).)*?</\1>', '', re.sub(r'<ul\b.*?</ul>', '', h, flags=re.S), flags=re.S)
            for _ in range(3):
                h = re.sub(r'<(ol|li|a|h3)\b[^>]*>(?:(?!<\1\b).)*?</\1>', '', h, flags=re.S)
        if j.menu and t != 'script':
            h = re.sub(r'<button\b[^>]*(?:aria-controls="([^"]+)"|aria-label="(?:收起|合上)目录")[^>]*>',
                       lambda x: x.group(0)[:-1] + ' style="display:none!important">' if x.group(1) in (None, *j.menu) else x.group(0), h)
        out.append(h)
    return out


JSTOK = re.compile(r'//[^\n]*|/\*.*?\*/|\'(?:\\.|[^\'\\\n])*\'|"(?:\\.|[^"\\\n])*"|`|[{}()\[\]]|\+\+|--|[\w$]+|\s+|.', re.S)
JSRE = re.compile(r'/(?:\\.|\[(?:\\.|[^\]\\\n])*\]|[^/\\\n\[])+/[a-z]*')


def _stmts(js):
    """一段脚本 → 顶层的一块一块。只在自成一体的块（{…}、(function(){…})()、(()=>{…})()）前后切开，其余的连在一起不动"""
    out, a, i, prev, st, whole = [], 0, 0, '', [], False

    def cut(e):
        nonlocal a
        if js[a:e].strip(' \n\r\t;'):
            out.append(js[a:e].strip())
        a = e
    while i < len(js):
        if st and st[-1] == '`':  # 模板字符串里
            if js[i] == '\\':
                i += 2
            elif js[i] == '`':
                st.pop()
                i, prev = i + 1, '`'
            elif js.startswith('${', i):
                st.append('${')
                i, prev = i + 2, '{'
            else:
                i += 1
            continue
        if js[i] == '/' and js[i + 1:i + 2] not in ('/', '*') and (not prev or prev in ('return', 'typeof', 'case', 'in', 'of') or prev in '(,=:[!&|?{};+-*%<>~^'):
            m = JSRE.match(js, i)
            if m:
                i, prev = m.end(), '/'
                continue
        m = JSTOK.match(js, i)
        t = m.group(0)
        if not st and t in '({' and (not prev or prev in ';}' or js[a:i].strip() == ''):
            if js[a:i].strip(' \n\r\t;'):  # 前面是散句，先收成一块
                e = i
                cut(e)
            whole = True
        elif not st and t.strip() and not t.startswith(('//', '/*')) and js[a:i].strip(' \n\r\t;') == '':
            whole = False
        i = m.end()
        if t in ('(', '[', '{', '`'):
            st.append(t)
        elif t in (')', ']', '}'):
            if not st:
                raise ValueError('脚本里括号对不上：' + js[max(0, i - 80):i])
            st.pop()
            if not st and whole:
                r = re.compile(r'\s*(?:\(|\.|;)').match(js, i)  # (function(){…})(…) 后面还有一对括号；或 (…).call(…)
                if t == '}' or not r or r.group(0).endswith(';'):
                    cut(r.end() if r and r.group(0).endswith(';') else i)
        if t.strip() and not t.startswith(('//', '/*')):
            prev = t
    if st:
        raise ValueError('脚本没有收尾')
    cut(len(js))
    return out


def _uses(js, ids, classes):
    """一块脚本点名要找的元素：→ (id 的集合, 点到的公共零件的 class)"""
    lit = set(x[1] or x[2] for x in re.findall(r'((?<!\\)\'([\w#.-]+)[^\'\\\n]*\'|"([\w#.-]+)[^"\\\n]*")', js))
    want = {x.lstrip('#') for x in lit if x.lstrip('#') in ids}
    for x in lit:  # getElementById('j38-' + i)，i 另写在 $('fev') 里。不能只看前缀：卷三十三 j38- 的小图其实在第三十六讲
        if re.fullmatch(r'[a-z]+\d*-', x) and any(i.startswith(x) for i in ids):
            want |= {x + y for y in lit if x + y in ids} or {i for i in ids if i.startswith(x)}
    return want, {x for x in lit if x[0] == '.' and x[1:].split('.')[0] in classes}


# 原稿脚本里拆页以后要改一笔的地方
FIX = [
    # 宗镜录卷六十：一个循环管两张小图，两张分在两讲里，没有的那张跳过去
    ("  const g = document.getElementById(id);\n", "  const g = document.getElementById(id);\n  if (!g) continue;\n"),
    # 大智度论卷三十七、三十八、四十三：『随手查』的输入框只在随手查那一页
    (";$('.words input').oninput=", ";($('.words input')||{}).oninput="), (";\nq.oninput=function(){var v=q.value.trim(),n=0", ";\n(q||{}).oninput=function(){var v=q.value.trim(),n=0"),
    (";I.oninput=", ";(I||{}).oninput="),
]


def _scripts(j, m, chrome, docs):
    """原稿的脚本拆成一块一块，每页只带用得着的：点名要找的元素都不在这一页的不带（别讲的小图、题图里的动画）。
    各块分开放，一块出错不连累别的。只有一页用的加个 data-one，留在页面里，不放成公用文件。"""
    every = set(x for d in docs for x in _ids(d))
    classes = {c for h, x in zip(chrome, j.chrome) if x[0] != 'script' for a in re.findall(r'class="([^"]+)"', h) for c in a.split()}
    out = [[] for _ in docs]
    have = [set(_ids(d)) for d in docs]
    for h, x in zip(chrome, j.chrome):
        if x[0] != 'script':
            continue
        a, js = re.fullmatch(r'<script([^>]*)>(.*?)</script\s*>', h, re.S).groups()
        if a.strip():  # 数据（application/json），谁都可能要
            for o in out:
                o.append(h)
            continue
        js = _relink(js, m, '')  # 脚本里现写出来的链接（<a href="#l15">）
        for a, b in FIX:
            js = js.replace(a, b)
        cs = [c for c in _stmts(js) if re.sub(r'/\*.*?\*/|//[^\n]*', '', c, flags=re.S).strip(' \n;')]
        for c in cs:
            want, pub = _uses(c, every, classes)
            if len(want) > 1:  # 『接着上次』的链接在题图里，别的小图跟它写在一块的，按小图算
                want.discard('back')
            keep = not want or pub or re.search(r'\bwindow\.\w+\s*=[^=]', c) or len(cs) > 1 and re.match(r'(?://[^\n]*\s*)*(?:const|let|var|function)\b', c)  # 后面的块可能要用
            on = [k for k, ids in enumerate(have) if keep or want & ids]
            for k in on:
                out[k].append(f'<script{" data-one" if len(on) == 1 else ""}>{c}</script>')
    return out


def _relink(h, m, here):
    def sub(x):
        a = x.group(2)
        if a not in m:
            return x.group(0)
        pg, whole = m[a]
        return f'{x.group(1)}href="' + ('#' + a if pg == here else f'{pg}.html' + ('' if whole else '#' + a)) + '"'
    return re.sub(r'(<a\b[^>]*?\s)href="#([^"]+)"', sub, h)


def split(s, P, n, yw, book='宗镜录', vols=range(1, 101)):
    """s：改好外链的一卷讲义；n：卷次；yw：原文对照页的链接；book、vols：书名、站上有讲义的各卷
    → [(slug, 标题, 页面 html, 要不要卷尾的前后卷)]，第一页是本卷首页。"""
    j = Juan(s, P, n)
    m = _idmap(j)
    juan = f'卷{cnum(n)}'
    base = P.rsplit('-', 1)[0]
    head = j.head.replace('</head>', SD.HEAD + CSS + '</head>', 1)
    if '</head>' not in j.head:
        raise ValueError(f'{P}: 没有 </head>')

    # 左侧目录
    names = {i: SUF[i][1] for i, _ in j.extra}
    for i, h in j.extra:
        t = re.search(r'<h[12]\b[^>]*>(.*?)</h[12]>', h, re.S)
        if i in ('close', 'fu', 'next') and t:
            names[i] = _t(t.group(1))
    groups = [dict(t=f'{book} · {juan}', href=f'{P}.html', items=[dict(href=f'{P}.html', k='', t='本卷目录 · 开场' if j.long else '本卷总目')])]
    for g, ks in j.groups:
        groups.append(dict(t=j.gname[g], items=[dict(href=f'{j.page(k)}.html', k=j.label(k), t=j.title[k]) for k in ks]))
    more = [dict(href=f'{P}-{SUF[i][0]}.html', k='', t=names[i]) for i, _ in j.extra]
    groups.append(dict(t='附录', items=more + [dict(href=yw, k='原文', t=f'{juan} · 原文白话对照')]))
    near = [x for x in (max((v for v in vols if v < n), default=0), min((v for v in vols if v > n), default=0)) if x]
    near = [dict(href=f'{base}-{x:03d}.html', k={n - 1: '上一卷', n + 1: '下一卷'}.get(x, '往前' if x < n else '往后'), t=f'卷{cnum(x)}') for x in near]
    groups.append(dict(t='全书', href=f'{base}.html', items=near))

    seq = [(P, f'{juan}目录', None)] + [(j.page(k), f'{j.label(k)} · {j.title[k]}', (k, r, rh, h)) for k, r, rh, h in j.lecs]
    seq += [(f'{P}-{SUF[i][0]}', names[i], (i, h)) for i, h in j.extra]
    counted = ' '.join(f'{x[0]}.html' for x in seq[1:] if not x[0].endswith('-yw'))
    chrome = _strip(j)
    front, back = ('\n'.join(_relink(h, m, '') for h, c in zip(chrome, j.chrome) if c[0] != 'script' and c[3] == late) + '\n' for late in (False, True))

    def pager(k):
        def one(x, c, arrow):
            kk, t = SD.kt(x[1])
            return f'<a class="{c}" href="{x[0]}.html"><small>{E(arrow[0] + (kk or "") + arrow[1])}</small>{E(t)}</a>'
        a = one(seq[k - 1], 'p', ('← ', '')) if k else '<span></span>'
        b = one(seq[k + 1], 'n', ('', ' →')) if k + 1 < len(seq) else ''
        return f'<!--nav--><div class="x-pg" role="navigation" aria-label="翻页">{a}{b}</div><!--/nav-->'

    out = []
    for k, (pg, t, u) in enumerate(seq):
        cur = groups
        if u and isinstance(u[0], int):
            sub = _subs(u[3], j.long)
            if sub[1]:
                u = (*u[:3], sub[0])
                cur = [dict(g, items=[dict(it, sub=sub[1]) if it['href'] == f'{pg}.html' else it for it in g['items']]) for g in groups]
        meta = f'<meta name="x-jiang" content="{P}|{pg if u and isinstance(u[0], int) else ""}|{E(t) if u else ""}">'
        if not u:
            meta += f'<meta name="x-parts" content="{counted}">' + _go(j, m, s)
        if j.long:
            wa, wb = j.wrap
            if not u:
                pre = [_relink(h, m, pg) for i, h in j.home if i != 'main']
                pre.insert(1, '<p class="x-last" hidden><a href="#"></a></p>')  # 接着读：题图底下、路线图前面
                body = ('\n'.join(pre) + f'\n{wa}{j.main}\n'
                        + '\n'.join(_relink(h, m, pg) for i, h in j.home if i == 'main') + f'\n{pager(k)}\n</main>{wb}\n')
            elif isinstance(u[0], int):
                rd = _relink(u[2], m, pg)
                rd = rd if j.first[u[1]] == u[0] else f'<!--nav-->{re.sub(r" id=.r[0-9]+.", "", rd, count=1)}<!--/nav-->'  # 本回第二讲起，页顶重复的回目不计字数
                body = f'{wa}{j.main}\n{rd}\n{_relink(u[3], m, pg)}\n{pager(k)}\n</main>{wb}\n'
            elif u[0] == 'close' or u[0] in j.inner:
                body = f'{wa}{j.main}\n{_relink(u[1], m, pg)}\n{pager(k)}\n</main>{wb}\n'
            else:
                body = f'{_relink(u[1], m, pg)}\n<div class="x-pgo">{pager(k)}</div>\n'
        else:
            h = _relink(j.home[0][1] if not u else u[-1], m, pg)
            end = pager(k)
            if u and k + 1 < len(seq) and f'href="{seq[k + 1][0]}.html"' in h or not u:  # 原稿自带翻页
                end = ''
            last = '<p class="x-last" hidden><a href="#"></a></p>' if not u else ''
            if last:  # 接着读：放在总目正文开头
                h = re.sub(r'(<main\b[^>]*>|<div class="(?:main|wen)">)', lambda x: x.group(0) + last, h, count=1)
            body = h + (f'\n<div class="x-pgo">{end}</div>\n' if end else '\n')
        foot = _relink(j.foot, m, pg) if not u else f'<!--nav-->{_relink(j.foot, m, pg)}<!--/nav-->' if j.foot else ''
        doc = front + body + back + foot + '\n'
        doc += j.hide(doc) + '\n'
        doc = (head.replace('</head>', meta + '</head>', 1) + j.body + f'\n<!--nav-->{SD.render(cur, pg)}{JS}<!--/nav-->\n'
               + j.need(doc) + doc)
        out.append((pg, t, doc, not u or k == len(seq) - 1 or not isinstance(u[0], int) or k == len(j.lecs)))
    js = _scripts(j, m, chrome, [x[2] for x in out])
    return [(pg, t, doc + '\n'.join(x) + '\n</body>\n</html>\n', last) for (pg, t, doc, last), x in zip(out, js)]


def _subs(h, long):
    """一讲里的小节 → (补上 id 的正文, [(id, 文字, 层级)])。册页各讲自带小节目录，取它的；长卷取 <h3>。"""
    nav = re.search(r'<(nav|ul)\b[^>]*(?:class="(?:toc|lu)"|aria-label="本讲)[^>]*>(.*?)</\1>', h, re.S)
    if nav:
        got = [(i, _t(x), 0) for i, x in re.findall(r'<a\b[^>]*href="#([^"]+)"[^>]*>(.*?)</a>', nav.group(2), re.S)]
        return h, [x for x in got if x[1]]
    if not long:
        got = []
        for i, x in re.findall(r'<section\b[^>]*\sid="([^"]+)"[^>]*>\s*<h2\b[^>]*>(.*?)</h2>', h, re.S):
            got.append((i, _t(x), 0))
        return h, got
    got = []

    def sub(x):
        attrs, inner = x.group(1), x.group(2)
        i = _id(attrs)
        if not i:
            i = f'x-h{len(got) + 1}'
            attrs += f' id="{i}"'
        t = _t(re.sub(r'<span class="n[^"]*">.*?</span>', '', inner, flags=re.S))
        if t:
            got.append((i, t, 0))
        return f'<h3{attrs}>{inner}</h3>'
    return re.sub(r'<h3((?:\s[^>]*)?)>(.*?)</h3>', sub, h, flags=re.S), got
