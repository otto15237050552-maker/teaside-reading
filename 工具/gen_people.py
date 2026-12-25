# 禅宗谱系的人名入口：python3 -I gen_people.py <输出目录>（build.py 之后、gen_index.py 之前跑）
# 谱系里点祖师名字去哪，由 gen_data.dest() 定（用户 12-17 定：名字下面不再挂按钮，点名字进讲义入口页）。这里做两件事：
#   1. 有讲义入口页的祖师：把他别的原典、指月录、单页讲义补成入口页“从这里进去”里的卡片；
#      指月录卷一到卷五里有的（达磨、慧可、道信、弘忍、马祖、永嘉），卡片直接进讲他的那一讲，不写讲次（用户 12-25 定）；
#   2. 几处可读又没有讲义入口页（三祖、六祖、怀让、行思、石头、沩山、仰山）或有两份讲义（黄檗）的：另做小导读页 a/zu-<名>.html，
#      版式照讲义入口页（简介 + 卡片），讲义入口页里的卡片原样搬过来，原文只链讲义带的那一份。
import os, re, sys
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "gen_data.py"), encoding="utf-8").read())


def rel(h):
    """站内地址（相对站点根）→ 相对 a/ 的地址。"""
    return h[2:] if h.startswith("a/") else "../" + h


def card(w, nd):
    t, h, k = w
    if k == "z":
        tag, title, desc = "讲义 · AI 初稿", f"指月录 · {nd['n']}", "《指月录》茶边细读里讲这位祖师的那一讲，从这里读起。"
    elif k == "v":
        tag, title, desc = "原文", f"指月录原文 · {nd['n']}", "《指月录》里这位祖师的全文，现代阅读版。"
    elif k == "g":
        two = any(x[2] == "z" for x in nd["w"])  # 永嘉：讲义讲的是六祖章里那一段，公案是他自己的一篇
        tag, title, desc = "公案", f"指月录{'公案' if two else ''} · {nd['n']}", "《指月录》里记的这位祖师的机缘语句，现代阅读版。"
    elif k == "y":
        n = NPAGE.get(h, 1)
        tag, title, desc = "原文", f"原文 · {t}", ("取自“现代阅读版”，一页读完。" if n == 1 else f"取自“现代阅读版”，共 {n} 卷，一卷一页，可以前后翻。")
    else:
        tag, title, desc = "讲义 · AI 初稿", t, "一页读完。"
    return (f'<a href="{E(rel(h))}" data-zu><i>{E(tag)}</i><b>{E(title)}</b>'
            f'<small>{E(desc)}</small><span class="go">进去 →</span></a>')


NPAGE = {}  # 阅读页第一页 → 这部书几页（md2html.py 写的 r/_books.json）
if os.path.exists(os.path.join(OUT, "r", "_books.json")):
    import json
    NPAGE = {f"r/{b['pages'][0]['slug']}.html": len(b["pages"]) for b in json.load(open(os.path.join(OUT, "r", "_books.json"), encoding="utf-8"))}

HUB = re.compile(r'(<div class="hub" style="--n:)(\d+)(">)(.*?)(</div>)', re.S)


def inject(hub, extra, nd):
    p = os.path.join(OUT, hub)
    s = open(p, encoding="utf-8").read()
    if "data-zu" in s:
        return 0
    if 'class="pairs"' in s:  # 讲义、原文一篇一格的入口页（达磨）：build.py HUB 的 pairs 里已经写全，这里只查有没有漏
        for w in extra:
            if f'href="{rel(w[1])}"' not in s:
                print(f"{hub} 漏了 {w[0]}：{w[1]}，加到 build.py HUB 的 pairs 里")
        return 0
    def sub(m):
        n = len(re.findall(r"<a ", m.group(4))) + len(extra)
        return f'{m.group(1)}{min(n, 3)}{m.group(3)}{m.group(4)}{"".join(card(w, nd) for w in extra)}{m.group(5)}'
    s2 = HUB.sub(sub, s, count=1)
    open(p, "w", encoding="utf-8").write(s2)
    return len(extra)


