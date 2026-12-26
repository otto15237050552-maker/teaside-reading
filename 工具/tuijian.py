# 首页“作者推荐”一栏（用户 12-26 定：放在目录地图下面，推荐《宗镜录》《大智度论》《瑜伽师地论》《摩诃止观》，《宗镜录》链到总页）。
# gen_index.py 调用 section(OUT)、head()。改字、换书、改链接都在 BOOKS 里。
# 每部一张图，照书的内容画：宗镜录一面镜子映在水里，大智度论一百道光（一百卷），瑜伽师地论十七层地，摩诃止观三千个点（一念三千）。
# 书名、引句用朱雀仿宋繁体，和《宗镜录》总页同一款（许可见 zongjing-zi.OFL.txt），只取用到的字放在 tuijian-zi.woff2；换了书名、引句要重取字。
import base64
import html
import math
import os
import random
import re

HERE = os.path.dirname(os.path.abspath(__file__))
E = html.escape
W, H = 300, 420  # 图的画布


def path(pts):
    """点连成平滑的线"""
    mid = [((a[0] + b[0]) / 2, (a[1] + b[1]) / 2) for a, b in zip(pts, pts[1:])]
    return f'M{pts[0][0]:.0f} {pts[0][1]:.1f}' + ''.join(f'Q{a[0]:.0f} {a[1]:.1f} {m[0]:.0f} {m[1]:.1f}' for a, m in zip(pts[1:], mid[1:])) + f'L{pts[-1][0]:.0f} {pts[-1][1]:.1f}'


def mirror():
    """宗镜录：一面镜子立在水边，水里的倒影碎成一道一道"""
    R, cx, y0, r = random.Random(9), 104, 306, 40
    out = [f'<circle cx="{cx}" cy="{y0 - r - 5}" r="{r}" fill="url(#tj-m)" stroke="#b9995a" stroke-width="1.2"/>',
           f'<circle cx="{cx}" cy="{y0 - r - 5}" r="{r - 4.5}" fill="none" stroke="#dcc892" stroke-width=".7"/>']
    lines, y = [], y0 + 6
    while y < H:  # 近处的水纹宽、疏，远处的窄、密
        d = (y - y0) / (H - y0)
        for _ in range(5):
            x, w = R.uniform(-30, W), R.uniform(16, 60) * (.6 + 1.4 * d)
            lines.append(f'<path d="M{x:.0f} {y + R.uniform(-1.5, 1.5):.1f}h{w:.0f}" stroke="{R.choice(["#fffef2", "#fffef2", "#6fa39d"])}" opacity="{R.uniform(.25, .7):.2f}" stroke-width="{.8 + 1.1 * d:.1f}"/>')
        y += 5 + 9 * d
    ref, y = [], y0 + 5
    while y < y0 + 2 * r + 4:
        half = math.sqrt(max(0, r * r - (y - y0 - r - 4) ** 2))
        dx, k = R.uniform(-4, 4) * (y - y0) / 40, 1 - .6 * (y - y0) / (2 * r)
        ref.append(f'<path d="M{cx - half + dx:.1f} {y:.1f}h{2 * half:.1f}" opacity="{k:.2f}"/>')
        y += 4.6
    return (f'<rect y="{y0}" width="{W}" height="{H - y0}" fill="url(#tj-w)"/>'
            f'<g stroke-linecap="round" fill="none">{"".join(lines)}<g stroke="#fbfdf3" stroke-width="2.6">{"".join(ref)}</g></g>{"".join(out)}',
            '<linearGradient id="tj-w" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#dfe9dd"/><stop offset=".45" stop-color="#a9c9c0"/><stop offset="1" stop-color="#7fada6"/></linearGradient>'
            '<radialGradient id="tj-m" cx=".38" cy=".34" r=".8"><stop stop-color="#fffffb"/><stop offset=".55" stop-color="#eaf2ea"/><stop offset="1" stop-color="#bdd6cd"/></radialGradient>')


def rays():
    """大智度论：一百道光，一卷一道"""
    cx, cy, r0 = 104, H, 40
    ln = []
    for i in range(100):
        a = math.pi * (i + .5) / 100
        r1 = (246, 150, 196, 150)[i % 4]
        c, s = math.cos(a), -math.sin(a)
        ln.append(f'M{cx + r0 * c:.1f} {cy + r0 * s:.1f}L{cx + r1 * c:.1f} {cy + r1 * s:.1f}')
    return (f'<path d="{"".join(ln)}" stroke="url(#tj-r)" stroke-width="1" fill="none"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r0 - 8}" fill="#d9a648"/>',
            f'<radialGradient id="tj-r" gradientUnits="userSpaceOnUse" cx="{cx}" cy="{cy}" r="246"><stop offset=".16" stop-color="#c58e2c"/><stop offset=".55" stop-color="#d3a550" stop-opacity=".7"/><stop offset="1" stop-color="#e2bf7c" stop-opacity="0"/></radialGradient>')


