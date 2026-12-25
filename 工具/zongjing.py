# 《宗镜录》总页 a/zongjing.html：引言、全书地图（十部，各卷小方块）、从哪里读起、十部细讲。build.py 的 set_page 调用。
# 用户 12-25 定：点进《宗镜录》，最前面先放引言和全书地图，地图下面才是各卷的链接，排成小方块。
# 文字全在 zongjing.md（三章是延寿的，十部是我们分的），改字只改那个文件；这里只管排版。
# 讲义红、原文暖黄，原文放在对应讲义的正下方，照祖师入口页（用户 12-25 定）。
#   单独看：python3 工具/zongjing.py 输出.html
import base64
import html
import io
import math
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
E = lambda s: html.escape(s, quote=True)
CN = '零一二三四五六七八九'
CNN = r'[一二三四五六七八九十百]+'


def num(s):
    """卷次：'八十一' → 81"""
    if s == '一百':
        return 100
    a, t, b = s.partition('十')
    return (CN.index(a) if a else 1) * 10 + (CN.index(b) if b else 0) if t else CN.index(a)


def inline(s):
    return re.sub(r'\*\*(.+?)\*\* ?', r'<b>\1</b>', E(s.strip()).replace('&quot;', '"'))


def lect(n):
    return f'zongjing-{n:03d}.html'


def yuan(n):
    return f'../r/zm-zongjing-{n:03d}.html'


# ---------- 读 zongjing.md ----------
def load():
    """→ {二级标题: [(三级标题或 None, [块…])]}；块 = ('p', 字) | ('ul', [条…]) | ('table', [[格…]…])"""
    out, h2, blocks = {}, None, None
    for chunk in re.split(r'\n\s*\n', open(os.path.join(HERE, 'zongjing.md'), encoding='utf-8').read().strip()):
        lines = chunk.strip().split('\n')
        while lines and lines[0].startswith('#'):
            lv, t = lines.pop(0).split(' ', 1)
            if len(lv) == 2:
                h2 = out[t] = []
                blocks = None
            else:
                blocks = []
                h2.append((t, blocks))
        if not lines:
            continue
        if blocks is None:
            blocks = []
            h2.append((None, blocks))
        if lines[0].startswith('- '):
            blocks.append(('ul', [x[2:] for x in lines]))
        elif lines[0].startswith('|'):
            blocks.append(('table', [[c.strip() for c in x.strip('|').split('|')] for x in lines if '---' not in x]))
        else:
            blocks.append(('p', ''.join(lines)))
    return out


def parts(doc):
    """→ 三章 [(章名, 一句话, 卷次字样, [部…])]；部 = dict(k 数字, nm 名, q 问题, a/b 起止卷, rng 卷次字样, body 块, left 留下的疑问, vols {卷: 一句话})"""
    rows = next(b[1] for _, bs in doc['全书地图'] for b in bs if b[0] == 'table')[1:]
    says = {}
    for t, bs in doc['每卷一句话']:
        for x in bs[0][1]:
            v, s = x.split('：', 1)
            says[num(v[1:])] = s
    chaps, k = [], 0
    for nm, rng, q in rows:
        if nm.startswith('**'):
            chaps.append((nm.strip('*'), q.strip('*'), rng, []))
            continue
        k += 1
        a, b = (num(x) for x in re.findall(f'卷({CNN})', rng))
        body = next(bs for h in doc if h.startswith(chaps[-1][0]) for t, bs in doc[h] if t.startswith(f'第{cn(k)}部'))
        left = [t for kind, t in body if kind == 'p' and t.startswith('**留下的疑问：**')]
        chaps[-1][3].append(dict(
            k=k, nm=nm.split('　')[1], q=q, a=a, b=b, rng=rng, vols={v: says[v] for v in range(a, b + 1)},
            left=left[0].split('**')[2].strip() if left else None,
            body=[x for x in body[1:] if not (x[0] == 'p' and x[1].startswith('**留下的疑问：**'))]))
    ps = [p for c in chaps for p in c[3]]
    assert [v for p in ps for v in p['vols']] == list(range(1, 101)), '卷次没有接上'
    return chaps


def cn(n):
    if n == 100:
        return '一百'
    t, u = divmod(n, 10)
    return (CN[u] if not t else ('' if t == 1 else CN[t]) + '十' + (CN[u] if u else ''))


# ---------- 页头：书名映在水里 ----------
# ---------- 页头：上面留白，书名立在水边，下面是水和倒影 ----------
# 用户 12-26 定：不要像素风；第二版（深青满铺＋金箔圆镜）压抑、太满，要回到第一版的留白和倒影，水画细，字居中，繁体也可以。
# 字用朱雀仿宋（照宋版书的刻字，笔画清瘦；SIL Open Font License 1.1，见 zongjing-zi.OFL.txt），只取用到的字放在 zongjing-zi.woff2，直接写进页面。
# 水面在 JS 里的 WATER（WebGL）现画；浏览器不支持时退回 CSS 的渐变和倒过来的字。
def zi():
    with open(os.path.join(HERE, 'zongjing-zi.woff2'), 'rb') as f:
        return 'data:font/woff2;base64,' + base64.b64encode(f.read()).decode()


