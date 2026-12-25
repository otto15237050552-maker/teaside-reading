import html, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from catalog import *
OUT = sys.argv[1]
E = html.escape

# 首页图块：五时 + 论宗
TILES = [("huayan", "华严", "华严时 · 三七日", "hy.html"), ("ahan", "阿含", "阿含时 · 十二年", "ahan.html"),
         ("fangdeng", "方等", "方等时 · 八年", "fangdeng.html"), ("bore", "般若", "般若时 · 二十二年", "bore.html"),
         ("fahua", "法华", "法华涅槃时 · 八年", "fh.html"), ("zhongguan", "中观", "龙树 · 僧肇", "lun.html#zhongguan"),
         ("weishi", "唯识", "瑜伽 · 成唯识", "lun.html#weishi"), ("chan", "禅宗", "释迦到五宗", "zong.html"),
         ("mi", "密乘", "显密圆通 · 藏传", "pang.html#mi"), ("dandao", "丹道", "参同契 · 悟真篇", "pang.html#dandao")]

TAGC = {XD: "", BH: "", DL: "", JY: "j", YW: "y"}
def tags(it):
    t = "".join(f'<i class="tg {TAGC[k]}">{E(k)}</i>' for k in it["k"])
    if it["copy"]: t += '<i class="tg cp">仅列书目</i>'
    return t

def station(it):
    h = it["href"]
    yw = h if it["lect"] and h else None  # 有讲义总页的（宗镜录），点名字进总页，原文另给一个链接
    h = it["lect"] or h
    ext = bool(h) and h.startswith("http")
    cls = "st on" if h and not ext else ("st cp" if it["copy"] else "st")
    name = (f'<a href="{E(h)}" rel="noopener">{E(it["t"])}</a><i class="ext">CBETA ↗</i>' if ext else
            f'<a href="{E(h)}">{E(it["t"])}</a><i class="now">可读</i>' if h else f'<b>{E(it["t"])}</b>')
    meta = " · ".join(x for x in (it["by"], it["n"]) if x)
    lect = f' <a class="lk" href="{E(yw)}">原文可读 →</a>' if yw else ""
    note = f'<small class="nt">{E(it["note"])}</small>' if it["note"] else ""
    return f'<li class="{cls}">{name}<small>{E(meta)}</small><span class="tgs">{tags(it)}{lect}</span>{note}</li>'

def wushi_block(w):
    out = [f'<section class="line wl" id="w-{w["id"]}" style="--c:{w["c"]}"><h3>{E(w["nm"])}<small>{E(w["span"])}</small></h3>',
           f'<p class="ld">{E(w["d"])}</p>']
    if w.get("go"):
        h, a, b = w["go"]
        out.append(f'<a class="go" href="{h}"><b>{E(a)} <span aria-hidden="true">→</span></b><small>{E(b)}</small></a>')
        subs = HY if w["id"] == "huayan" else FH
        out.append('<ol class="gol">' + "".join(f'<li><a href="{h}#g{k}">{E(g[0])}</a><small>{len(g[2])} 部</small></li>' for k, g in enumerate(subs, 1)) + '</ol>')
    for gname, items in w["groups"]:
        out.append(f'<p class="gh">{E(gname)}</p><ol>{"".join(station(i) for i in items)}</ol>')
    out.append('</section>')
    return "".join(out)

def timeline():
    segs = "".join(f'<a href="{w["page"]}" style="--c:{w["c"]};--g:{max(w["yrs"], 1.6)}">'
                   f'<b>{E(w["nm"])}</b><small>{E(w["span"])}</small>'
                   f'<small class="ct"><span>{stats(wushi_items(w))[0]} 部</span><span>{stats(wushi_items(w))[1]} 部可读</span></small></a>' for w in WUSHI)
    return f'<div class="tl" aria-label="五时说法的时间比例">{segs}</div>'