def strata():
    """瑜伽师地论：十七地，一层一层"""
    out = []
    for k in range(17):
        t = k / 16
        y0, amp = 282 + 122 * t ** 1.1, 13 * (1 - t) + 3.5
        pts = [(x, y0 - amp * (math.sin(x / 47 + k * .34) + .5 * math.sin(x / 24 - k * .5)) - 14 * (1 - t) * math.exp(-((x - 78 - 9 * k) / 60) ** 2)) for x in range(-10, W + 31, 10)]
        out.append(f'<path d="{path(pts)}V{H + 4}H-10Z" fill="#5f7d95" fill-opacity="{.045 + .03 * t:.3f}" stroke="#4a5f73" stroke-opacity="{.22 + .4 * t:.2f}" stroke-width=".8"/>')
    return ''.join(out), ''


def dots():
    """摩诃止观：一念三千。中间一点是一念，四围正好三千个点"""
    cx, cy, n = 104, 306, 30
    rad = [11 + 5 * i for i in range(n)]
    cnt = [round(3000 * r / sum(rad)) for r in rad]
    cnt[-1] += 3000 - sum(cnt)
    out = []
    for i, (r, c) in enumerate(zip(rad, cnt)):  # 一圈 c 个点：长 0 的虚线加圆头
        t = i / (n - 1)
        out.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" stroke-dasharray="0 {2 * math.pi * r / c:.4f}" transform="rotate({i * 137.5 % 360:.0f} {cx} {cy})" stroke-width="{2.1 - .7 * t:.2f}" opacity="{.95 * (1 - t) ** 1.15 + .05:.2f}"/>')
    return f'<g fill="none" stroke="#b0562f" stroke-linecap="round">{"".join(out)}</g><circle cx="{cx}" cy="{cy}" r="4.6" fill="#8f2f1c"/>', ''


# 书名, 繁体书名, 引句（繁体两行）, 引句简体, 谁的, 几句话, 图, 底色上下, 字色, 点书名进哪里, 讲义（页, 数法, 量词）, 原文（页, 数法, 量词）
#   数法是 a/ 或 r/ 里文件名的正则，生成时现数，补了新卷数字自己会变
BOOKS = [
    ('宗镜录', '宗鏡錄', ('舉一心為宗', '照萬法如鏡'), '举一心为宗，照万法如镜', '永明延寿 集 · 一百卷',
     '一件事，说了一百卷：你看见的、听见的、想到的，都是一颗心现出来的。佛经里讲的、祖师说的，一样一样拿到这面镜子跟前来照。',
     mirror, ('#fffef4', '#f4f5e8'), '#17302f', 'a/zongjing.html', ('a/zongjing.html', r'a/zongjing-\d{3}\.html', '卷'), ('r/zm-zongjing-001.html', r'r/zm-zongjing-\d{3}\.html', '卷')),
    ('大智度论', '大智度論', ('信為能入', '智為能度'), '信为能入，智为能度', '龙树 造，鸠摩罗什 译 · 一百卷',
     '龙树解释《大品般若经》，自己设问，自己来答。名相、故事、修法，碰到一个就讲开一个，常被人当成一部佛教百科来查。',
     rays, ('#fffdf0', '#faeecb'), '#4a3410', 'a/dazhidu.html', ('a/dazhidu.html', r'a/dazhidu-\d{3}\.html', '卷'), ('r/br-zhidu-001.html', r'r/br-zhidu-\d{3}\.html', '卷')),
    ('瑜伽师地论', '瑜伽師地論', ('聞思修所立', '如是具三乘'), '闻思修所立，如是具三乘', '弥勒 说，玄奘 译 · 一百卷',
     '从眼、耳、鼻、舌、身这五识讲起，一直讲到无余涅槃，一共十七地。怎么听，怎么想，怎么修，一层一层排好了次序。',
     strata, ('#fdfdf6', '#e3eaec'), '#1d2a33', 'a/yuqie.html', ('a/yuqie.html', r'a/yuqie-\d+b?\.html', '份'), ('r/lun-yuqie-001.html', r'r/lun-yuqie-\d{3}\.html', '卷')),
    ('摩诃止观', '摩訶止觀', ('法性寂然名止', '寂而常照名觀'), '法性寂然名止，寂而常照名观', '智者大师 说，灌顶 记 · 十卷',
     '智者大师讲他自己心里走过的修法。怎么坐，怎么调身调心，怎么看眼前这一念：念头才起，三千世间都在里面。',
     dots, ('#fffcf4', '#f9e9dc'), '#4e1d14', 'fh.html#g2', None, ('r/fh-zhiguan-1a.html', r'r/fh-zhiguan-\d+[ab]\.html', '册')),
]