# ---------- 一百卷的水波 ----------
def waves(ps):
    """一百卷从左到右，一卷宽 12：前五部水平，六到八部起浪，第九部平下来；第十部水面上三百个点，是三百本作证的书"""
    H, y0, nl, gap = 340, 166, 13, 13
    key = [(0, 1.5), (44, 2.2), (47, 9), (54, 34), (61, 46), (70, 58), (79, 50), (84, 26), (90, 8), (94, 1.2), (100, 1)]

    def amp(v):
        for (a, p), (b, q) in zip(key, key[1:]):
            if v <= b:
                t = (v - a) / (b - a)
                t = t * t * (3 - 2 * t)
                return p + (q - p) * t
        return key[-1][1]
    out = []
    for j in range(nl):
        d = j / (nl - 1)
        pts = [(v * 12, y0 + j * gap - amp(v) * (1 - d) ** 1.35 * math.sin(v * 2 * math.pi / 5.6 - j * .34)) for v in [x * .5 for x in range(201)]]
        mid = [((a[0] + b[0]) / 2, (a[1] + b[1]) / 2) for a, b in zip(pts, pts[1:])]
        p = f'M0 {pts[0][1]:.1f}' + ''.join(f'Q{a[0]:.0f} {a[1]:.1f} {m[0]:.0f} {m[1]:.1f}' for a, m in zip(pts[1:], mid[1:])) + f'L1200 {pts[-1][1]:.1f}'
        out.append(f'<path d="{p}" opacity="{1 - .8 * d:.2f}"/>')
    return f'<svg class="wv" viewBox="0 0 1200 {H}" preserveAspectRatio="none" aria-hidden="true"><g fill="none" stroke="#dfe9dc" stroke-width="1.4">{"".join(out)}</g></svg>'


DOTS = ('<svg class="dots" viewBox="0 0 80 60" aria-hidden="true">'  # 20 × 15 = 300
        '<pattern id="zj" width="4" height="4" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.15" fill="#e9b98f"/></pattern>'
        '<rect width="80" height="60" fill="url(#zj)"/></svg>')