def line_block(l):
    return (f'<section class="line" id="l-{l["id"]}" style="--c:{l["c"]}"><h3>{E(l["nm"])}</h3>'
            f'<p class="ld">{E(l["d"])}</p><ol>{"".join(station(i) for i in l["items"])}</ol></section>')

# ---------- 禅宗谱系 ----------
ZC = "#b0562f"
def N(n, g, w=(), sch=None, ch=()): return dict(n=n, g=g, w=list(w), s=sch, c=list(ch))
def J(t, h=None): return (t, h, "j")      # 讲义
def Y(t, h=None): return (t, h, "y")      # 原典现代阅读
G = ("指月录", None, "g")                   # 指月录公案

TRUNK = [
 ("释迦—达摩之前", [N("释迦牟尼佛", 0, [J("十二因缘（南师讲）", "a/nanshi-12yinyuan.html")]), N("西天诸祖", 0, sch="摩诃迦叶至般若多罗")]),
 ("达摩到五祖", [N("初祖菩提达摩", 0, [J("少室六门（题达摩）", "a/shaoshi.html"), Y("少室六门"), Y("二入四行观"), Y("达摩禅师观门"), Y("无心论")]),
                N("二祖慧可", 0, [J("二祖慧可 · 茶边细读", "a/erzu.html"), Y("略说修道明心要法"), Y("答向居士书")]),
                N("三祖僧璨", 0, [Y("信心铭", "r/zm-xinxinming.html")]),
                N("四祖道信", 0, [J("入道安心要方便法门", "a/daoxin.html"), Y("入道安心要方便法门")]),
                N("五祖弘忍", 0, [J("最上乘论", "a/zuishang.html"), Y("最上乘论")])]),
 ("六祖", [N("六祖慧能", 0, [Y("六祖坛经", "r/zm-tanjing.html"), Y("金刚经口诀"), Y("金刚经解义")])]),
]
LINJI_LATER = N("兴化存奖", 6, ch=[N("南院慧颙", 7, ch=[N("风穴延沼", 8, ch=[N("首山省念", 9, ch=[N("汾阳善昭", 10, ch=[
    N("石霜楚圆", 11, ch=[N("杨岐方会", 12, [G], "杨岐派"), N("黄龙慧南", 12, [G], "黄龙派")])])])])])])
NANYUE = N("南岳怀让", 1, [G], ch=[
  N("马祖道一", 2, [J("马祖语录 · 茶边细读", "a/mazu.html"), Y("马祖语录", "r/zm-mazu.html"), G], ch=[
    N("百丈怀海", 3, [J("百丈怀海 · 十二回", "a/baizhang.html"), Y("百丈语录"), Y("百丈广录卷三"), G], ch=[
      N("黄檗希运", 4, [J("传心法要 · 带读", "a/chuanxin.html"), J("传心法要 · 喝茶细读", "a/chuanxin-cha.html"), J("宛陵录", "a/wanling.html"), Y("传心法要"), Y("宛陵录")], ch=[
        N("临济义玄", 5, [J("临济录 · 茶边细读", "a/linji.html"), J("临济公案与开示（南师讲）", "a/nanshi-linji.html"), Y("临济录"), G], "临济宗", ch=[LINJI_LATER])]),
      N("沩山灵祐", 4, [Y("沩山语录"), G], "沩仰宗", ch=[N("仰山慧寂", 5, [Y("仰山语录"), G]), N("香严智闲", 5, [G])])]),
    N("南泉普愿", 3, ch=[N("赵州从谂", 4, [Y("赵州语录")])]),
    N("大珠慧海", 3, [J("顿悟要门", "a/dunwu.html"), Y("顿悟入道要门论"), Y("诸方门人参问语录"), G]),
    N("西堂智藏", 3, [G]), N("大梅法常", 3, [G]), N("石巩慧藏", 3, [G]),
    N("天王道悟", 3, [G]), N("庞蕴居士", 3, [G])])])
