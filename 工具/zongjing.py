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
# 书名“宗镜录”三个字（思源宋体 600）按 24 格一字压成的深浅表，从最低一行往上排，正好是倒影从水面往下的次序；字和字隔 2 格。
GLYPH = '''\
0000000002861000000000000000000002530000000233321000000000000186100000000000
0510000006998000000055000000018100048400004999999200000000000599800000000000
0085000356799100000299100000089800002981005975578100004500035679900000028500
0008810000299100000799000000059970000298005950016000029971000029900000599950
0001991000299100004994000000039896000069505950004000038999400029900006999520
0000499100299100029950000000039606403339905952000000000269971029900069950000
0000079820299100298300000000039600307979957979910000000000489329900397100000
0000029830299102730000000000039600007952222229920000000000023879900960000000
0000002000299100000000000000039600007930000008920000000000495039905684000000
0000000000399200000000000005579855517986666669920000000000995029917029820000
0355555555555555556999300001149739607930000008920000000007980029952003996100
0000000000000000000482000000039603007940000009940000000068400029950000682000
0000000000000000000000000000039600007976666669950000000000000029920000000000
0000000000000000000000000010039600003000000003200000066666666667766799799980
0683046666666679993000000016678877366666666666666200000000000000000199229710
0999100000000005930820000007300195000038201810596000000000000000000099202000
0399400000000000100793000004800010000079400781030000000013333333333399300000
0019622222222222222699600001950000000297000498300000000013333333333399300000
0005644444458644444599200000995555511542111374211000000000000000000099400000
0002100000049900000031000000696159424444597447993000000000000000000089400000
0000000000089800000000000000499002000000398000820000000066666666666699800000
0000000000498100000000000000299600000000795000000000000000000000000057000000
0000000000310000000000000000031000000001520000000000000000000000000000000000'''.split('\n')
WC, WR, WX, WF = 360, 38, 100, 6  # 水面宽、高多少格；书名从第几格起；几帧（一帧一帧换，水面微微动）


