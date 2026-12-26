# 目录地图各门的页：python3 -I gen_sub.py out （先跑 gen_index.py 生成 site.css）
# 用户 12-15 定：首页地图只留经、论、宗门、旁通四门。经按五时分五页（hy 华严、ahan 阿含、fangdeng 方等、bore 般若、fh 法华涅槃），
# 论（lun）、宗门（zong，禅宗谱系）、旁通（pang）各一页。
import html, sys, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "gen_data.py"), encoding="utf-8").read())
FONT = '<link href="https://fonts.googleapis.com/css2?family=Noto+Serif+SC:wght@500;600&display=swap" rel="stylesheet">'

SUBCSS = r'''
.kick a{color:#945C26;border-bottom-color:rgba(148,92,38,.3)}
.toc{display:flex;flex-wrap:wrap;gap:8px 26px;margin:0 0 8px;font-size:14px}
.toc a{color:var(--soft);border:0}
.toc a:hover{color:var(--head)}
.grp{margin-top:64px}
.grp:first-of-type{margin-top:40px}
.gt{display:flex;flex-wrap:wrap;align-items:baseline;gap:4px 22px;padding-bottom:14px;border-bottom:2px solid var(--c)}
.gt h2{font-size:22px;margin:0;letter-spacing:.12em}
.gt p{margin:0;font-size:14.5px;color:var(--soft);line-height:1.7}
.works{list-style:none;margin:0;padding:0}
.works>li{display:grid;grid-template-columns:minmax(0,5fr) minmax(0,7fr);gap:10px 40px;padding:22px 0;border-bottom:1px solid var(--line)}
.wt{font-family:var(--serif);font-weight:500;font-size:19px;line-height:1.5;color:var(--head)}
.wt a{border-bottom-color:rgba(37,37,37,.25)}
.wm{font-size:14px;color:var(--soft);margin-top:4px;line-height:1.6}
.wn{font-size:13px;color:#8c3a2b;margin-top:4px}
.vols{display:flex;flex-wrap:wrap;gap:5px;align-content:flex-start}
.vols a,.vols span{display:inline-grid;place-items:center;min-width:34px;height:30px;padding:0 6px;font-size:13px;letter-spacing:0;border:1px solid var(--line);color:#9a968b;background:var(--bg)}
.vols a{background:var(--c);border-color:var(--c);color:#FFFEF2}
.vols a:hover,.vols a:focus-visible{background:var(--head);border-color:var(--head)}
.one{align-self:center;font-size:14px;color:var(--soft)}
.one a{font-size:15px}
.miss{margin:44px 0 0;padding:18px 20px;border:1px dashed #c9b89a;background:var(--bg);font-size:15px;line-height:1.8;color:var(--ink)}
.miss b{color:#945C26;font-weight:600}
.lg{display:flex;flex-wrap:wrap;gap:6px 26px;margin:22px 0 0;font-size:13.5px;color:var(--soft)}
.lg i{display:inline-block;width:18px;height:14px;border:1px solid var(--line);vertical-align:-2px;margin-right:8px}
.lg i.a{background:var(--c);border-color:var(--c)}
.cards{list-style:none;margin:24px 0 0;padding:0;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px}
.works+.cards{margin-top:30px}
.wc{display:flex;flex-direction:column;gap:6px;background:var(--bg);border:1px solid var(--line);border-top:3px solid var(--line);padding:18px 20px 14px}
.wc.on{border-top-color:var(--c)}
.wc .wt{font-size:18px}
.wc .wm{margin-top:0;font-size:13.5px}
.wc .tgs{margin-top:2px}
.wf{margin-top:auto;display:flex;flex-wrap:wrap;justify-content:space-between;gap:4px 12px;align-items:baseline;padding-top:10px;border-top:1px solid var(--line);font-size:13px;color:var(--soft)}
.wf .wln{display:flex;flex-wrap:wrap;gap:4px 14px}
.wf a{color:var(--c);border:0;font-size:13.5px}
.wf a:hover{text-decoration:underline;text-underline-offset:3px}
@media(max-width:1000px){.cards{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:640px){.cards{grid-template-columns:minmax(0,1fr)}}
.acts{display:flex;flex-wrap:wrap;gap:8px;align-content:flex-start;align-items:flex-start}
.acts a{font-size:13.5px;line-height:1.6;padding:4px 12px;border:1px solid var(--c);color:var(--c);background:var(--bg)}
.acts a.p{background:var(--c);color:#FFFEF2}
.acts a:hover,.acts a:focus-visible{background:var(--head);border-color:var(--head);color:#FFFEF2}
.acts .wait{font-size:14px;color:var(--soft)}
.wsn{display:flex;flex-wrap:wrap;gap:6px 0;margin:0 0 34px;font-size:14px;border-bottom:1px solid var(--line)}
.wsn a{border:0;border-bottom:3px solid transparent;padding:6px 18px 8px 0;margin-right:18px;color:var(--soft)}
.wsn a:hover{color:var(--head)}
.wsn a[aria-current]{color:var(--head);border-bottom-color:var(--c);font-weight:600}
.wsn i{font-style:normal;color:#9a968b;padding:6px 14px 8px 0}
.nav a[aria-current]{color:var(--head)}
.zp .zen{margin-top:0;padding-top:0;border-top:0}
.zp .zen>h3{display:none}
@media(max-width:760px){.works>li{grid-template-columns:minmax(0,1fr)}}
'''

