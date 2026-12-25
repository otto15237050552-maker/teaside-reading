# 禅宗谱系的人名入口：python3 -I gen_people.py <输出目录>（build.py 之后、gen_index.py 之前跑）
# 谱系里点祖师名字去哪，由 gen_data.dest() 定（用户 12-17 定：名字下面不再挂按钮，点名字进讲义入口页）。这里做两件事：
#   1. 有讲义入口页的祖师：页面 build.py 已经出好（排法在 ruko.py），这里只查谱系里他名下能读的，入口页有没有漏；
#   2. 几处可读又没有讲义入口页（三祖、六祖、怀让、行思、石头、沩山、仰山）或有两份讲义（黄檗）的：另做小导读页 a/zu-<名>.html，
#      版式跟讲义入口页一样，简介和排法也在 ruko.py。
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ruko as RK
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "gen_data.py"), encoding="utf-8").read())


def rel(h):
    """站内地址（相对站点根）→ 相对 a/ 的地址。"""
    return h[2:] if h.startswith("a/") else "../" + h


def check(slug, works):
    """谱系里他名下能读的，入口页里都要有"""
    have = RK.links(RK.PAGES[slug])
    n = 0
    for t, h, k in works:
        u = rel(h).split("#")[0]
        # 讲义入口页本身、原文目录页：入口页里列的是拆开的各篇
        if u in have or any(x.startswith(u[:-5] + "-") for x in have):
            n += 1
        else:
            print(f"a/{slug}.html 漏了 {t}：{h}，加到 ruko.py 里，简介也跟着改写")
    return n


def person(nd, slug, tpl):
    p = RK.PAGES[slug]
    head = tpl[:tpl.index("<body")]
    head = re.sub(r"<title>.*?</title>", f"<title>{E(p['name'])} · 宗门 · 茶边读经</title>", head, flags=re.S)
    head = re.sub(r'<meta name="(?:claude:search|description)" content="[^"]*">',
                  f'<meta name="description" content="{E(p["name"])}：茶边读经禅宗谱系里这位祖师名下的讲义和原文。">', head)
    body = f'''<body style="--c:{ZC}">
<nav class="bar"><a class="nm" href="../index.html">茶边读经</a><a href="../zong.html">宗门</a><a href="../index.html#map">目录地图</a></nav>
<header class="ph"><div class="in">
<p class="kick"><a href="../zong.html">{E(p["kick"])}</a></p>
<h1>{E(p["name"])}<small>{E(p["sub"])}</small></h1>
</div></header>
<main class="rd">
<h2 class="sh">简介</h2>
<div class="intro">{"".join(f"<p>{E(x)}</p>" for x in p["intro"])}</div>
{RK.body(p, OUT)}</main>
<footer class="ft"><p>讲义由 AI 生成，是 AI 初稿，未经逐字校订。引文以 CBETA 为准。茶边读经（暂名）· 个人读书笔记，不是讲经说法。</p></footer>
</body></html>'''
    open(os.path.join(OUT, "a", f"{slug}.html"), "w", encoding="utf-8").write(head + body)


tpl = None
for f in sorted(os.listdir(os.path.join(OUT, "a"))):
    if f.endswith(".html") and _hub("a/" + f):
        tpl = open(os.path.join(OUT, "a", f), encoding="utf-8").read()
        break
ni = np_ = 0
for nd, par in _tree():
    d = dest(nd)
    if not d or not (d.get("hub") or d.get("page")):
        continue
    slug = os.path.basename(d["href"])[:-5]
    if slug not in RK.PAGES:
        print(f"{nd['n']} 的入口页 a/{slug}.html 还没有排法，加到 ruko.py 里")
        continue
    if d.get("page"):
        if tpl is None:
            print(f"没有讲义入口页可当样板，{nd['n']} 的小导读页不做")
            continue
        person(nd, slug, tpl)
        np_ += 1
    ni += check(slug, [w for w in nd["w"] if w[1]])
print(f"入口页核对 {ni} 处可读；小导读页 {np_} 页")