CSS = r'''
:root{--c:#b0562f;--y:#8f5f28;--yb:#faf0dc;--w0:#0f3335;--w1:#164a4d;--w2:#2a6d6f}
.g{padding-left:max(5vw,20px,env(safe-area-inset-left,0px));padding-right:max(5vw,20px,env(safe-area-inset-right,0px))}
.g>.in{max-width:1240px;margin:0 auto}
.bar{padding-left:max(5vw,20px,calc(50% - 620px));padding-right:max(5vw,20px,calc(50% - 620px))}
h1,h2,h3{font-family:var(--serif);font-weight:500;color:var(--head);margin:0}
p{margin:0}
.hero{--h:clamp(540px,100svh - 112px,780px);--z:clamp(92px,13.9vw,204px);--w:59%;position:relative;overflow:hidden;color:#1b3638}
.hero .sea0,.hero canvas{position:absolute;left:0;right:0;bottom:0;top:var(--w);width:100%;height:calc(100% - var(--w))}
.hero canvas{opacity:0;transition:opacity .9s}.hero.gl canvas{opacity:1}
.hero .sea0{background:linear-gradient(#fbfaec,#dfe9dd 12%,#b4cfc5 40%,#8ab3ab 72%,#6da09c)}
.hero .in{position:relative;height:var(--h)}
.hero .kick{position:absolute;left:0;right:0;top:clamp(26px,4.4vh,44px);margin:0;text-align:center}
.hero h1{position:absolute;left:0;right:0;bottom:calc(100% - var(--w));margin:0 0 calc(var(--z)*-.045);text-align:center;font-family:"zj",var(--serif);font-weight:400;font-size:var(--z);line-height:1;letter-spacing:.2em;text-indent:.2em;color:#17302f;white-space:nowrap}
.hero h1::after{content:attr(data-t);position:absolute;left:0;right:0;top:.93em;transform:scaleY(-1);opacity:.28;-webkit-mask:linear-gradient(transparent 10%,#000);mask:linear-gradient(transparent 10%,#000)}
.hero.gl h1::after{content:none}
.vq{position:absolute;right:0;bottom:calc(100% - var(--w) + 34px);writing-mode:vertical-rl;font-family:"zj",var(--serif);font-size:clamp(19px,1.65vw,24px);line-height:1.75;letter-spacing:.2em;color:#2c4a4b}
.go{position:absolute;left:0;right:0;bottom:clamp(26px,4.6vh,46px);display:flex;justify-content:center;flex-wrap:wrap;gap:14px}
.go a{border:1px solid #164a4d;background:#164a4d;color:#FFFEF2;padding:9px 22px;font-size:15px;line-height:1.6}
.go a+a{background:rgba(255,254,242,.72);color:#17302f;border-color:rgba(23,48,47,.55)}
.go a:hover,.go a:focus-visible{background:#FFFEF2;color:var(--c);border-color:#FFFEF2}
.sec{position:sticky;top:0;z-index:5;background:var(--bg);border-bottom:1px solid var(--line)}
.sec .in{display:flex;gap:0 30px;overflow-x:auto;scrollbar-width:none}
.sec a{flex:none;border:0;border-bottom:2px solid transparent;color:var(--soft);font-size:15px;padding:12px 0 10px}
.sec a:hover,.sec a[aria-current]{color:var(--head);border-bottom-color:var(--c)}
html{scroll-padding-top:70px}

.yy{padding-top:clamp(48px,7vw,96px);padding-bottom:clamp(48px,7vw,96px)}
.yy h2{margin-bottom:clamp(28px,3.4vw,48px)}
.yy section{display:grid;grid-template-columns:minmax(0,4fr) minmax(0,8fr);gap:0 clamp(28px,5vw,80px)}
.yy section+section{margin-top:clamp(52px,6vw,88px)}
.yy h3,.lv,.rw .q,.pt .q{word-break:keep-all;overflow-wrap:anywhere}
.yy h3{font-size:clamp(23px,2.3vw,29px);line-height:1.5;letter-spacing:.06em;text-wrap:balance}
@media(min-width:1000px){.yy h3{position:sticky;top:88px;align-self:start}}
.tx{max-width:700px}
.tx p+p,.tx ul+p,.tx p+ul,.fg+p,.tx p+.fg{margin-top:1.15em}
.tx b,.dt b{font-weight:600;color:var(--head)}
.tx ul{list-style:none;padding:0;margin:0}
.tx li{padding:14px 0;border-top:1px solid var(--line)}
.tx li:last-child{border-bottom:1px solid var(--line)}
.six{display:flex;flex-wrap:wrap;gap:4px 1.1em;font-family:var(--serif);font-size:clamp(20px,2.1vw,26px);line-height:1.7;color:var(--c);letter-spacing:.08em}
.c3{display:grid;grid-template-columns:60.5fr 32.5fr 7fr;gap:3px;height:74px;margin-top:1.6em}
.c3 a{border:0;color:#FFFEF2;font-family:var(--serif);font-size:19px;letter-spacing:.06em;padding:8px 12px;line-height:1.4;white-space:nowrap;background:var(--w2)}
.c3 a:nth-child(2){background:var(--w0)}.c3 a:nth-child(3){background:var(--c);padding:0;display:grid;place-items:center;writing-mode:vertical-rl;font-size:16px}
.c3 small{display:block;font-family:var(--sans);font-size:13px;letter-spacing:.02em;opacity:.86}
.c3+ul li:first-child{border-top:0}
.tw2{display:grid;grid-template-columns:auto repeat(5,minmax(0,1fr));gap:6px;margin:1.6em 0;font-family:var(--serif)}
.tw2 span{font-family:var(--sans);font-size:14px;color:var(--soft);padding:0 0 4px;border-bottom:1px solid var(--line);margin-bottom:4px}
.tw2 em{font-style:normal;align-self:center;font-size:17px;color:var(--head);padding-right:14px;line-height:1.5}
.tw2 em small{display:block;font:13px/1.5 var(--sans);color:var(--soft)}
.tw2 a{border:0;min-height:76px;padding:10px 12px;background:#e4ebe0;color:var(--w0);font-size:16px;line-height:1.45}
.tw2 a b{display:block;font-weight:500;font-size:14px;opacity:.7;color:inherit}
.tw2 a.b{background:var(--w2);color:#FFFEF2}
.tw2 a.d{background:var(--c);color:#FFFEF2}
.tw2 a:hover,.tw2 a:focus-visible{outline:2px solid var(--head);outline-offset:1px}

.sea{background:var(--w0);color:#dfe9dc;padding-top:clamp(40px,5vw,72px);padding-bottom:clamp(28px,3vw,44px)}
.sea h2{color:#FFFEF2;font-size:clamp(30px,3.6vw,44px);letter-spacing:.12em;line-height:1.3}
.sea .in>p{margin-top:10px;font-size:16px;color:#bccdb9;max-width:44em}
.mp{position:relative;margin-top:34px}
.cp,.lb,.ph4{display:grid}
.cp{grid-template-columns:60.5fr 32.5fr 7fr}
.cp span{border-left:1px solid rgba(223,233,220,.45);padding:0 0 12px 9px;font-size:14px;white-space:nowrap;color:#bccdb9}
.lb{position:relative;grid-template-columns:6fr 7fr 10fr 9fr 14fr 14fr 9fr 11fr 13fr 7fr;height:clamp(280px,28vw,390px)}
.lb a{border:0;border-left:1px solid rgba(223,233,220,.22);color:#FFFEF2;padding:6px 6px 0 9px;font-family:var(--serif);font-size:16px;line-height:1.45;position:relative;z-index:1}
.lb a b{display:block;font-weight:500;font-size:clamp(20px,2.1vw,27px);line-height:1.3;color:#e9b98f}
.lb a:hover,.lb a:focus-visible{background:linear-gradient(rgba(223,233,220,.16),rgba(223,233,220,0))}
.wv{position:absolute;left:0;top:0;width:100%;height:100%;pointer-events:none}
.wv path{vector-effect:non-scaling-stroke}
.dots{position:absolute;right:0;width:6.4%;bottom:52.4%;pointer-events:none}
.ph4{grid-template-columns:46fr 34fr 13fr 7fr;font-size:14px;color:#bccdb9}
.ph4 span{border-top:1px solid rgba(223,233,220,.45);margin-right:6px;padding:8px 0 0}

.mapw{padding-top:clamp(20px,3vw,36px);padding-bottom:clamp(48px,6vw,88px)}
.key{display:flex;flex-wrap:wrap;gap:6px 22px;align-items:center;font-size:14px;color:var(--soft);padding:6px 0 0}
.key i{display:inline-block;width:26px;height:18px;background:var(--c);vertical-align:-4px;margin-right:8px}
.key i.y{background:var(--yb);border:1px solid #e8d8b8}
.key+.ch{margin-top:26px}
@media(hover:none){.hv{display:none}.cap{display:none}}
.ch{display:flex;flex-wrap:wrap;align-items:baseline;gap:2px 20px;margin-top:clamp(38px,4.6vw,64px);padding-bottom:12px;border-bottom:2px solid var(--head)}
.ch h3{font-size:clamp(24px,2.4vw,30px);letter-spacing:.1em}
.ch p{font-size:15px;color:var(--soft)}
.rw{display:grid;grid-template-columns:64px minmax(0,1fr) 722px;gap:0 24px;padding:26px 0 24px;border-bottom:1px solid var(--line)}
.rw>b{font-family:var(--serif);font-weight:500;font-size:40px;line-height:1.1;color:var(--w2)}
.rw h4{margin:0;font-family:var(--serif);font-weight:500;font-size:22px;line-height:1.4;letter-spacing:.06em}
.rw h4 a{border:0}.rw h4 a:hover{border-bottom:1px solid}
.rw .q{margin-top:6px;font-size:16px;line-height:1.7;max-width:23em}
.rw .m{margin-top:10px;font-size:14px;color:var(--soft)}
.rw .m a{color:var(--c);border:0;margin-left:14px}.rw .m a:hover{text-decoration:underline;text-underline-offset:4px}
.bx{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(auto-fill,46px);gap:10px 6px}
.bx a{display:grid;place-items:center;border:0;letter-spacing:0}
.bx .j{height:40px;background:var(--c);color:#FFFEF2;font-size:16px;font-variant-numeric:tabular-nums}
.bx .y{height:24px;background:var(--yb);color:var(--y);font-size:12px;letter-spacing:.06em}
.bx .j:hover,.bx .j:focus-visible{background:var(--head)}
.bx .y:hover,.bx .y:focus-visible{background:var(--y);color:#FFFEF2}
.cap{margin-top:12px;font-size:14px;line-height:1.7;color:var(--soft);min-height:1.7em}
.nt{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px clamp(28px,5vw,72px);margin-top:28px;font-size:14px;line-height:1.85;color:var(--soft)}

.st{background:var(--sand);padding-top:clamp(48px,6vw,88px);padding-bottom:clamp(48px,6vw,88px)}
.yy h2,.st h2,.dt>.in>h2{font-size:clamp(30px,3.6vw,44px);letter-spacing:.12em;line-height:1.3}
.st .in>p{margin-top:10px;color:var(--soft)}
.st ul{list-style:none;margin:28px 0 0;padding:0;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:0 clamp(28px,5vw,72px)}
.st li{padding:18px 0;border-top:1px solid #cfccbf}
.st li b{display:block;font-family:var(--serif);font-weight:500;font-size:20px;line-height:1.5;color:var(--head);margin-bottom:4px}
.st li a{color:var(--c);border-bottom-color:rgba(176,86,47,.35)}
.st li a:hover{border-bottom-color:var(--c)}

.dt{padding-top:clamp(48px,6vw,88px);padding-bottom:clamp(40px,5vw,72px)}
.cb{margin:clamp(48px,6vw,84px) 0 0;background:var(--w0);color:#dfe9dc;padding:22px clamp(18px,2.4vw,32px);display:flex;flex-wrap:wrap;align-items:baseline;gap:4px 24px}
.cb h3{color:#FFFEF2;font-size:clamp(24px,2.6vw,32px);letter-spacing:.1em}
.dt>.in>h2+.cb{margin-top:32px}
.pt{display:grid;grid-template-columns:64px minmax(0,1fr);gap:0 24px;padding-top:clamp(36px,4.4vw,60px);position:relative}
.pt::before{content:"";position:absolute;left:21px;top:0;bottom:0;width:1px;background:#b9c9b8}
.pt>i{font-style:normal;position:relative;z-index:1;align-self:start;width:43px;height:43px;display:grid;place-items:center;border-radius:50%;background:var(--w2);color:#FFFEF2;font-family:var(--serif);font-size:20px}
.pt h4{margin:0;font-family:var(--serif);font-weight:500;font-size:clamp(23px,2.3vw,28px);line-height:1.5;letter-spacing:.06em;color:var(--head)}
.pt h4 small{font:14px/1.6 var(--sans);letter-spacing:.03em;color:var(--soft);margin-left:14px;white-space:nowrap}
.rw .q,.pt .q,.lv,.lb a{text-wrap:balance}
.pt .q{font-family:var(--serif);font-size:19px;line-height:1.7;color:var(--c);margin:4px 0 18px}
.pt .mn{display:grid;grid-template-columns:minmax(0,7fr) minmax(0,5fr);gap:0 clamp(32px,4.4vw,64px);align-items:start}
.pt .tx{max-width:640px}
.pt .tx a{border-bottom:1px solid rgba(176,86,47,.45)}.pt .tx a:hover{color:var(--c)}
/* 每卷一句话：右手边竖排。外粗内细两道框、四角内凹，照旧书的版框；一卷一行，卷次和句子之间一道细栏线 */
.pt details{border:16px solid transparent;border-image:FRAME 24 fill/24px}
.pt summary{list-style:none;pointer-events:none;text-align:center;font-family:var(--serif);font-size:18px;line-height:1.5;letter-spacing:.3em;text-indent:.3em;color:var(--head);padding:12px 0 14px;margin:0 8px;border-bottom:1px solid #cdb787}
.pt summary::-webkit-details-marker{display:none}
.pt summary small{display:block;font:13px/1.6 var(--sans);letter-spacing:.06em;text-indent:0;color:var(--y)}
.pv{list-style:none;margin:0 8px;padding:0 0 6px}
.pv li{display:grid;grid-template-columns:minmax(0,1fr) auto;align-items:stretch;border-bottom:1px solid #ebe1c8}
.pv li:last-child{border-bottom:0}
.pv a{border:0}
.pv .l{display:grid;grid-template-columns:5em minmax(0,1fr);align-items:center;font-size:15px;line-height:1.6;color:var(--ink,#333)}
.pv .l b{align-self:stretch;padding-left:3px;display:flex;align-items:center;font-family:var(--serif);font-weight:500;font-size:16px;letter-spacing:.06em;white-space:nowrap;color:var(--c);border-right:1px solid #ebe1c8}
.pv .l span{padding:10px 4px 10px 15px;word-break:keep-all;overflow-wrap:anywhere}
.pv .y{display:flex;align-items:center;padding:0 2px 0 10px;font-size:13px;letter-spacing:.08em;color:var(--y)}
.pv li:hover,.pv li:focus-within{background:linear-gradient(90deg,rgba(226,199,139,0),rgba(226,199,139,.24) 12%,rgba(226,199,139,.24) 88%,rgba(226,199,139,0))}
.pv .l:hover span,.pv .l:focus-visible span{color:var(--c)}.pv .y:hover,.pv .y:focus-visible{color:var(--c);text-decoration:underline;text-underline-offset:4px}
.lv{grid-column:2/-1;margin-top:clamp(26px,3vw,40px);position:relative;font-family:var(--serif);font-size:clamp(19px,1.9vw,23px);line-height:1.75;color:var(--w1);max-width:34em}
.lv::before{content:"";position:absolute;left:-73px;top:.7em;width:9px;height:9px;border-radius:50%;background:var(--bg);border:2px solid var(--w2)}
.lv small{display:block;font:14px/1.7 var(--sans);color:var(--soft)}
.pt:last-of-type.end::before{bottom:auto;height:60px}

@media(max-width:1180px){
.rw{grid-template-columns:48px minmax(0,1fr);gap:0 14px}.rw .rt{grid-column:2;margin-top:16px}.rw>b{font-size:32px}
.pt{grid-template-columns:52px minmax(0,1fr);gap:0 14px}.lv{grid-column:2}.lv::before{left:-50px}
}
@media(max-width:1000px){.pt .mn{grid-template-columns:minmax(0,1fr)}.pt details{margin-top:28px}.lb a{font-size:0;padding:4px 0 0 6px}.lb a b{font-size:18px}}
@media(max-width:760px){
.hero{--h:min(600px,100svh - 60px);--z:min(25.5vw,120px);--w:57%}
.hero h1{letter-spacing:.1em;text-indent:.1em}
.vq{right:0;left:0;bottom:auto;top:76px;writing-mode:horizontal-tb;text-align:center;font-size:18px;line-height:1.8;letter-spacing:.24em;text-indent:.24em}
.go a{padding:8px 17px}
.yy section{grid-template-columns:minmax(0,1fr);gap:16px}
.st ul,.nt{grid-template-columns:minmax(0,1fr)}
.c3{height:auto;grid-template-columns:60.5fr 32.5fr 7fr}.c3 a{font-size:16px;padding:8px 9px;min-height:64px}
.tw2{grid-template-columns:repeat(5,minmax(0,1fr));gap:4px}.tw2 em{grid-column:1/-1;padding:8px 0 0}.tw2 em small{display:inline;margin-left:8px}.tw2 span{font-size:13px}.tw2 a{padding:8px 7px;font-size:14px;min-height:92px}.tw2 .e0{display:none}
.cp span{font-size:13px;padding-left:5px}.cp span small{display:none}
.lb{height:220px}.lb a{padding-left:3px}.lb a b{font-size:15px}
.dots{display:none}
.ph4{font-size:12px}.ph4 span{margin-right:3px;text-wrap:balance}.ph4 span:last-child{margin-right:0;white-space:nowrap}
.rw{grid-template-columns:38px minmax(0,1fr);gap:0 8px}.rw .rt{grid-column:1/-1}.rw>b{font-size:28px}
.bx{grid-template-columns:repeat(auto-fill,minmax(44px,1fr))}
.pt{grid-template-columns:34px minmax(0,1fr);gap:0 12px}.pt>i{width:34px;height:34px;font-size:16px}.pt::before{left:16px}.lv::before{left:-35px}
.pt h4 small{display:block;margin:0}.pt details{position:relative;margin-left:-46px}.pt details:not([open]) summary{border:0}
.pt summary{pointer-events:auto;cursor:pointer;margin:0}.pt summary small{display:none}.pt summary::after{content:"收起";display:block;font:13px/1.6 var(--sans);letter-spacing:.06em;text-indent:0;color:var(--y)}.pt details:not([open]) summary::after{content:"展开"}
.pv{margin:0}.pv .l{grid-template-columns:4.9em minmax(0,1fr)}.pv .l span{padding-left:12px;word-break:normal;text-wrap:pretty}
}
'''