ZCSS = r'''/* 祖师目录地图（12-25 重排）：一条线从上往下，七佛 → 西天 → 东土 → 南岳、青原两棵树 + 六祖会下；应化圣贤单放一块 */
.z-bar{display:flex;flex-wrap:wrap;gap:3px}
.z-bar a{flex:1 1 112px;border:0;background:var(--c);color:#FFFEF2;padding:10px 12px 11px;line-height:1.5}
.z-bar a:nth-child(2){background:#a04c29}
.z-bar a:nth-child(3){background:#8b4124}
.z-bar a:nth-child(6){background:#7d6a4d}
.z-bar a:nth-child(7){background:#5f6a4c}
.z-bar b{display:block;font-family:var(--serif);font-weight:500;font-size:16px}
.z-bar span{font-size:13px}
.z-bar small{display:block;font-size:12.5px;opacity:.9}
.z-bar a:hover b{text-decoration:underline;text-underline-offset:4px}
.z-outs{display:flex;flex-wrap:wrap;align-items:baseline;gap:4px 18px;margin:16px 0 48px;line-height:1.7}
.z-outs a{font-family:var(--serif);font-weight:500;font-size:17px;color:var(--head);border-bottom-color:var(--line)}
.z-outs span,.z-outs .all{font-family:inherit;font-weight:400;font-size:14px;color:var(--soft)}
.z-outs a:hover{color:var(--c)}
.z-sec{display:flex;flex-wrap:wrap;align-items:baseline;gap:2px 14px;margin:0 0 14px;font-family:var(--serif);font-weight:500;font-size:20px;letter-spacing:.06em;color:var(--head);scroll-margin-top:20px}
.z-sec small{font:13.5px/1.7 var(--sans);color:var(--soft);letter-spacing:.02em}
.z-sec small a{color:var(--head);border-bottom-color:var(--line)}
.z-row{display:grid;position:relative}
.r7{grid-template-columns:repeat(7,minmax(0,1fr))}
.r6{grid-template-columns:repeat(6,minmax(0,1fr))}
.z-p{position:relative;display:block;padding:32px 12px 12px 0;line-height:1.5;border:0;color:var(--head)}
.z-p::before{content:"";position:absolute;left:0;right:0;top:14px;height:2px;background:var(--c)}
.z-p::after{content:"";position:absolute;left:0;top:9px;width:12px;height:12px;border-radius:50%;background:var(--c)}
.z-p i{position:absolute;left:0;top:3px;z-index:1;min-width:24px;height:24px;padding:0 6px;border-radius:12px;background:var(--sand);border:1.5px solid var(--c);color:var(--c);font:12px/21px var(--sans);text-align:center;letter-spacing:0}
.z-p:has(i)::after{display:none}
.z-p b{display:block;font-family:var(--serif);font-weight:500;font-size:17px;letter-spacing:.03em}
.z-p.b b{font-size:21px;font-weight:600}
.z-p.b i{background:var(--c);color:#FFFEF2}
/* 用户 12-25：“宗镜录”跟达磨一样大 */
.zg .st>a[href*="zongjing"]{font-size:21px;font-weight:600;letter-spacing:.03em}
a.z-p:hover b{color:var(--c);text-decoration:underline;text-underline-offset:5px;text-decoration-thickness:1px}
span.z-p b{color:#8a867b}
.z-turn{height:12px;border-right:2px solid var(--c);border-bottom:2px solid var(--c)}
.z-turn+.z-row{margin-top:24px}
.z-turn+.z-row::before{content:"";position:absolute;left:0;top:-24px;width:2px;height:39px;background:var(--c)}
.z-row:has(+.z-turn)::after,.z-x4 .z-row:last-child::after,.r6::after{content:"";position:absolute;right:0;top:14px;bottom:0;width:2px;background:var(--c)}
.z-sec.on{position:relative;margin:0;padding:12px 0 10px 18px}
.z-sec.on::before{content:"";position:absolute;left:0;top:0;bottom:0;width:2px;background:var(--c)}
.z-sec.on+.z-row::before,.z-sec.on+.z-x4>.z-row:first-child::before{content:"";position:absolute;left:0;top:0;width:2px;height:15px;background:var(--c)}
.z-side{margin:0;padding:4px 0 4px 12px;border-left:2px solid #d9b9a6;font-size:13px;color:var(--soft)}
.z-side a{font-family:var(--serif);font-size:15px;color:var(--head);border-bottom-color:var(--line)}
.z-up{display:block;height:26px;border-right:2px solid var(--c)}
.z-fork{position:relative;display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.15fr) minmax(0,.62fr);gap:0 36px;border-top:2px solid var(--c)}
.z-fork>div{scroll-margin-top:20px}
.z-fork h3{margin:0;padding:12px 0 2px 16px;font-family:var(--serif);font-weight:500;font-size:18px;letter-spacing:.04em;border-left:2px solid var(--c)}
.z-fork h3::before{display:none}
.z-fork h3 small{font:13px var(--sans);color:var(--soft);margin-left:8px;letter-spacing:.02em}
.z-hx{list-style:none;margin:0;padding:6px 0 0 16px;border-left:2px solid #cdb79a}
.z-hx li{padding:3px 0;line-height:1.6}
.z-hx a{font-family:var(--serif);font-weight:500;font-size:16px;color:var(--head)}
.z-fork .tree a,.z-hx a{border-bottom-color:var(--line)}
.z-fork .tree a:hover,.z-hx a:hover,.z-side a:hover{color:var(--c)}
.z-nt{font-size:13px;line-height:1.7;color:var(--soft);margin:18px 0 0}
.z-yh{margin-top:clamp(36px,5vw,60px);padding-top:26px;border-top:1px dashed #bdb9a8;scroll-margin-top:0}
.z-gs{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.1fr) minmax(0,.55fr);gap:20px 36px}
.z-g h4{margin:0 0 6px;padding-bottom:6px;font-family:var(--serif);font-weight:500;font-size:16px;color:#5f6a4c;border-bottom:1px solid var(--line)}
.z-g h4 small{font:13px var(--sans);color:var(--soft);margin-left:8px}
.z-gg{display:grid;grid-template-columns:repeat(auto-fill,minmax(104px,1fr));gap:4px 12px}
.z-gg .z-p{padding:6px 0}
.z-gg .z-p::before,.z-gg .z-p::after{display:none}
.z-gg .z-p b{font-size:16px}
@media(max-width:1000px){
 .z-p b{font-size:15.5px;letter-spacing:0;white-space:nowrap}
 .z-p.b b,.zg .st>a[href*="zongjing"]{font-size:17px}
 .z-fork{grid-template-columns:repeat(2,minmax(0,1fr))}
 .z-fork>div:nth-child(3){grid-column:1/-1;margin-top:18px}
 .z-hx{columns:2}
 .z-gs{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:760px){
 .z-bar a{flex:1 1 40%}
 .z-gs,.z-fork{grid-template-columns:minmax(0,1fr)}
 .z-fork{border-top:0;margin-left:6px}
 .z-p b{font-size:17px}
 .z-p.b b,.zg .st>a[href*="zongjing"]{font-size:20px}
 .z-fork>div+div{margin-top:20px}
 .z-row{border-left:2px solid var(--c);margin-left:6px}
 .r7{grid-template-columns:repeat(2,minmax(0,1fr));gap:0 10px}
 .r6{grid-template-columns:minmax(0,1fr)}
 .z-p{padding:6px 0 6px 22px}
 .z-p::before{display:none}
 .z-p::after{left:-7px;top:13px}
 .r7 .z-p:nth-child(even)::after{left:0;width:7px;height:7px;top:16px}
 .z-p i{position:static;display:inline-block;margin:0 6px 0 0;vertical-align:2px}
 .z-p:has(i) b{display:inline}
 .z-x4{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:0 10px;border-left:2px solid var(--c);margin-left:6px}
 .z-x4 .z-row{display:contents}
 .z-turn{height:0;border:0}
 .z-x4 .z-turn{display:none}
 .z-turn+.z-row{margin-top:0}
 .z-row::before,.z-row::after{display:none!important}
 .z-up{height:18px;margin-left:6px;width:2px;border:0;background:var(--c)}
 .z-sec.on{padding-left:24px;margin-left:6px}
 .z-side{margin-left:22px}
 .z-hx{columns:1}}
'''