def water():
    """水面的马赛克图（一格一像素，页面上放大），几帧上下叠放 → data URI"""
    import numpy as np
    from PIL import Image
    rng = np.random.default_rng(961)
    hx = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)
    cols = [hx(c) for c in ('#e9ebdc', '#bccdb9', '#7fa79a', '#3f7f7c', '#1f5b5d', '#143f42', '#0f3335')]
    noise = np.asarray(Image.fromarray((rng.random((WR // 2 + 1, WC // 14 + 2)) * 255).astype('uint8')).resize((WC, WR), Image.BICUBIC), float) / 255 - .5
    grain = rng.normal(0, .022, (WR, WC))
    y, x = np.mgrid[0:WR, 0:WC]
    g = np.array([[int(c) for c in r] for r in GLYPH], float) / 9
    frames = []
    for f in range(WF):
        ph = 2 * math.pi * f / WF
        d = (y / (WR - 1)) ** .78 + noise * .2 + grain + .028 * np.sin(y * 1.9 + x * .045 + ph)
        d = np.clip(d, 0, 1) * (len(cols) - 1)
        i = np.minimum(d.astype(int), len(cols) - 2)
        pal = np.stack(cols)
        im = pal[i] * (1 - (d - i))[..., None] + pal[i + 1] * (d - i)[..., None]
        for r in range(len(g)):  # 倒影：越往下晃得越开，也越淡
            sh = round((.2 + 1.7 * r / len(g)) * math.sin(r * .85 + ph))
            row = np.zeros(WC)
            row[WX + sh:WX + sh + g.shape[1]] = g[r]
            k = (row * (.9 - .42 * r / len(g)))[:, None]
            im[r + 1] = im[r + 1] * (1 - k) + hx('#0c2629') * k
        frames.append(im)
    b = io.BytesIO()
    Image.fromarray(np.concatenate(frames).clip(0, 255).astype('uint8')).quantize(160, method=Image.Quantize.MAXCOVERAGE, dither=0).save(b, 'PNG', optimize=True)
    return 'data:image/png;base64,' + base64.b64encode(b.getvalue()).decode()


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
:root{--c:#b0562f;--y:#8f5f28;--yb:#faf0dc;--w0:#0f3335;--w1:#164a4d;--w2:#2a6d6f;--t:4px}
@media(min-width:640px){:root{--t:6px}}
@media(min-width:1000px){:root{--t:8px}}
@media(min-width:1700px){:root{--t:9px}}
.g{padding-left:max(5vw,20px,env(safe-area-inset-left,0px));padding-right:max(5vw,20px,env(safe-area-inset-right,0px))}
.g>.in{max-width:1240px;margin:0 auto}
.bar{padding-left:max(5vw,20px,calc(50% - 620px));padding-right:max(5vw,20px,calc(50% - 620px))}
h1,h2,h3{font-family:var(--serif);font-weight:500;color:var(--head);margin:0}
p{margin:0}
.hero{overflow:hidden;overflow:clip}
.sky{position:relative;padding-top:clamp(28px,5vw,64px)}
.sky .kick{margin:0 0 clamp(26px,4vw,48px)}
.sky h1{font-size:calc(24*var(--t));line-height:1;letter-spacing:calc(2*var(--t));font-weight:600;height:calc(25*var(--t));white-space:nowrap}
.vq{position:absolute;right:0;bottom:calc(3*var(--t));writing-mode:vertical-rl;font-family:var(--serif);font-size:23px;line-height:2;letter-spacing:.26em;color:var(--head)}
.water{position:relative;height:calc(38*var(--t))}
.water i{position:absolute;left:calc(-100*var(--t));top:0;width:calc(360*var(--t));height:calc(38*var(--t));background:var(--w1) 0 0/calc(360*var(--t)) calc(228*var(--t)) no-repeat;image-rendering:pixelated;animation:w 5.4s steps(6) infinite}
@keyframes w{to{background-position-y:calc(-228*var(--t))}}
@media(prefers-reduced-motion:reduce){.water i{animation:none}}
.water p{position:absolute;right:0;bottom:calc(4*var(--t));display:flex;flex-wrap:wrap;gap:12px}
.water a{border:1px solid #e9ebdc;color:#FFFEF2;padding:9px 20px;font-size:15px;line-height:1.6;background:rgba(15,51,53,.55)}
.water a:first-child,.water a:hover,.water a:focus-visible{background:#FFFEF2;color:var(--w0);border-color:#FFFEF2}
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
.pt{display:grid;grid-template-columns:64px minmax(0,7fr) minmax(0,5fr);gap:0 24px;padding-top:clamp(36px,4.4vw,60px);position:relative}
.pt::before{content:"";position:absolute;left:21px;top:0;bottom:0;width:1px;background:#b9c9b8}
.pt>i{font-style:normal;position:relative;z-index:1;align-self:start;width:43px;height:43px;display:grid;place-items:center;border-radius:50%;background:var(--w2);color:#FFFEF2;font-family:var(--serif);font-size:20px}
.pt h4{margin:0;font-family:var(--serif);font-weight:500;font-size:clamp(23px,2.3vw,28px);line-height:1.5;letter-spacing:.06em;color:var(--head)}
.pt h4 small{font:14px/1.6 var(--sans);letter-spacing:.03em;color:var(--soft);margin-left:14px;white-space:nowrap}
.rw .q,.pt .q,.lv,.lb a{text-wrap:balance}
.pt .q{font-family:var(--serif);font-size:19px;line-height:1.7;color:var(--c);margin:4px 0 18px}
.pt .bd{max-width:640px}
.pt .bd p:not(.q)+p{margin-top:1.1em}
.pt details{align-self:start;border-top:3px solid var(--w2);background:var(--sand);padding:12px 20px 14px;margin-left:clamp(0px,2vw,24px)}
.pt summary{cursor:pointer;font-size:14px;color:var(--soft);padding:2px 0 8px}
.pt details ol{list-style:none;margin:0;padding:0;font-size:15px;line-height:1.65}
.pt details li{display:grid;grid-template-columns:4.2em minmax(0,1fr);gap:0 10px;border-top:1px solid var(--line);padding:8px 0}
.pt details li a{border:0;color:var(--c);white-space:nowrap}
.pt details li a:hover{text-decoration:underline;text-underline-offset:4px}
.lv{grid-column:2/-1;margin-top:clamp(26px,3vw,40px);position:relative;font-family:var(--serif);font-size:clamp(19px,1.9vw,23px);line-height:1.75;color:var(--w1);max-width:34em}
.lv::before{content:"";position:absolute;left:-73px;top:.7em;width:9px;height:9px;border-radius:50%;background:var(--bg);border:2px solid var(--w2)}
.lv small{display:block;font:14px/1.7 var(--sans);color:var(--soft)}
.pt:last-of-type.end::before{bottom:auto;height:60px}

@media(max-width:1180px){
.rw{grid-template-columns:48px minmax(0,1fr);gap:0 14px}.rw .rt{grid-column:2;margin-top:16px}.rw>b{font-size:32px}
.pt{grid-template-columns:52px minmax(0,1fr);gap:0 14px}.pt details{grid-column:2;margin:22px 0 0}.lv{grid-column:2}.lv::before{left:-50px}
}
@media(max-width:1000px){.lb a{font-size:0;padding:4px 0 0 6px}.lb a b{font-size:18px}}
@media(max-width:760px){
.vq{font-size:17px;letter-spacing:.2em;top:clamp(24px,5vw,64px);bottom:auto;line-height:1.8}
.sky{padding-top:30px}.sky .kick{margin-bottom:128px;white-space:nowrap}
.water p{left:0;right:auto;bottom:22px}.water a{padding:8px 16px}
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
.pt h4 small{display:block;margin:0}.pt details{padding:10px 14px}
}
'''

JS = r'''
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
            vs = ''.join(f'<li><a href="{lect(v)}">卷{cn(v)}</a><span>{E(s)}</span></li>' for v, s in p['vols'].items())
            det += (f'<section class="pt{"" if p["left"] else " end"}" id="p{p["k"]}"><i>{cn(p["k"])}</i><div class="bd"><h4>{E(p["nm"])}<small>{E(p["rng"])}</small></h4>'
                    f'<p class="q">{E(p["q"])}</p>{blocks(p["body"])}</div>'
                    f'<details open><summary>每卷一句话</summary><ol>{vs}</ol></details>'
                    + (f'<p class="lv"><small>留下的疑问</small>{E(p["left"])}</p>' if p['left'] else '') + '</section>')
    lb = ''.join(f'<a href="#p{p["k"]}" title="{E(p["nm"])}，{E(p["rng"])}"><b>{cn(p["k"])}</b>{E(p["nm"])}</a>' for p in ps)
    cp = ''.join(f'<span>{E(c[0]) if i < 2 else "引证"}</span>' for i, c in enumerate(chaps))
    from md2html import CSS as RCSS, FONT
    return f'''<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>宗镜录 · 茶边读经</title>
<meta name="claude:search" content="《宗镜录》一百卷的引言和全书地图：三章、十部，一个疑问接着一个疑问。每一卷有讲义和原文，排成小方块，点开就读。">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>{FONT}
<style>{RCSS}{CSS}.water i{{background-image:url({water()})}}</style></head>
<body>
<nav class="bar"><a class="nm" href="../index.html">茶边读经</a><a href="../zong.html">宗门</a><a href="../index.html#map">目录地图</a></nav>
<header class="hero">
<div class="g"><div class="in sky"><p class="kick"><a href="../zong.html">宗门</a> · 永明延寿 集 · 一百卷</p><h1>宗镜录</h1><p class="vq">举一心为宗<br>照万法如镜</p></div></div>
<div class="g"><div class="in water"><i></i><p><a href="#yin">从引言读起</a><a href="#map">直接选一卷</a></p></div></div>
</header>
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