# 旧书版框（文武边）：外粗内细两道线，四角内凹。border-image 按 24px 切九块
FRAME = ('<svg xmlns="http://www.w3.org/2000/svg" width="96" height="96">'
         '<path d="M11 1.5H85A9.5 9.5 0 0 0 94.5 11V85A9.5 9.5 0 0 0 85 94.5H11A9.5 9.5 0 0 0 1.5 85V11A9.5 9.5 0 0 0 11 1.5Z" fill="#fffdf4" stroke="#b9995a" stroke-width="1.5"/>'
         '<path d="M15.5 6.5H80.5A10 10 0 0 0 89.5 15.5V80.5A10 10 0 0 0 80.5 89.5H15.5A10 10 0 0 0 6.5 80.5V15.5A10 10 0 0 0 15.5 6.5Z" fill="none" stroke="#dcc892"/></svg>')
CSS = CSS.replace('FRAME', 'url("data:image/svg+xml,' + FRAME.replace('"', "'").replace('#', '%23') + '")', 1)

JS = r'''
(async()=>{ // 页头的水：近处波大，远处平；映着天光和书名的倒影；手划过去有涟漪
const h=document.querySelector('.hero'),c=h.querySelector('canvas'),g=c.getContext('webgl',{alpha:false,antialias:false});if(!g)return;
const FS=`precision highp float;uniform vec2 R;uniform float T,P;uniform sampler2D I;uniform vec4 D[6];
float h2(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*f*(f*(f*6.-15.)+10.);return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y)-.5;}
float wave(vec2 p){float t=T*.22;return n(p*vec2(.55,1.)+vec2(t*.7,t))*1.+n(p*vec2(1.2,2.1)+vec2(-t*.9,t*1.3)+7.)*.42+n(p*vec2(2.6,4.6)+vec2(t*1.2,-t*1.6)+19.)*.15+n(p*vec2(6.,9.)+vec2(-t*1.8,t*2.2)+31.)*.045;}
void main(){vec2 q=vec2(gl_FragCoord.x,R.y-gl_FragCoord.y)/P;float W=R.x/P,H=R.y/P;float d=q.y/H;
float z=1./(d*1.5+.16);vec2 p=vec2((q.x-W*.5)*.0062*z,z*5.6);
float e=.08;float a=wave(p),sx=(wave(p+vec2(e,0))-a)/e,sy=(wave(p+vec2(0,e))-a)/e;
vec2 dr=vec2(0);for(int i=0;i<6;i++){vec4 k=D[i];float t=T-k.z;if(k.w>0.&&t>0.&&t<6.){vec2 v=vec2(q.x-k.x,(q.y-k.y)*(2.6-1.1*d));float r=length(v),f=r-t*46.;float m=exp(-f*f/260.)*exp(-t*.75)*k.w;float s=cos(f*.32)*m;dr+=s*v/max(r,1.);}}sx+=dr.x*1.5;sy+=dr.y*1.5;
float near=smoothstep(0.,.55,d);
vec3 col=mix(vec3(.984,.98,.925),vec3(.86,.905,.855),smoothstep(0.,.13,d));col=mix(col,vec3(.69,.80,.765),smoothstep(.06,.42,d));col=mix(col,vec3(.52,.685,.66),smoothstep(.34,.78,d));col=mix(col,vec3(.40,.59,.58),smoothstep(.7,1.08,d));
float s=sy*.62+sx*.2;float amp=mix(.03,.15,near);
col+=(vec3(.99,.985,.94)-col)*smoothstep(0.,1.5,s)*mix(.34,.6,near);col-=vec3(.15,.09,.085)*smoothstep(0.,1.5,-s)*mix(.35,.85,near);
float gl=smoothstep(.75,1.5,s+a*.4);col=mix(col,vec3(1.,.998,.965),gl*.22*near);
float Y=7.5*log(1.+5.*d),X=q.x*.0055;vec2 o=vec2(n(vec2(X,Y-T*.32))*mix(5.,40.,d)+n(vec2(X*2.3+9.,Y*2.2+T*.45))*mix(1.5,15.,d),n(vec2(X*1.6+5.,Y*1.3-T*.3))*mix(1.,22.,d))+dr*mix(5.,14.,d);float m=0.,w=0.;float bl=mix(1.6,10.,d);
for(int i=-4;i<=4;i++){float f=float(i)/4.;float k=1.-f*f*.8;vec2 u=vec2(q.x+o.x+f*bl*.35,q.y*1.02+o.y+f*bl);m+=texture2D(I,vec2(u.x/W,u.y/H)).r*k*step(0.,u.y);w+=k;}
m/=w;float fade=mix(.8,.0,smoothstep(.0,.86,d));col=mix(col,vec3(.085,.215,.22),m*fade);
col+=(h2(gl_FragCoord.xy)-.5)/200.;gl_FragColor=vec4(col,1.);}`;
const sh=(t,s)=>{const o=g.createShader(t);g.shaderSource(o,s);g.compileShader(o);if(!g.getShaderParameter(o,g.COMPILE_STATUS))console.warn(g.getShaderInfoLog(o));return o};
const pr=g.createProgram();g.attachShader(pr,sh(g.VERTEX_SHADER,'attribute vec2 a;void main(){gl_Position=vec4(a,0,1);}'));g.attachShader(pr,sh(g.FRAGMENT_SHADER,FS));g.linkProgram(pr);if(!g.getProgramParameter(pr,g.LINK_STATUS))return;g.useProgram(pr);
g.bindBuffer(g.ARRAY_BUFFER,g.createBuffer());g.bufferData(g.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),g.STATIC_DRAW);g.enableVertexAttribArray(0);g.bindAttribLocation(pr,0,'a');g.vertexAttribPointer(g.getAttribLocation(pr,'a'),2,g.FLOAT,false,0,0);
const U=k=>g.getUniformLocation(pr,k),uR=U('R'),uT=U('T'),uP=U('P'),uD=U('D[0]'),drops=new Float32Array(24);let di=0,on=true,last=0,t0=0;
await document.fonts.load('100px zj','宗鏡錄');g.bindTexture(g.TEXTURE_2D,g.createTexture());
for(const[k,v]of[[g.TEXTURE_WRAP_S,g.CLAMP_TO_EDGE],[g.TEXTURE_WRAP_T,g.CLAMP_TO_EDGE],[g.TEXTURE_MIN_FILTER,g.LINEAR],[g.TEXTURE_MAG_FILTER,g.LINEAR]])g.texParameteri(g.TEXTURE_2D,k,v);
const size=()=>{const b=c.getBoundingClientRect();if(b.width<2||b.height<2)return;const d=Math.min(devicePixelRatio||1,b.width>1500?1.25:2);c.width=Math.round(b.width*d);c.height=Math.round(b.height*d);g.viewport(0,0,c.width,c.height);
// 书名照着页面上的位置画进一张小图，上下翻过来，给水面当倒影
const k=document.createElement('canvas'),x=k.getContext('2d'),q=Math.min(2,d);k.width=Math.min(4096,b.width*q);k.height=Math.ceil(b.height*q);const kx=k.width/b.width;x.fillStyle='#000';x.fillRect(0,0,k.width,k.height);x.setTransform(kx,0,0,-q,0,0);
const s=h.querySelector('h1'),fs=parseFloat(getComputedStyle(s).fontSize);x.font=`${fs}px zj`;x.fillStyle='#fff';const as=x.measureText('宗').fontBoundingBoxAscent;
for(const e of s.children){const r=e.getBoundingClientRect();x.fillText(e.textContent,r.left-b.left,r.top+as-b.top)}
g.texImage2D(g.TEXTURE_2D,0,g.RGBA,g.RGBA,g.UNSIGNED_BYTE,k);g.uniform2f(uR,c.width,c.height);g.uniform1f(uP,d)};
const draw=t=>{g.uniform1f(uT,t);g.uniform4fv(uD,drops);g.drawArrays(g.TRIANGLES,0,3)};
const drop=(x,y,f)=>{drops.set([x,y,t0,f],di*4);di=(di+1)%6};
const still=matchMedia('(prefers-reduced-motion:reduce)').matches;let auto=2.2;
const tick=t=>{requestAnimationFrame(tick);if(!on||document.hidden||t-last<30)return;last=t;t0=20+t/1000;if(t/1000>auto){auto=t/1000+6;drop(c.clientWidth*(.3+Math.random()*.4),c.clientHeight*(.3+Math.random()*.35),.8)}draw(t0)};
size();draw(20);h.classList.add('gl');c.addEventListener('webglcontextlost',()=>{h.classList.remove('gl');on=false});new ResizeObserver(()=>{size();draw(t0||20)}).observe(c);new IntersectionObserver(e=>on=e[0].isIntersecting).observe(h);
if(!still){let lx=0,ly=0;h.addEventListener('pointermove',e=>{const b=c.getBoundingClientRect(),x=e.clientX-b.left,y=e.clientY-b.top;if(y>8&&Math.hypot(x-lx,y-ly)>70){lx=x;ly=y;drop(x,y,.7)}});requestAnimationFrame(tick)}
})();
{const cap=e=>{const a=e.target.closest('.bx a');if(!a)return;const c=a.closest('.rt').querySelector('.cap');c.textContent=a.closest('li').dataset.s};
const back=e=>{const r=e.target.closest('.rt');if(!r||r.contains(e.relatedTarget))return;r.querySelector('.cap').textContent=''};
for(const t of['mouseover','focusin'])document.addEventListener(t,cap);for(const t of['mouseout','focusout'])document.addEventListener(t,back);
if(matchMedia('(max-width:760px)').matches)for(const d of document.querySelectorAll('.pt details'))d.open=false;
const ls=[...document.querySelectorAll('.sec a')],io=new IntersectionObserver(es=>{for(const x of es)if(x.isIntersecting)for(const l of ls)l.toggleAttribute('aria-current',l.hash==='#'+x.target.id)},{rootMargin:'-30% 0px -65% 0px'});
for(const l of ls)io.observe(document.querySelector(l.hash))}
'''