def auto_vols(it):
    """按卷数推出的分卷（只用来数页头的“卷册”）。一卷或一篇给一块。超过十卷、或看不出卷数的不推。"""
    if it["vols"]:
        return it["vols"]
    m = re.match(r"(?:存\s*)?(\d+)\s*(卷|篇)", it["n"] or "")
    if not m:
        return None
    n, unit = int(m.group(1)), m.group(2)
    if n > 10 or (unit == "篇" and n != 1):
        return None
    h = it["href"] if it["href"] and not it["href"].startswith("http") else None
    if n == 1:
        return [("全" + unit, h)]
    return [(str(k), h if k == 1 else None) for k in range(1, n + 1)]


def row(it, rich=False):
    h = it["href"]
    ext = bool(h) and h.startswith("http")
    go = (h if h and not ext else None) or it["lect"]
    t = f'<a href="{E(go)}">{E(it["t"])}</a><i class="now">可读</i>' if go else E(it["t"])
    meta = " · ".join(x for x in (it["by"], it["n"]) if x)
    tg = "".join(f'<i class="tg">{E(k)}</i>' for k in it["k"])
    note = f'<p class="wn">{E(it["note"])}</p>' if it["note"] else ""
    vols = it["vols"]
    if vols:
        right = '<div class="vols">' + "".join(
            f'<a href="{E(v)}" title="{E(it["t"])} {E(l) if l.startswith(("全", "序")) else "卷" + E(l)}">{E(l)}</a>' if v else f'<span>{E(l)}</span>'
            for l, v in vols) + '</div>'
        if it["lect"]:  # 有讲义的，方块下面再给讲义入口
            right = f'<div class="rt">{right}<div class="acts"><a class="p" href="{E(it["lect"])}">讲义 →</a></div></div>'
    elif rich:  # 十卷以上只放了一卷示范，或者只有讲义、只有 CBETA 链接：右侧给按钮
        acts = []
        if h and not ext:
            acts.append(f'<a class="p" href="{E(h)}">读原文 →</a>')
        if it["lect"]:
            acts.append(f'<a class="p" href="{E(it["lect"])}">讲义 →</a>')
        if ext:
            acts.append(f'<a href="{E(h)}" rel="noopener">CBETA 原文 ↗</a>')
        right = '<div class="acts">' + ("".join(acts) or '<span class="wait">整理中</span>') + '</div>'
    else:
        right = f'<div class="one">{"单卷，点书名阅读" if h else "单卷 · 整理中"}</div>'
    return (f'<li><div><div class="wt">{t}</div><div class="wm">{E(meta)}</div>'
            f'<div class="tgs">{tg}</div>{note}</div>{right}</li>')