QINGYUAN = N("青原行思", 1, [G], ch=[
  N("石头希迁", 2, [J("南师讲石头希迁", "a/nanshi-shitou.html"), J("参同契（南师讲）", "a/nanshi-cantongqi.html"), G], ch=[
    N("药山惟俨", 3, [G], ch=[
      N("云岩昙晟", 4, ch=[N("洞山良价", 5, [J("洞山良价 · 茶边细读", "a/dongshan.html"), J("功勋五位", "a/gongxun.html"), Y("洞山语录")], "曹洞宗", ch=[
        N("曹山本寂", 6, [J("曹山本寂 · 茶边细读", "a/caoshan.html"), Y("曹山语录（上下）"), G]), N("云居道膺", 6, [G]), N("疏山匡仁", 6, [G])])]),
      N("船子德诚", 4, ch=[N("夹山善会", 5, [J("夹山目前无法（南师讲）", "a/nanshi-jiashan.html"), G])])]),
    N("天皇道悟", 3, [G], ch=[N("龙潭崇信", 4, ch=[N("德山宣鉴", 5, [G], ch=[N("雪峰义存", 6, [G], ch=[
      N("云门文偃", 7, [J("云门文偃 · 茶边细读", "a/yunmen.html"), Y("云门广录"), G], "云门宗"),
      N("玄沙师备", 7, ch=[N("罗汉桂琛", 8, ch=[N("法眼文益", 9, [Y("文益语录")], "法眼宗")])])])])])]),
    N("丹霞天然", 3, [G], ch=[N("翠微无学", 4, ch=[N("投子大同", 5, [G])])])])])
PANG_ZEN = [N("永嘉玄觉", 1, [J("永嘉集", "a/yongjia.html"), G]),  # 用户 12-15：地图上只留一个入口，讲义、原文、证道歌从入口页分路
            N("南阳慧忠", 1, [G]),
            N("牛头法融", 0, [G], sch="四祖旁出")]
OTHER = [N("刘洙源", 0, [J("佛法要领 · 茶话研读", "a/fofa.html"), Y("佛法要领（笔记标注）")]),
         N("南师讲法专题", 0, [J("三际托空", "a/nanshi-sanji.html"), J("坦然而住", "a/nanshi-tanran.html"), J("无上密法与呸字法门", "a/nanshi-pei.html")])]
CNN = dict(enumerate("〇一二三四五六七八九十", 0)); CNN.update({11: "十一", 12: "十二"})

def size(w):
    ks = {k for _, _, k in w}
    return "big" if "j" in ks else ("mid" if ks else "sm")

def works_html(w):
    js = [x for x in w if x[2] == "j"]; ys = [x for x in w if x[2] != "j"]
    def one(t, h, k):
        if h: return f'<span class="lk"><a href="{E(h)}">{E(t)}</a><i class="now">可读</i></span>'
        return f'<span>{E(t)}</span>'
    out = ""
    if js: out += f'<p class="wk">{"".join(one(*x) for x in js)}</p>'
    if ys: out += f'<p class="wk ys"><i class="yl">原典</i>{"".join(one(*x) for x in ys)}</p>'
    return out

def compress(nd):
    names, gens, cur = [nd["n"]], [nd["g"]], nd
    while not cur["w"] and not cur["s"] and len(cur["c"]) == 1 and not cur["c"][0]["w"]:
        cur = cur["c"][0]; names.append(cur["n"]); gens.append(cur["g"])
    return names, gens, cur

