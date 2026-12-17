# 更新记录：python3 -I gen_updates.py out （在 gen_index.py、gen_sub.py、md2html.py、build.py 之后跑）
# 1. 数每篇的字数；2. 生成 updates.html（逐篇明细）；3. 把“本周更新”和“更新记录”两块填进 index.html。
import html, sys, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from updates import UPDATES, COLOR
OUT = sys.argv[1]
E = html.escape
FONT = '<link href="https://fonts.googleapis.com/css2?family=Noto+Serif+SC:wght@500;600&display=swap" rel="stylesheet">'

# 字数 = 正文里的汉字 + 中文标点（不含页头、页脚、导航、样式和脚本）
HAN = re.compile(r'[、-〿㐀-䶿一-鿿豈-﫿！-～\U00020000-\U0003134f]')
def count(rel):
    s = open(os.path.join(OUT, rel), encoding="utf-8").read()
    parts = re.search(r'<meta name="x-parts" content="([^"]*)">', s)  # 拆成多页的讲义：首页 + 各分页
    if parts:
        own = 0 if '<meta name="x-hub"' in s else _count(rel, s)  # 总入口页只是简介和路标，不算字数
        return own + sum(count(os.path.join(os.path.dirname(rel), p)) for p in parts.group(1).split())
    return _count(rel, s)

def _count(rel, s):
    s = re.sub(r'(?is)<head\b.*?</head>', '', s)
    s = re.sub(r'(?is)<(script|style|svg|noscript)\b.*?</\1>', '', s)
    if rel.startswith("r/"):
        s = s[s.index("<main"):s.index("</main>")]
    else:
        s = re.sub(r'(?s)<div id="x-bar">.*?</div>', '', s)
        s = re.sub(r'(?s)<footer class="x-foot">.*?</footer>', '', s)
        s = re.sub(r'(?s)<!--apx-->.*?<!--/apx-->', '', s)  # 讲义文末的原文附录不计
        s = re.sub(r'(?s)<!--nav-->.*?<!--/nav-->', '', s)  # 拆页讲义每页重复的目录不计
    s = html.unescape(re.sub(r'<[^>]+>', ' ', s))
    return len(HAN.findall(s))

def wan(n):
    return f"{n/10000:.1f} 万" if n >= 10000 else f"{n:,}"

def dot(d):
    return d.replace("-", ".")

STATUS = ["AI 初稿", "已整理", "问题+解答"]


def auto_books(u, listed):
    """auto="books" 的一期：每部书一行，篇数、字数按这部书生成的阅读页数（前面几期列过的页不算）。"""
    import json
    p = os.path.join(OUT, "r", "_books.json")
    if not os.path.exists(p):
        return None
    rows = []
    for b in json.load(open(p, encoding="utf-8")):
        hs = [f"r/{x['slug']}.html" for x in b["pages"]]
        new = [h for h in hs if h not in listed]
        if not new:
            continue
        dz = sum(1 for x in b["pages"] if x["dz"])
        rows.append(dict(href=hs[0], t=b["t"], v=f"{len(new)} 篇" if len(hs) > 1 else "全文", g=b["era"],
                         k=DZ if dz else "现代阅读", s="AI 初稿", set=None, c=len(new), n=sum(count(h) for h in new)))
    return rows


def npg(rows):
    return sum(r.get("c", 1) for r in rows)


from updates import DZ
_listed = {it[0] for u in UPDATES for it in u["items"]}
for u in list(UPDATES):
    if u.get("auto") == "books":
        rows = auto_books(u, _listed)
        if rows is None:  # 样站：没有全部阅读页，这一期不出
            UPDATES.remove(u)
            continue
        u["rows"], u["chg"] = rows, []
        u["n"] = sum(r["n"] for r in rows)
for u in UPDATES:  # 按上架清单没进仓库的篇目（南师讲义等）不列
    if u.get("auto"):
        continue
    gone = [it[0] for it in u["items"] if not os.path.exists(os.path.join(OUT, it[0]))]
    if gone:
        print(f'{u.get("date", "")}：{len(gone)} 篇这次没生成，不列：{gone[0]}' + (' 等' if len(gone) > 1 else ''))
    u["items"] = [it for it in u["items"] if it[0] not in gone]
    u["changed"] = [c for c in u.get("changed", []) if os.path.exists(os.path.join(OUT, c[0]))]
    u["rows"] = [dict(href=it[0], t=it[1], v=it[2], g=it[3], k=it[4], s=it[5], set=it[6] if len(it) > 6 else None,
                      n=count(it[0])) for it in u["items"]]
    u["chg"] = [dict(href=h, t=t, v=v, g=g, a=a, b=b) for h, t, v, g, a, b in u.get("changed", [])]
    u["n"] = sum(r["n"] for r in u["rows"])