def is_long(it):
    """十卷以上的书走一行（右边分卷方块或按钮）；十卷以内、看不出卷数的整部做一张卡片。"""
    if it["vols"]:
        return len(it["vols"]) > 10
    m = re.match(r"(?:存\s*)?(\d+)\s*卷", it["n"] or "")
    return bool(m) and int(m.group(1)) > 10


def card(it):
    h = it["href"]
    ext = bool(h) and h.startswith("http")
    read = (h if h and not ext else None) or next((v for _, v in (it["vols"] or []) if v), None)
    go = read or it["lect"]
    t = f'<a href="{E(go)}">{E(it["t"])}</a>' if go else E(it["t"])
    tg = "".join(f'<i class="tg">{E(k)}</i>' for k in it["k"])
    note = f'<p class="wn">{E(it["note"])}</p>' if it["note"] else ""
    links = []
    if read:
        links.append(f'<a href="{E(read)}">读原文 →</a>')
    if it["lect"]:
        links.append(f'<a href="{E(it["lect"])}">讲义 →</a>')
    if ext:
        links.append(f'<a href="{E(h)}" rel="noopener">CBETA ↗</a>')
    state = "可读" if go else ("站外可读" if ext else "整理中")
    return (f'<li class="wc{" on" if go else ""}"><div class="wt">{t}</div><div class="wm">{E(it["by"])}</div>'
            f'<div class="tgs">{tg}</div>{note}'
            f'<div class="wf"><span>{E(it["n"] or "")}{" · " if it["n"] else ""}{state}</span>{f'<span class="wln">{"".join(links)}</span>' if links else ""}</div></li>')