# ---------- 点祖师名字进去（用户 12-17 定） ----------
# 谱系里名字下面不再挂讲义、原典按钮，点名字：
#   有一份拆页讲义的 → 讲义入口页 a/<讲义>.html（简介 + 讲义 + 原文，永嘉集那样）；这位祖师别的原典、指月录公案、单页讲义，
#     gen_people.py 补成入口页里的卡片；
#   没有讲义入口页、只有一处可读的 → 直接进那一页；
#   几处可读又没有讲义入口页（六祖、沩山、仰山），或有两份讲义（黄檗）→ gen_people.py 另做小导读页 a/zu-<名>.html。
# 讲义自带全书原文的语录（拆页时成了 a/<讲义>-yw），原典条目就指到那里，books.py 不另出阅读页：全站只留一份原文。
HANDOUT_YW = {"少室六门": "shaoshi", "略说修道明心要法": "erzu", "答向居士书": "erzu", "入道安心要方便法门": "daoxin",
              "最上乘论": "zuishang", "马祖语录": "mazu", "百丈语录": "baizhang", "百丈广录卷三": "baizhang",
              "传心法要": "chuanxin", "宛陵录": "wanling", "临济录": "linji", "顿悟入道要门论": "dunwu",
              "诸方门人参问语录": "dunwu", "洞山语录": "dongshan", "曹山语录（上下）": "caoshan", "云门广录": "yunmen"}
ZU = {"六祖慧能": "huineng", "沩山灵祐": "guishan", "仰山慧寂": "yangshan", "黄檗希运": "huangbo"}

def _tree():
    """→ [(节点, 师父节点或 None)]，主干按先后，六祖门下、四祖旁出（牛头）接上。"""
    out, prev = [], None
    for _, nodes in TRUNK:
        for nd in nodes:
            out.append((nd, prev)); prev = nd
    by = {nd["n"]: nd for nd, _ in out}
    def walk(nd, par):
        out.append((nd, par))
        for c in nd["c"]: walk(c, nd)
    for nd in [NANYUE, QINGYUAN] + PANG_ZEN:
        walk(nd, by.get("四祖道信") if nd["n"] == "牛头法融" else by.get("六祖慧能"))
    for nd in OTHER:
        walk(nd, None)
    return out

def _hub(h):
    p = os.path.join(OUT, h) if h else ""
    return bool(h) and h.startswith("a/") and os.path.isfile(p) and 'class="hub"' in open(p, encoding="utf-8").read()

def _yw():
    """讲义自带原文的原典 → 讲义的原文页（样站讲义没拆页时不动）。"""
    for nd, _ in _tree():
        nd["w"][:] = [(t, f"a/{HANDOUT_YW[t]}-yw.html", k)
                      if k == "y" and t in HANDOUT_YW and os.path.isfile(os.path.join(OUT, f"a/{HANDOUT_YW[t]}-yw.html")) else (t, h, k)
                      for t, h, k in nd["w"]]

def dest(nd):
    """点名字去哪：dict(href, hub=讲义入口页, extra=要补进入口页的条目) 或 dict(href, page=小导读页要列的条目)；没有可读的给 None。"""
    live = [w for w in nd["w"] if w[1]]
    if not live:
        return None
    hubs = [w for w in live if w[2] == "j" and _hub(w[1])]
    cov = {h for w in hubs for h in (w[1], w[1][:-5] + "-yw.html")}
    if len(hubs) == 1:
        return dict(href=hubs[0][1], hub=hubs[0][1], extra=[w for w in live if w[1] not in cov])
    if len(live) == 1:
        return dict(href=live[0][1])
    if nd["n"] in ZU:
        return dict(href=f"a/zu-{ZU[nd['n']]}.html", page=[w for w in live if w[1] not in cov or w in hubs], hubs=hubs)
    print(f"谱系：{nd['n']} 有 {len(live)} 处可读，没有入口页，先链第一处（要小导读页就加进 gen_data.ZU）")
    return dict(href=live[0][1])

def name_html(nd, nm):
    d = dest(nd)
    return f'<a href="{E(d["href"])}">{nm}</a>' if d else nm

def node_html(nd):
    names, gens, last = compress(nd)
    sz = size(last["w"]) if len(names) == 1 else "sm"
    on = bool(dest(last))
    gl = ""
    if gens[0]:
        gl = f'{CNN[gens[0]]}代' if len(gens) == 1 else f'{CNN[gens[0]]}至{CNN[gens[-1]]}代'
    sch = f'<i class="sch">{E(last["s"])}</i>' if last["s"] else ""
    nm = '<b class="ar">›</b>'.join(f'<span class="w">{name_html(last, E(x)) if k == len(names) - 1 else E(x)}</span>'
                                    for k, x in enumerate(names))
    kids = "".join(f"<li>{node_html(c)}</li>" for c in last["c"])
    kids = f"<ul>{kids}</ul>" if kids else ""
    gen = f'<i class="gen">{gl}</i>' if gl else ""
    return f'<div class="nd {sz}{" on" if on else ""}"><span class="nn">{nm}</span>{gen}{sch}</div>{kids}'