def blocks(bs):
    out = []
    for kind, x in bs:
        if kind == 'p':
            out.append(f'<p>{inline(x)}</p>')
        elif kind == 'ul':
            out.append('<ul>' + ''.join(f'<li>{inline(i)}</li>' for i in x) + '</ul>')
    return ''.join(out)


def intro(doc, chaps):
    ps = [p for c in chaps for p in c[3]]
    pl = lambda k, c='': f'<a href="#p{k}"{f" class={c}" if c else ""}><b>{cn(k)}</b>{E(ps[k - 1]["nm"])}</a>'
    out = []
    for t, bs in doc['引言']:
        h = blocks(bs)
        if '三章' in t:  # 三章长短，按卷数画
            bar = '<div class="c3">' + ''.join(
                f'<a href="#z{i}">{E(c[0])}{f"<small>{n}</small>" if n else ""}</a>' for n, i, c in zip(('六十卷半', '三十二卷半', ''), (1, 2, 3), chaps)) + '</div>'
            h = h.replace('<ul>', bar + '<ul>', 1)
        if '两遍' in t:
            fig = ('<div class="tw2"><span class="e0"></span><span>为什么学</span><span style="grid-column:span 3">把道理讲清楚</span><span>动手去做</span>'
                   '<em>头一遍<small>讲得大</small></em>' + pl(1) + pl(2, 'b') + pl(3, 'b') + pl(4, 'b') + pl(5, 'd')
                   + '<em>第二遍<small>讲得细</small></em><i></i>' + pl(6, 'b') + pl(7, 'b') + pl(8, 'b') + pl(9, 'd') + '</div>')
            h = h.replace('<ul>', fig + '<ul>', 1)
        out.append(f'<section><h3>{E(t)}</h3><div class="tx">{h}</div></section>')
    return ''.join(out)