def group_html(items, rich):
    longs = [i for i in items if is_long(i)]
    shorts = [i for i in items if not is_long(i)]
    out = f'<ol class="works">{"".join(row(i, rich) for i in longs)}</ol>' if longs else ""
    return out + (f'<ol class="cards">{"".join(card(i) for i in shorts)}</ol>' if shorts else "")


DOORS = [("经", "index.html#jing"), ("论", "lun.html"), ("宗门", "zong.html"), ("旁通", "pang.html")]


def topnav(cur):
    """顶栏：四门 + 写在前面、提示词；cur 是当前所在的门。"""
    links = "".join(f'<a href="{h}"{" aria-current=page" if n == cur else ""}>{E(n)}</a>' for n, h in DOORS)
    return (f'<div class="navw"><nav class="nav in"><a class="nm" href="index.html">茶边读经</a><a href="index.html#map">目录地图</a>'
            f'{links}<a href="index.html#preface">写在前面</a><a href="prompts.html">提示词</a></nav></div>')


def wsnav(fn):
    """五时页之间的小导航，当前一时高亮。"""
    return ('<nav class="wsn" aria-label="五时"><i>五时</i>' + "".join(
        f'<a href="{w["page"]}" style="--c:{w["c"]}"{" aria-current=page" if w["page"] == fn else ""}>{E(w["nm"])}</a>' for w in WUSHI) + '</nav>')