CSS = r'''
.tj{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:36px 28px}
.tj article{display:flex;flex-direction:column}
.tj .pic{position:relative;display:block;aspect-ratio:5/7;overflow:hidden;border:1px solid #e6e2d0;padding:0;background:linear-gradient(var(--a),var(--b));color:var(--k)}
.tj svg{position:absolute;inset:0;width:100%;height:100%;transition:transform .8s ease}
.tj .pic:hover svg{transform:scale(1.03)}
.tj .pic:hover,.tj .pic:focus-visible{border-color:var(--k)}
.tj .zi{position:absolute;top:8%;right:9%;writing-mode:vertical-rl;font-family:"tj",var(--serif);display:block;line-height:1}
.tj .zi b{display:block;font-weight:400;font-size:clamp(34px,3.55vw,46px);letter-spacing:.1em}
.tj .zi i{display:block;font-style:normal;font-size:clamp(14px,1.25vw,16px);line-height:1.75;letter-spacing:.16em;margin:.35em .9em 0 0;opacity:.82}
.tj h3{margin:20px 0 0;font-size:21px;line-height:1.4;letter-spacing:.08em}
.tj h3 a{border:0}.tj h3 a:hover{border-bottom:1px solid}
.tj .by{margin:4px 0 0;font-size:14px;line-height:1.7;color:var(--soft)}
.tj .by span{white-space:nowrap}
.tj .say{margin:10px 0 18px;font-size:15.5px;line-height:1.85;text-wrap:pretty}
.tj .ln{margin:auto 0 0;display:flex;flex-wrap:wrap;gap:8px}
.tj .ln a{border:1px solid #b0562f;background:#b0562f;color:#FFFEF2;font-size:14px;line-height:1.6;padding:5px 13px}
.tj .ln a.y{border-color:#e8d8b8;background:#faf0dc;color:#8f5f28}
.tj .ln a:hover,.tj .ln a:focus-visible{background:#252525;border-color:#252525;color:#FFFEF2}
@media(max-width:1000px){.tj{grid-template-columns:repeat(2,minmax(0,1fr));gap:48px 32px}.tj .zi b{font-size:clamp(34px,6.4vw,58px)}.tj .zi i{font-size:clamp(14px,2.1vw,19px)}}
@media(max-width:640px){.tj{grid-template-columns:minmax(0,1fr);gap:40px}
.tj article{display:grid;grid-template-columns:42% minmax(0,1fr);gap:0 18px;grid-template-rows:auto auto 1fr auto}
.tj .pic{grid-row:1/-1;align-self:start}.tj .zi b{font-size:clamp(24px,7.4vw,32px)}.tj .zi i{display:none}
.tj h3{margin:0;font-size:20px}.tj .say{font-size:15px;line-height:1.75;margin:8px 0 14px}.tj .ln{align-self:start;margin:0;gap:6px}.tj .ln a{font-size:13.5px;letter-spacing:0;padding:5px 8px}}
@media(prefers-reduced-motion:reduce){.tj svg{transition:none}.tj .pic:hover svg{transform:none}}
'''


def head():
    """放进首页 <head>：不进 site.css（那是全站目录页共用的，不用带上这几个字的字体）"""
    with open(os.path.join(HERE, 'tuijian-zi.woff2'), 'rb') as f:
        z = base64.b64encode(f.read()).decode()
    return f'<style>{CSS}@font-face{{font-family:tj;src:url(data:font/woff2;base64,{z}) format("woff2");font-display:swap}}</style>'


def section(out):
    files = [f'{d}/{f}' for d in ('a', 'r') if os.path.isdir(os.path.join(out, d)) for f in os.listdir(os.path.join(out, d))]

    def button(x, nm, cls):
        if not x:
            return ''
        n = sum(1 for f in files if re.fullmatch(x[1], f))
        return f'<a{cls} href="{x[0]}">{nm} {n} {x[2]}</a>' if n else ''
    cards = ''
    for nm, zi, quote, quote_s, by, say, draw, (a, b), k, href, lect, yuan in BOOKS:
        g, defs = draw()
        cards += (f'<article><a class="pic" href="{href}" style="--a:{a};--b:{b};--k:{k}" aria-label="{E(nm)}：{E(quote_s)}">'
                  f'<svg viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMax slice" aria-hidden="true">{f"<defs>{defs}</defs>" if defs else ""}{g}</svg>'
                  f'<span class="zi" lang="zh-Hant" aria-hidden="true"><b>{zi}</b><i>{quote[0]}<br>{quote[1]}</i></span></a>'
                  f'<h3><a href="{href}">{E(nm)}</a></h3><p class="by">{E(by[:by.index(" · ")])} <span>{E(by[by.index(" · ") + 1:])}</span></p><p class="say">{E(say)}</p>'
                  f'<p class="ln">{button(lect, "讲义", "")}{button(yuan, "原文", " class=y")}</p></article>')
    return ('<section id="tuijian" class="band"><div class="in">\n <div class="maph"><h2>作者推荐</h2><p>全站的书里，先推荐这四部。</p></div>\n'
            f' <div class="tj">{cards}</div>\n</div></section>')