def trunk_html():
    out, col = [], 1
    for cap, nodes in TRUNK:
        out.append(f'<i class="cap" style="grid-column:{col}/{col+len(nodes)}">{E(cap)}</i>')
        for nd in nodes:
            on = bool(dest(nd))
            sub = f'<small class="sub">{E(nd["s"])}</small>' if nd["s"] else ""
            end = " end" if nd["n"] == "六祖慧能" else ""
            out.append(f'<div class="tn {size(nd["w"])}{" on" if on else ""}{end}" style="grid-column:{col}"><span class="nn">{name_html(nd, E(nd["n"]))}</span>{sub}</div>')
            col += 1
    return f'<div class="trunk">{"".join(out)}</div>'

def zen_block():
    pang = "".join(f'<li>{node_html(n)}</li>' for n in PANG_ZEN)
    fork = (f'<div class="fork2"><i class="cap fc">六祖门下</i>'
            f'<ul class="tree c1"><li>{node_html(NANYUE)}</li></ul>'
            f'<ul class="tree c2"><li>{node_html(QINGYUAN)}</li></ul>'
            f'<ul class="tree c3">{pang}<li class="nt3"><p class="note2">永嘉、慧忠是六祖门下旁出；牛头是四祖旁出。天王道悟一系，宋人有“龙潭出自天王”之说，这里仍按《传灯录》把龙潭接在天皇下。</p></li></ul></div>')
    oth = "".join(f'<li>{node_html(o)}</li>' for o in OTHER)
    zong = "".join(station(i) for i in ZONG)
    return (f'<section class="zen" id="l-chan" style="--c:{ZC}"><h3>禅宗</h3>'
            f'<p class="ld">按师承一代代排，点祖师的名字进去读。大字的祖师有讲义，中字的有原典或指月录公案，小字只列名，用来接上传承。</p>'
            f'{trunk_html()}{fork}'
            f'<div class="oth2"><div><i class="cap">近代与专题</i><ul class="tree">{oth}</ul></div>'
            f'<div class="line zg" id="zg"><i class="cap">宗门总论与人物</i><ol>{zong}</ol></div></div></section>')

def zen_works():
    """禅宗谱系里列到的作品（讲义 + 原典），去掉“指月录”这种标记。"""
    out = []
    def walk(nd):
        out.extend(x for x in nd["w"] if x[2] != "g")
        for c in nd["c"]:
            walk(c)
    for _, nodes in TRUNK:
        for nd in nodes:
            walk(nd)
    for nd in [NANYUE, QINGYUAN] + PANG_ZEN + OTHER:
        walk(nd)
    return out