def build(fn, nm, kick, color, img, quote, src, desc, groups, miss=None, door="经", body=None, nums=None, sub=None):
    """groups: [(组名, 说明, 书目, 锚点或 None, 是否给按钮)]。body 给了就不用书目（宗门页放谱系）。"""
    groups = [tuple(g) + (None, False)[len(g) - 3:] if len(g) < 5 else g for g in groups]
    if nums is None:
        if any(g[4] for g in groups):
            n, r = stats(i for g in groups for i in g[2])
            nums = [(n, "部"), (r, "部可读")]
        else:
            nwork = sum(len(g[2]) for g in groups)
            nvol = sum(len(auto_vols(i) or [1]) for g in groups for i in g[2])
            nread = sum((1 if i["href"] else 0) + sum(1 for _, v in (i["vols"] or []) if v) for g in groups for i in g[2])
            nums = [(nwork, "部"), (nvol, "卷册"), (nread, "卷可读")]
    gid = lambda k, g: g[3] or f"g{k}"
    toc = "".join(f'<a href="#{gid(k, g)}">{E(g[0])}</a>' for k, g in enumerate(groups, 1))
    if body is None:
        body = "".join(f'<section class="grp" id="{gid(k, g)}"><div class="gt"><h2>{E(g[0])}</h2>{f"<p>{E(g[1])}</p>" if g[1] else ""}</div>'
                       f'{group_html(g[2], g[4])}</section>' for k, g in enumerate(groups, 1))
        body = (wsnav(fn) if door == "经" else "") + f'<nav class="toc" aria-label="分组">{toc}</nav>' + body
        body += '<div class="lg"><span><i class="a"></i>已可读，点开</span><span><i></i>整理中：全部转换后都会点亮</span></div>'
    first = f"#{gid(1, groups[0])}" if groups else "#main"
    page = f'''<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(nm)}目录 · 茶边读经</title>
<meta name="claude:search" content="茶边读经网站的{E(nm)}目录：{E(sub or nm)}所收的典籍，每部列出作者、卷数和可读的链接。">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>{FONT}
<link rel="stylesheet" href="site.css"><style>{SUBCSS}{ZCSS if door == "宗门" else ""}</style></head>
<body style="--c:{color}">
<div class="promo">个人读书笔记，不是讲经说法 · 引文以 CBETA 为准</div>
{topnav(door)}
<section class="hero">
 <div class="ht">
  <p class="kick">{kick}</p>
  <h1>{E(nm)}</h1>
  <p class="tag">{desc}</p>
  <a class="btn" href="{first}">看目录 <span aria-hidden="true">→</span></a>
  <div class="nums">{"".join(f"<div><b>{a}</b>{E(b)}</div>" for a, b in nums)}</div>
 </div>
 <div class="hi cf" style="background-image:linear-gradient(160deg,rgba(40,20,8,.06),rgba(28,13,4,.45)),url(img/{img})"><p class="vq">{quote}</p><p class="src">{E(src)}</p></div>
</section>
<section class="band sand{" zp" if door == "宗门" else ""}" id="main"><div class="in">
 {body}
 {f'<p class="miss"><b>还缺什么</b>　{E(miss)}</p>' if miss else ''}
</div></section>
<footer class="band dk"><div class="in">
 <p>茶边读经（暂名）· 个人读书笔记，不是讲经说法。<a href="index.html#map">回到目录地图</a></p>
 <p>正文取自 CBETA，只改简体、分段、加标点和小标题，排版由 AI 整理，未逐字校读。引文以 CBETA 为准。</p>
</div></footer>
</body></html>'''
    open(os.path.join(OUT, fn), "w", encoding="utf-8").write(page)
    return fn, nums


def kick(*parts):
    return '<a href="index.html#map">目录地图</a> · ' + " · ".join(parts)


W = {w["id"]: w for w in WUSHI}
def wg(wid):  # 五时里的分组 → 子页分组（多卷书只放了一卷，右侧给按钮）
    return [(g, "", items, None, True) for g, items in W[wid]["groups"]]

KJ = '<a href="index.html#jing">经</a>'
print(build("hy.html", "华严", kick(KJ, "华严时 · 三七日"), "#b08a3e", "hy-hero.png", "心如工画师<br>能画诸世间", "《华严经 · 夜摩宫中偈赞品》",
            "佛成道后最初所说，一真法界，事事无碍。<br>这里收澄观的疏钞、李通玄的新论，和杜顺、智俨、法藏诸祖的观门章疏。", HY, HY_NOTE, sub="华严时"))