def hub_parts(h):
    """讲义入口页 → (书名, 卡片 html)"""
    s = open(os.path.join(OUT, h), encoding="utf-8").read()
    t = re.sub(r"<[^>]+>", "", re.search(r"<h1>(.*?)<small>", s, re.S).group(1)).strip()
    m = HUB.search(s)
    return t, (m.group(4) if m else "")


def person(nd, par, d, tpl):
    name = nd["n"]
    kids = [c["n"] for c in nd["c"]] + [x["n"] for x, p in _tree() if p is nd and x not in nd["c"]]
    sub = " · ".join(x for x in ([f"六祖下{CNN[nd['g']]}代"] if nd["g"] else []) + ([nd["s"]] if nd["s"] else []))
    intro = name + (f"，师承{par['n']}" if par else "") + (f"；门下有{'、'.join(kids)}" if kids else "") + "。点下面的卡片进去读。"
    secs = []
    for w in d["hubs"]:
        t, cards = hub_parts(w[1])
        secs.append(f'<h2 class="sh">{E(t)}</h2>\n<div class="hub" style="--n:{min(3, cards.count("<a ") + 1)}">{cards}'
                    f'<a href="{E(rel(w[1]))}"><i>简介</i><b>{E(t)} · 入口页</b><small>这份讲义的简介，讲什么、怎么读。</small>'
                    f'<span class="go">进去 →</span></a></div>')
    rest = [w for w in d["page"] if w not in d["hubs"]]
    if rest:
        secs.append(f'<h2 class="sh">{"从这里进去" if not d["hubs"] else "也可以读"}</h2>\n'
                    f'<div class="hub" style="--n:{min(3, len(rest))}">{"".join(card(w, nd) for w in rest)}</div>')
    head = tpl[:tpl.index("<body")]
    head = re.sub(r"<title>.*?</title>", f"<title>{E(name)} · 宗门 · 茶边读经</title>", head, flags=re.S)
    head = re.sub(r'<meta name="(?:claude:search|description)" content="[^"]*">',
                  f'<meta name="description" content="{E(name)}：茶边读经禅宗谱系里这位祖师名下的讲义、原文和指月录公案。">', head)
    body = f'''<body style="--c:{ZC}">
<nav class="bar"><a class="nm" href="../index.html">茶边读经</a><a href="../zong.html">宗门</a><a href="../index.html#map">目录地图</a></nav>
<header class="ph"><div class="in">
<p class="kick"><a href="../zong.html">宗门 · 禅宗谱系</a></p>
<h1>{E(name)}{f"<small>{E(sub)}</small>" if sub else ""}</h1>
</div></header>
<main class="rd">
<h2 class="sh">简介</h2>
<div class="intro"><p>{E(intro)}</p></div>
{chr(10).join(secs)}
</main>
<footer class="ft"><p>讲义、白话由 AI 生成，未经逐字校订。引文以 CBETA 为准。茶边读经（暂名）· 个人读书笔记，不是讲经说法。</p></footer>
</body></html>'''
    open(os.path.join(OUT, d["href"]), "w", encoding="utf-8").write(head + body)


tpl = None
for f in sorted(os.listdir(os.path.join(OUT, "a"))):
    if f.endswith(".html") and _hub("a/" + f):
        tpl = open(os.path.join(OUT, "a", f), encoding="utf-8").read()
        break
ni = np_ = 0
for nd, par in _tree():
    d = dest(nd)
    if not d:
        continue
    if d.get("hub") and d["extra"]:
        ni += inject(d["hub"], d["extra"], nd)
    if d.get("page"):
        if tpl is None:
            print(f"没有讲义入口页可当样板，{nd['n']} 的小导读页不做")
            continue
        person(nd, par, d, tpl)
        np_ += 1
print(f"讲义入口页补了 {ni} 张卡片；小导读页 {np_} 页")