def chips(u):
    """本期各状态的篇数：新增的按自身状态，状态有变化的记“→ 新状态”。"""
    out = []
    for st in STATUS:
        k = npg(r for r in u["rows"] if r["s"] == st)
        if k: out.append(f'<i class="q{STATUS.index(st)}">{E(st)} {k}</i>')
    for st in STATUS:
        k = sum(1 for c in u["chg"] if c["b"] == st)
        if k: out.append(f'<i class="q{STATUS.index(st)} chg">→ {E(st)} {k}</i>')
    return f'<span class="sts">{"".join(out)}</span>'
total = 0
for u in reversed(UPDATES):          # 从第一期往后累计
    total += u["n"]; u["cum"] = total
NART = sum(npg(u["rows"]) for u in UPDATES)

# ---------- 首页：本周更新 ----------
cur = UPDATES[0]
groups = {}
for r in cur["rows"]:
    groups.setdefault(r["g"], []).append(r)
lis = ""
for g, rs in groups.items():
    parts, sets = [], {}
    for r in rs:  # 同一套讲义合成一条，链到套目录页
        if r["set"] and r["set"] in sets:
            sets[r["set"]]["c"] += 1
            continue
        d = dict(href=r["set"] or r["href"], t=r["t"], v=r["v"], c=1, set=r["set"])
        parts.append(d)
        if r["set"]:
            sets[r["set"]] = d
    links = "".join(f'<a href="{E(d["href"])}">{E(d["t"])}<small> {E(str(d["c"]) + " 篇讲义" if d["set"] else d["v"])}</small></a>' for d in parts)
    lis += (f'<li style="--c:{COLOR.get(g, "#666")}"><span class="wg">{E(g)}</span>'
            f'<span class="wa">{links}</span><span class="wn">{npg(rs)} 篇 · {wan(sum(r["n"] for r in rs))}字</span></li>')
NEW = f'''<hr>
<section id="new" class="band"><div class="in">
 <div class="maph"><h2>本周更新</h2><p>第 {cur["no"]} 期 · {dot(cur["date"])} · {E(cur["title"])}</p></div>
 <div class="upd">
  <div class="upd-s"><div><b>{npg(cur["rows"]):,}</b>篇</div><div><b>{wan(cur["n"])}</b>字</div>{chips(cur)}<p>{E(cur["note"])}</p></div>
  <div><ul class="upd-l">{lis}</ul><a class="more" href="updates.html#u{cur["no"]}">逐篇字数 <span aria-hidden="true">→</span></a></div>
 </div>
</div></section>
'''

# ---------- 首页：更新记录（每期一行） ----------
trs = "".join(
    f'<tr><td><a href="updates.html#u{u["no"]}">第 {u["no"]} 期</a><small>{dot(u["date"])}</small></td>'
    f'<td>{E(u["title"])}<small>{E(u["note"])}</small>{chips(u)}</td><td class="r">{npg(u["rows"]):,}</td>'
    f'<td class="r">{u["n"]:,}</td><td class="r hm">{u["cum"]:,}</td></tr>' for u in UPDATES)
LOG = f'''<hr>
<section id="log" class="band"><div class="read wide">
 <h2>更新记录</h2>
 <p>每周更新一次。每一期新增了哪些文章、各篇到了哪个状态（AI 初稿、已整理、问题+解答）、多少字，都记在这里；点期数看逐篇明细。</p>
 <table class="ul-t"><thead><tr><th>期次</th><th>内容</th><th class="r">新增篇</th><th class="r">字数</th><th class="r hm">累计</th></tr></thead>
 <tbody>{trs}</tbody></table>
 <p class="fn">字数按正文的汉字和中文标点计，不含页头、页脚和导航；讲义文末的原文附录不计。</p>
</div></section>
'''

p = os.path.join(OUT, "index.html")
s = open(p, encoding="utf-8").read()
assert "<!--NEW-->" in s and "<!--LOG-->" in s, "先跑 gen_index.py"
s = s.replace("<!--NEW-->", NEW).replace("<!--LOG-->", LOG)
open(p, "w", encoding="utf-8").write(s)