print(build("ahan.html", "阿含", kick(KJ, "阿含时 · 十二年"), W["ahan"]["c"], "ahan-hero.png", "此有故彼有<br>此生故彼生", "《杂阿含经》",
            "鹿野苑起说四阿含，为声闻根机讲苦集灭道。<br>这里收四部阿含，禅经按内容附在这一时，再加几部阿毗达磨。", wg("ahan"), sub="阿含时"))
print(build("fangdeng.html", "方等", kick(KJ, "方等时 · 八年"), W["fangdeng"]["c"], "fangdeng-hero.png", "随其心净<br>则佛土净", "《维摩诘所说经 · 佛国品》",
            "弹偏斥小，叹大褒圆，说诸部大乘经。<br>这里收宝积、大集、解深密诸经，和楞伽、楞严、圆觉的宗通与直解。", wg("fangdeng"), sub="方等时"))
print(build("bore.html", "般若", kick(KJ, "般若时 · 二十二年"), W["bore"]["c"], "bore-hero.png", "凡所有相<br>皆是虚妄", "《金刚经》",
            "说诸部般若，荡相遣执，融通前面所说的法相。<br>这里收《金刚经》的宗通和僧肇注、南师讲《心经》的笔记；龙树释般若的《大智度论》放在<a href='lun.html#zhongguan'>论 · 中观</a>。", wg("bore"), sub="般若时"))
print(build("fh.html", "法华", kick(KJ, "法华涅槃时 · 八年"), "#9a3f2e", "fh-hero.png", "诸法从本来<br>常自寂灭相", "《法华经 · 方便品》",
            "开权显实，会三归一；临灭度一日一夜说《涅槃》。<br>这里收智者大师的三大部、禅门与教观诸书，荆溪湛然的释文，和《大般涅槃经》。",
            list(FH) + [(g, "临灭度一日一夜所说", items, "niepan", True) for g, items in W["fahua"]["groups"]], FH_NOTE, sub="法华涅槃时",
            nums=[(count(FH) + 1, "部"),  # 涅槃经 40 卷只放了卷一
                  (sum(len(auto_vols(i) or [1]) for g in FH for i in g[2]) + 40, "卷册"),
                  (sum((1 if i["href"] else 0) + sum(1 for _, v in (i["vols"] or []) if v) for g in FH for i in g[2]) + 1, "卷可读")]))
print(build("lun.html", "论", kick("论"), "#a8692f", "lun-hero.png", "众因缘生法<br>我说即是无", "《中论 · 观四谛品》",
            "经是佛说，论是菩萨、祖师的阐释。<br>中观读龙树与僧肇，唯识读瑜伽行派的论典。",
            [(l["nm"], l["d"], l["items"], l["id"], True) for l in LUN], door="论", sub="论"))
print(build("pang.html", "旁通", kick("旁通"), "#8a6744", "pang-hero.png", "显密<br>圆通", "道殿《显密圆通成佛心要集》",
            "经论宗门之外，旁及密乘与丹道。<br>汉地显密与藏传诸法；《参同契》《悟真篇》一系的丹经。",
            [(l["nm"], l["d"], l["items"], l["id"], True) for l in PANG], door="旁通", sub="旁通"))
_zw = zen_works()
print(build("zong.html", "宗门", kick("宗门 · 禅宗谱系"), ZC, "zong-hero.png", "直指人心<br>见性成佛", "禅门相传",
            "一条线从上往下：七佛、西天二十七祖、东土六祖，六祖门下分南岳、青原两支，再到五家。<br>点祖师的名字，进去看讲义和原典；后附《宗镜录》等总论。",
            [], door="宗门", body=zen_block(), sub="宗门",
            nums=[(zen_people(), "位祖师"), (sum(1 for _, h, _ in _zw if h) + stats(ZONG)[1], "部可读"), ("五家", "到杨岐、黄龙")]))
