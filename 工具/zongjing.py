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
# ---------- 页头：深青的水，一百条金线是一百卷，水里一面金箔圆镜，书名写在镜子上 ----------
# 用户 12-26 定：开头不要像素风，不要普通宋体字。书名和引文用 Yuji Boku（毛笔楷书，SIL Open Font License 1.1，
# 见 zongjing-zi.OFL.txt），只取用到的字放在 zongjing-zi.woff2，直接写进页面；这款字没有简体，所以写作“宗鏡錄”。
def zi():
    with open(os.path.join(HERE, 'zongjing-zi.woff2'), 'rb') as f:
        return 'data:font/woff2;base64,' + base64.b64encode(f.read()).decode()


def leaf(S=1200, n=5):
    """镜面的金箔：一张张贴上去，每张深浅略不同，叠边有一道亮线，磨掉的小点露出底色 → data URI"""
    import numpy as np
    from PIL import Image
    rng = np.random.default_rng(7)

    def noise(cell):
        k = int(S / cell) + 3
        return np.asarray(Image.fromarray((rng.random((k, k)) * 255).astype('uint8')).resize((S, S), Image.BICUBIC), float) / 255 - .5
    v = sum(noise(c * S / 1100) * w for c, w in ((420, .26), (160, .2), (60, .15), (22, .12), (8, .08), (3, .07)))
    st = S / n
    y, x = np.mgrid[0:S, 0:S]
    gx, gy = x + noise(130) * 16 + noise(22) * 5 + 40, y + noise(130) * 16 + noise(22) * 5 + 70
    ix = (gx // st).astype(int)
    gy = gy + (ix % 2) * 18
    iy = (gy // st).astype(int)
    v += (rng.random((n + 4, n + 4)) - .5)[iy, ix] * .15
    fx, fy = gx % st, gy % st
    v += (np.exp(-fx / 3) + np.exp(-fy / 3)) * .13 * np.clip(.55 + noise(98) * 1.6, 0, 1) + ((fx < 14) | (fy < 14)) * .05
    v += ((S - x) * .35 + (S - y) * .65) / S * .32 - .13
    v = np.clip(.5 + v * .8, 0, 1)
    pal = np.array([[int(h[i:i + 2], 16) for i in (0, 2, 4)] for h in ('ab8648', 'c9a662', 'dabb7c', 'e7ce97', 'f3e2b8')], float)
    q = v * (len(pal) - 1)
    k = np.minimum(q.astype(int), len(pal) - 2)
    t = (q - k)[..., None]
    im = pal[k] * (1 - t) + pal[k + 1] * t
    m = np.clip((noise(5) + noise(15) * .8 + noise(76) * .9 - 1.0) * 9, 0, 1)[..., None] * .5
    im = im * (1 - m) + np.array([92, 70, 44]) * m + rng.normal(0, 2, (S, S, 1))
    b = io.BytesIO()
    Image.fromarray(im.clip(0, 255).astype('uint8')).save(b, 'WEBP', quality=74, method=4)
    return 'data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode()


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
.hero{--h:clamp(540px,100svh - 112px,800px);--r:min(var(--h)*.41,25vw);position:relative;overflow:hidden;background:#0b2427 radial-gradient(circle at 70% 50%,#184649 0,#10363a 38%,#081e21 100%);color:#e8cf9b}
.hero canvas{position:absolute;inset:0;width:100%;height:100%}
.hero .in{position:relative;z-index:0;height:var(--h)}
.hero .kick{position:absolute;left:0;top:clamp(28px,4.4vw,56px);margin:0;color:#d9c391}
.hero .kick a{color:inherit;border-color:rgba(232,207,155,.5)}
.mj{position:absolute;right:2%;top:50%;width:calc(2*var(--r));height:calc(2*var(--r));margin-top:calc(-1*var(--r));border-radius:50%;background-size:cover;box-shadow:inset 0 0 0 1px rgba(255,240,205,.35);display:grid;place-items:center}
.mj::before{content:"";position:absolute;z-index:-1;inset:calc(var(--r)*-.55);border-radius:50%;background:radial-gradient(closest-side,rgba(236,204,132,.26) 62%,rgba(236,204,132,.08) 81%,rgba(236,204,132,0))}
.mj h1{position:relative;font-family:"zj",var(--serif);font-weight:400;font-size:calc(var(--r)*.485);line-height:1;letter-spacing:0;writing-mode:vertical-rl;color:#0c2629;white-space:nowrap}
.mj span{position:absolute;left:calc(50% - var(--r)*.47);bottom:calc(var(--r)*.34);writing-mode:vertical-rl;font:400 calc(var(--r)*.052)/1.08 "zj",var(--serif);letter-spacing:.02em;background:#a63f22;color:#f3deaf;padding:.34em .26em;border-radius:2px}
.vq{position:absolute;left:0;top:50%;transform:translateY(-50%);writing-mode:vertical-rl;font-family:"zj",var(--serif);font-size:clamp(28px,3.1vw,46px);line-height:1.62;letter-spacing:.14em;color:#ecd6a5;margin-left:-.3em}
.go{position:absolute;left:0;bottom:clamp(28px,4.4vw,56px);display:flex;flex-wrap:wrap;gap:12px}
.go a{border:1px solid #d9b777;color:#f0ddb2;padding:9px 20px;font-size:15px;line-height:1.6;background:#0e2f32}
.go a:first-child,.go a:hover,.go a:focus-visible{background:#e2c78b;color:#0c2629;border-color:#e2c78b}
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
.hero{--h:auto;--r:min(41vw,190px)}
.hero .in{padding:22px 0 26px}.hero .kick,.vq,.go,.mj{position:relative;inset:auto;transform:none;margin:0}
.mj{margin:26px auto 30px}
.vq{writing-mode:horizontal-tb;font-size:25px;line-height:1.55;letter-spacing:.12em;text-align:center}
.go{margin-top:20px;justify-content:center}.go a{padding:8px 16px}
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
{const h=document.querySelector('.hero'),c=h.querySelector('canvas'),x=c.getContext('2d'),mj=h.querySelector('.mj'),N=100,S=26;
let W,H,cx,cy,R,tx,on=true,last=0;
const size=()=>{const d=Math.min(devicePixelRatio||1,2),b=h.getBoundingClientRect(),m=mj.getBoundingClientRect();W=b.width;H=b.height;c.width=W*d;c.height=H*d;x.setTransform(d,0,0,d,0,0);
R=m.width/2;cx=m.left-b.left+R;cy=m.top-b.top+R;
tx=['.kick','.vq'].map(q=>{const e=h.querySelector(q).getBoundingClientRect();return[(e.left+e.right)/2-b.left,(e.top+e.bottom)/2-b.top,e.width/2+46,e.height/2+26]})};
const f=(X,y,s)=>Math.sin(X*.0105+y*.021+s*.5)*Math.sin(X*.0037-y*.013+s*.23)*1.15+Math.sin(X*.019-y*.031-s*.37)*.42+Math.sin(X*.0061+y*.047+s*.31)*.5;
// 一百条线，一卷一条：迎光的一面亮，靠近镜子的也亮，字底下淡下去
const draw=s=>{x.clearRect(0,0,W,H);x.lineWidth=1.05;const gap=H*1.06/N,A=gap*2.6;
for(let i=0;i<N;i++){const y=(i+.5)*gap-H*.03,g=x.createLinearGradient(0,0,W,0);
for(let k=0;k<=S;k++){const X=k/S*W;let a=.3+Math.max(0,f(X+14,y,s)-f(X-14,y,s))*.75+.1*Math.sin(X*.004+y*.01);
a*=1+.9*Math.exp(-Math.max(0,Math.hypot(X-cx,y-cy)-R)/(R*.4));
for(const[u,v,p,q]of tx)a*=1-.82*Math.exp(-(((X-u)/p)**4+((y-v)/q)**4));
a=Math.max(.04,Math.min(.95,a));g.addColorStop(k/S,`rgba(${222+a*20|0},${184+a*30|0},${118+a*50|0},${a.toFixed(3)})`)}
x.strokeStyle=g;x.beginPath();for(let X=-6;X<=W+6;X+=6)x.lineTo(X,y+A*f(X,y,s));x.stroke()}};
const still=matchMedia('(prefers-reduced-motion:reduce)').matches;
const tick=t=>{if(on&&!document.hidden&&t-last>40){last=t;draw(3+t/3800)}requestAnimationFrame(tick)};
size();draw(3);new ResizeObserver(()=>{size();draw(3+last/3800)}).observe(h);
new IntersectionObserver(e=>on=e[0].isIntersecting).observe(h);if(!still)requestAnimationFrame(tick)}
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
<style>{RCSS}{CSS}@font-face{{font-family:zj;src:url({zi()}) format("woff2");font-display:block}}.mj{{background-image:url({leaf()})}}</style></head>
<body>
<nav class="bar"><a class="nm" href="../index.html">茶边读经</a><a href="../zong.html">宗门</a><a href="../index.html#map">目录地图</a></nav>
<header class="hero g"><canvas aria-hidden="true"></canvas><div class="in">
<p class="kick"><a href="../zong.html">宗门</a> · 永明延寿 集 · 一百卷</p>
<div class="mj"><h1 aria-label="宗镜录">宗鏡錄</h1><span aria-hidden="true">永明<br>延壽</span></div>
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