# ---------- updates.html：逐篇明细 ----------
secs = ""
for u in UPDATES:
    rows = "".join(
        f'<tr><td><a href="{E(r["href"])}">{E(r["t"])}</a> <span class="v">{E(r["v"])}</span>'
        f'<small class="om">{E(r["g"])} · {E(r["k"])} · {E(r["s"])}</small></td>'
        f'<td class="hm"><i class="sw" style="--c:{COLOR.get(r["g"], "#666")}"></i>{E(r["g"])}</td>'
        f'<td class="hm">{E(r["k"])}</td><td class="hm">{E(r["s"])}</td><td class="r">{r["n"]:,}</td></tr>'
        for r in u["rows"])
    chg = ""
    if u["chg"]:
        crs = "".join(
            f'<tr><td><a href="{E(c["href"])}">{E(c["t"])}</a> <span class="v">{E(c["v"])}</span>'
            f'<small class="om">{E(c["g"])} · {E(c["a"])} → {E(c["b"])}</small></td>'
            f'<td class="hm"><i class="sw" style="--c:{COLOR.get(c["g"], "#666")}"></i>{E(c["g"])}</td>'
            f'<td class="hm">{E(c["a"])} → <b>{E(c["b"])}</b></td></tr>' for c in u["chg"])
        chg = (f'<h3 class="uh3">状态有变化的 {len(u["chg"])} 篇</h3><table class="ul-t"><thead><tr><th>文章</th>'
               f'<th class="hm">所属</th><th class="hm">状态</th></tr></thead><tbody>{crs}</tbody></table>')
    secs += f'''<section class="up" id="u{u["no"]}">
 <div class="uh"><h2>第 {u["no"]} 期 · {dot(u["date"])}</h2><p><b>{E(u["title"])}</b>　{E(u["note"])}</p>{chips(u)}</div>
 <h3 class="uh3">新增 {npg(u["rows"]):,} 篇</h3>
 <table class="ul-t"><thead><tr><th>文章</th><th class="hm">所属</th><th class="hm">类型</th><th class="hm">状态</th><th class="r">字数</th></tr></thead>
 <tbody>{rows}</tbody>
 <tfoot><tr><td>本期 {npg(u["rows"]):,} 篇</td><td class="hm"></td><td class="hm"></td><td class="hm"></td><td class="r">{u["n"]:,}</td></tr></tfoot></table>
 {chg}
</section>
'''
UPCSS = r'''
.uph{max-width:900px;margin:0 auto}
.uph h1{font-family:var(--serif);font-weight:500;color:var(--head);font-size:clamp(32px,4.6vw,44px);letter-spacing:.12em;margin:0;line-height:1.3}
.uph .tag{max-width:640px}
.ups{max-width:900px;margin:0 auto}
.up{margin-top:56px}
.up:first-child{margin-top:8px}
.uh h2{font-size:22px;letter-spacing:.08em;margin:0 0 6px}
.uh p{margin:0 0 18px;color:var(--soft);font-size:15px;line-height:1.8}
.uh b{color:var(--head);font-weight:600}
.ul-t .v{color:var(--soft);font-size:14px}
.uh .sts{margin:0 0 6px}
.uh3{font-family:var(--serif);font-weight:500;font-size:17px;color:var(--head);margin:30px 0 4px;letter-spacing:.06em}
.sw{display:inline-block;width:8px;height:8px;background:var(--c);margin-right:8px;vertical-align:2px}
'''
page = f'''<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>更新记录 · 茶边读经</title>
<meta name="claude:search" content="茶边读经网站的更新记录：每周一期，逐篇列出新增文章的书名、卷次、所属、类型、状态和字数，并有每期合计。">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>{FONT}
<link rel="stylesheet" href="site.css"><style>{UPCSS}</style></head>
<body>
<div class="promo">个人读书笔记，不是讲经说法 · 引文以 CBETA 为准</div>
<div class="navw"><nav class="nav in"><a class="nm" href="index.html">茶边读经</a><a href="index.html#new">本周更新</a><a href="index.html#map">目录地图</a><a href="index.html#preface">写在前面</a><a href="index.html#tech">技术说明</a><a href="prompts.html">提示词</a></nav></div>
<section class="band sand"><div class="uph">
 <p class="kick"><a href="index.html#log">首页 · 更新记录</a></p>
 <h1>更新记录</h1>
 <p class="tag">每周一期，逐篇记下新增了什么、到了哪个状态、多少字。</p>
 <div class="nums"><div><b>{len(UPDATES)}</b>期</div><div><b>{NART:,}</b>篇</div><div><b>{wan(total)}</b>字</div></div>
</div></section>
<section class="band"><div class="ups">
{secs}
 <p class="fn">字数按正文的汉字和中文标点计，不含页头、页脚和导航；讲义文末的原文附录不计。状态标签三种：AI 初稿、已整理、问题+解答。</p>
</div></section>
<footer class="band dk"><div class="in">
 <p>茶边读经（暂名）· 个人读书笔记，不是讲经说法。<a href="index.html#map">回到目录地图</a></p>
</div></footer>
</body></html>'''
open(os.path.join(OUT, "updates.html"), "w", encoding="utf-8").write(page)
for u in UPDATES:
    print(f'第{u["no"]}期', npg(u["rows"]), '篇', u["n"], '字；', [(r["t"], r["v"], r["n"]) for r in u["rows"]][:8])