def page():
    doc = load()
    chaps = parts(doc)
    ps = [p for c in chaps for p in c[3]]
    notes = [x for _, bs in doc['全书地图'] for k, x in bs if k == 'p']

    def bx(p):
        return ('<ol class="bx">' + ''.join(
            f'<li data-s="卷{cn(v)}：{E(s)}"><a class="j" href="{lect(v)}" aria-label="卷{cn(v)}讲义">{v}</a><a class="y" href="{yuan(v)}" aria-label="卷{cn(v)}原文">原文</a></li>'
            for v, s in p['vols'].items()) + '</ol>')
    rows = ''
    for c, say, rng, pp in chaps:
        rows += f'<div class="ch"><h3>{E(c)}</h3><p>{E(say)}　{E(rng)}</p></div>'
        for p in pp:
            rows += (f'<div class="rw"><b>{cn(p["k"])}</b><div><h4><a href="#p{p["k"]}">{E(p["nm"])}</a></h4><p class="q">{E(p["q"])}</p>'
                     f'<p class="m">{E(p["rng"])}<a href="#p{p["k"]}">这一部细讲</a></p></div>'
                     f'<div class="rt">{bx(p)}<p class="cap"></p></div></div>')
    link = lambda s: re.sub(f'卷({CNN})', lambda m: f'<a href="{lect(num(m.group(1)))}">{m.group(0)}</a>', s)
    lead, ul = (b[1] for b in doc['从哪里读起'][0][1])
    start = ''.join('<li>' + (lambda b, r: f'<b>{E(b.rstrip("："))}</b>{link(E(r.strip()))}')(*re.match(r'\*\*(.+?)\*\*(.*)', x).groups()) + '</li>' for x in ul)
    det = ''
    for i, (c, say, rng, pp) in enumerate(chaps, 1):
        det += f'<div class="cb" id="z{i}"><h3>{E(c)}</h3><p>{E(say)}　{E(rng)}</p></div>'
        for p in pp:
            vs = ''.join(f'<li><a class="l" href="{lect(v)}" aria-label="卷{cn(v)}讲义：{E(t)}"><b>卷{cn(v)}</b><span>{E(t)}</span></a><a class="y" href="{yuan(v)}" aria-label="卷{cn(v)}原文">原文</a></li>' for v, t in p['vols'].items())
            det += (f'<section class="pt{"" if p["left"] else " end"}" id="p{p["k"]}"><i>{cn(p["k"])}</i><div class="mn"><div class="bd"><h4>{E(p["nm"])}<small>{E(p["rng"])}</small></h4>'
                    f'<p class="q">{E(p["q"])}</p><div class="tx">{link(blocks(p["body"]))}</div></div>'
                    f'<details open><summary>每卷一句话<small>点一行，读那一卷</small></summary><ol class="pv">{vs}</ol></details></div>'
                    + (f'<p class="lv"><small>留下的疑问</small>{E(p["left"])}</p>' if p['left'] else '') + '</section>')
    lb = ''.join(f'<a href="#p{p["k"]}" title="{E(p["nm"])}，{E(p["rng"])}"><b>{cn(p["k"])}</b>{E(p["nm"])}</a>' for p in ps)
    cp = ''.join(f'<span>{E(c[0]) if i < 2 else "引证"}</span>' for i, c in enumerate(chaps))
    from md2html import CSS as RCSS, FONT
    return f'''<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>宗镜录 · 茶边读经</title>
<meta name="claude:search" content="《宗镜录》一百卷的引言和全书地图：三章、十部，一个疑问接着一个疑问。每一卷有讲义和原文，排成小方块，点开就读。">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>{FONT}
<style>{RCSS}{CSS}@font-face{{font-family:zj;src:url({zi()}) format("woff2");font-display:block}}</style></head>
<body>
<nav class="bar"><a class="nm" href="../index.html">茶边读经</a><a href="../zong.html">宗门</a><a href="../index.html#map">目录地图</a></nav>
<header class="hero g"><div class="sea0"></div><canvas aria-hidden="true"></canvas><div class="in">
<p class="kick"><a href="../zong.html">宗门</a> · 永明延寿 集 · 一百卷</p>
<h1 aria-label="宗镜录" data-t="宗鏡錄"><span>宗</span><span>鏡</span><span>錄</span></h1>
<p class="vq" aria-label="举一心为宗，照万法如镜">舉一心為宗<br>照萬法如鏡</p>
<p class="go"><a href="#yin">从引言读起</a><a href="#map">直接选一卷</a></p>
</div></header>
<nav class="sec g" aria-label="本页"><div class="in"><a href="#yin">引言</a><a href="#map">全书地图</a><a href="#qi">从哪里读起</a><a href="#xi">十部细讲</a></div></nav>
<main>
<div class="g yy" id="yin"><div class="in"><h2>引言</h2>{intro(doc, chaps)}</div></div>
<div id="map">
<div class="g sea"><div class="in"><h2>全书地图</h2><p>从左到右是一百卷。前五部认水，水面是平的；第六部起了浪；第九部，浪又平下去。</p>
<div class="mp"><div class="cp">{cp}</div><div class="lb">{waves(ps)}{DOTS}{lb}</div><div class="ph4"><span>认水</span><span>看波</span><span>从波回到水</span><span>作证</span></div></div></div></div>
<div class="g mapw"><div class="in"><p class="key"><span><i></i>讲义</span><span><i class="y"></i>原文，附白话对照</span><span class="hv">指着哪个方块，下面就写出那一卷讲什么</span></p>{rows}
<div class="nt">{"".join(f"<p>{E(x)}</p>" for x in notes)}</div></div></div>
</div>
<div class="g st" id="qi"><div class="in"><h2>从哪里读起</h2><p>{E(lead)}</p><ul>{start}</ul></div></div>
<div class="g dt" id="xi"><div class="in"><h2>十部细讲</h2>{det}</div></div>
</main>
<footer class="ft"><p>引言、地图和讲义由 AI 生成，是 AI 初稿，未经逐字校订。引文以 CBETA 为准。茶边读经（暂名）· 个人读书笔记，不是讲经说法。</p></footer>
<script>{JS}</script>
</body></html>'''


if __name__ == '__main__':
    import sys
    open(sys.argv[1], 'w', encoding='utf-8').write(page())