# ---------- 正式网站：按 md2html.py 写的 r/_books.json 点亮目录、谱系 ----------
# 每部书按书名（books.py 的 cat 或 t）对上目录条目：十卷以上的给分卷方块（目录原有方块、块数对得上的沿用原来的字），
# 分卷文件很多的（楞严 241 课、成唯识 218 段）按卷合成一块，链到这一卷第一篇；十卷以内的整部一张卡片，链到第一卷。
# 禅宗谱系里的原典（Y）按书名点亮，指月录公案（G）挂到同名祖师。样站（没有 _books.json）时不动。
def _autolink():
    import json
    p = os.path.join(OUT, "r", "_books.json")
    if not os.path.exists(p):
        return
    items, nodes = {}, []
    def walk(x):
        if isinstance(x, dict):
            if set(x) == {"t", "by", "n", "k", "href", "lect", "note", "copy", "vols"}:
                items.setdefault(x["t"], []).append(x)
                return
            if set(x) == {"n", "g", "w", "s", "c"}:
                nodes.append(x)
            for v in x.values(): walk(v)
        elif isinstance(x, (list, tuple)):
            for v in x: walk(v)
    walk((HY, FH, WUSHI, LUN, ZONG, PANG, TRUNK, NANYUE, QINGYUAN, PANG_ZEN, OTHER))
    alias = {"庞蕴": "庞蕴居士"}
    miss = []
    for b in json.load(open(p, encoding="utf-8")):
        ps = b["pages"]
        first = f"r/{ps[0]['slug']}.html"
        if b["zy"]:
            for nd in nodes:
                if nd["n"] == alias.get(b["zy"], b["zy"]):
                    nd["w"][:] = [("指月录", first, "g") if w[2] == "g" else w for w in nd["w"]]
            continue
        if b["zen"]:
            for nd in nodes:
                nd["w"][:] = [(w[0], first, "y") if w[2] == "y" and w[0] == b["zen"] else w for w in nd["w"]]
        its = items.get(b["cat"], [])
        if not its and not b["zen"]:
            miss.append(b["cat"])
        for it in its:
            it["href"] = first
            if any(x["juan"] for x in ps):
                vs, seen = [], set()
                for x in ps:
                    if x["juan"] and x["juan"] not in seen:
                        seen.add(x["juan"])
                        vs.append((x["juan"], f"r/{x['slug']}.html"))
                it["vols"] = vs if len(vs) > 1 else None
            elif it["vols"] and len(it["vols"]) == len(ps):
                it["vols"] = [(l, f"r/{x['slug']}.html") for (l, _), x in zip(it["vols"], ps)]
            elif len(ps) > 10:
                it["vols"] = [(x["short"], f"r/{x['slug']}.html") for x in ps]
            else:
                it["vols"] = None
    if miss:
        print("目录里对不上书名的：", "、".join(miss))

_autolink()


# ---------- 正式网站：没生成的页不列 ----------
# 按上架清单没进仓库的讲义（南师讲义、般若正观等）不生成页面，目录和谱系里也不列，免得坏链接。
# make.py 先跑 md2html.py、build.py，再跑首页和各目录页，所以这里能看到哪些页已经生成；
# 单独跑（输出目录里还没有 a/）时不动。
def _gone(h):
    return (bool(h) and not h.startswith(("http", "#")) and os.path.isdir(os.path.join(OUT, "a"))
            and not os.path.exists(os.path.join(OUT, h.split("#")[0])))

def _prune(x):
    if isinstance(x, dict):
        if set(x) == {"t", "by", "n", "k", "href", "lect", "note", "copy", "vols"}:  # 目录条目 I()
            if _gone(x["href"]): x["href"] = None
            if _gone(x["lect"]):
                x["lect"] = None
                x["k"][:] = [k for k in x["k"] if k != JY]
            return
        if set(x) == {"n", "g", "w", "s", "c"}:  # 谱系节点 N()
            x["w"][:] = [w for w in x["w"] if not (w[2] == "j" and _gone(w[1]))]
        for v in x.values(): _prune(v)
    elif isinstance(x, (list, tuple)):
        for v in x: _prune(v)
        if isinstance(x, list):  # 只剩讲义、讲义又没生成的条目，整条拿掉
            x[:] = [v for v in x if not (isinstance(v, dict) and set(v) >= {"t", "lect", "k"} and not v["k"] and not v["href"])]

for _x in (HY, FH, WUSHI, LUN, ZONG, PANG, TRUNK, NANYUE, QINGYUAN, PANG_ZEN, OTHER):
    _prune(_x)
# 近代与专题里什么都不剩的节点（南师讲法专题）拿掉；主干上的释迦牟尼佛、西天诸祖即使没有可读的也要留着
OTHER[:] = [nd for nd in OTHER if nd["w"] or nd["c"] or nd["s"]]
_yw()
