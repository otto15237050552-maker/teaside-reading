# 宗门讲义、原文页共用的左侧目录。用户 12-17 定（先只做宗门）：
#   讲义各页照永嘉集的目录：左边竖排，“第几回”作组名，下面一讲一行（小字讲次 + 小标题），当前一讲标红；
#   原文页左边也有目录（各篇 + 本页小标题），目录固定在左边、不随页面滚动，带“隐藏”按钮。
# 宽屏（≥1000px）目录常驻、正文右移，隐藏与否记在本机（localStorage）；窄屏默认收起，左下角“目录”按钮拉出来。
# 翻到同一本书的下一页时，目录停在原来的位置，不跳（滚动位置记在 sessionStorage）；当前一讲不在视野里才挪过去。
# 没拆页的一整页讲义：目录项直接是页内锚点（href="#…"），读到哪一节标到哪一节。
# 用法：页头加 HEAD，正文前放 render(groups, here)；groups = [dict(t=组名或 None, href=组名链接或 None, items=[
#   dict(href=链接, k=小字（讲次/篇次）, t=标题, sub=[(锚点链接, 文字, 层级 0/1)])])]
import html
import re

E = html.escape
WIDE = 1000

HEAD = '''<style id="x-side-css">
.x-side{position:fixed;top:0;left:0;bottom:0;width:264px;z-index:60;box-sizing:border-box;overflow-y:auto;overscroll-behavior:contain;
 margin:0;padding:22px 16px 56px 22px;background:#FFFEF2;border-right:1px solid #DCDAD0;text-align:left;letter-spacing:.02em;
 font:15px/1.5 "Noto Serif SC","Source Han Serif SC","Songti SC","STSong",serif;color:#666;
 transform:translateX(-102%);visibility:hidden;transition:transform .18s ease,visibility .18s}
html.x-side-on .x-side{transform:none;visibility:visible}
.x-side *{box-sizing:border-box}
.x-side .x-sh{display:flex;align-items:center;justify-content:space-between;gap:8px;margin:0 0 14px}
.x-side .x-sh b{font:600 12px/1.6 -apple-system,BlinkMacSystemFont,"PingFang SC","Noto Sans SC","Microsoft YaHei",sans-serif;letter-spacing:.2em;color:#666}
.x-side .x-hide{font:12px/1.6 -apple-system,BlinkMacSystemFont,"PingFang SC","Noto Sans SC","Microsoft YaHei",sans-serif;letter-spacing:.08em;color:#666;
 background:none;border:1px solid #DCDAD0;border-radius:99px;padding:1px 10px;margin:0;cursor:pointer}
.x-side .x-hide:hover,.x-side .x-hide:focus-visible{color:#b0562f;border-color:#b0562f}
.x-side ol{list-style:none;margin:0;padding:0}
.x-side li{list-style:none;margin:0;padding:0;border:0;background:none}
.x-side li::before{content:none}
.x-side a{display:block;text-decoration:none;border:0;background:none;color:#666;box-shadow:none}
.x-side .x-g{margin:18px 0 4px;font:600 12.5px/1.6 -apple-system,BlinkMacSystemFont,"PingFang SC","Noto Sans SC","Microsoft YaHei",sans-serif;letter-spacing:.14em;color:#b0562f}
.x-side .x-g:first-child{margin-top:0}
.x-side .x-g a{color:#b0562f;padding:0}
.x-side .x-g a.on{text-decoration:underline;text-underline-offset:4px}
.x-side .x-i>a{padding:7px 0 7px 14px;border-left:1px solid #DCDAD0;line-height:1.5}
.x-side .x-i>a span{display:block;font:11px/1.6 -apple-system,BlinkMacSystemFont,"PingFang SC","Noto Sans SC","Microsoft YaHei",sans-serif;letter-spacing:.12em;opacity:.8}
.x-side .x-i>a:hover,.x-side .x-i>a:focus-visible{color:#252525}
.x-side .x-i>a.on,.x-side .x-i>a.at{color:#b0562f;border-left:2px solid #b0562f;padding-left:13px}
.x-side .x-sub{border-left:1px solid #DCDAD0;padding:0 0 6px}
.x-side .x-sub a{padding:3px 0 3px 24px;font-size:13.5px;line-height:1.5;color:#777}
.x-side .x-sub .d1 a{padding-left:38px;font-size:13px}
.x-side .x-sub a:hover,.x-side .x-sub a:focus-visible{color:#252525}
.x-side .x-sub a.at{color:#b0562f}
.x-show{position:fixed;left:14px;bottom:calc(16px + env(safe-area-inset-bottom,0px));z-index:59;display:none;margin:0;
 font:13px/1.6 -apple-system,BlinkMacSystemFont,"PingFang SC","Noto Sans SC","Microsoft YaHei",sans-serif;letter-spacing:.1em;color:#252525;
 background:#FFFEF2;border:1px solid #252525;border-radius:99px;padding:5px 15px;cursor:pointer;box-shadow:0 2px 10px rgba(0,0,0,.08)}
.x-show:hover,.x-show:focus-visible{color:#b0562f;border-color:#b0562f}
html:not(.x-side-on) .x-show{display:block}
@media(min-width:''' + str(WIDE) + '''px){html.x-side-on body{padding-left:264px}}
@media(max-width:''' + str(WIDE - 1) + '''px){.x-side{width:min(300px,86vw);box-shadow:0 0 40px rgba(0,0,0,.18)}}
@media(prefers-reduced-motion:reduce){.x-side{transition:none}}
@media print{.x-side,.x-show{display:none!important}html.x-side-on body{padding-left:0!important}}
</style>
<script>try{(function(){var on=matchMedia("(min-width:''' + str(WIDE) + '''px)").matches;try{if(localStorage.getItem("x-side")==="0")on=false}catch(e){}
if(on)document.documentElement.classList.add("x-side-on")})()}catch(e){}</script>'''

JS = '''<script>try{(function(){var d=document.documentElement,s=document.getElementById("x-side"),w=matchMedia("(min-width:''' + str(WIDE) + '''px)");
function set(on,keep){d.classList.toggle("x-side-on",on);if(keep&&w.matches)try{localStorage.setItem("x-side",on?"1":"0")}catch(e){}}
s.querySelector(".x-hide").addEventListener("click",function(){set(false,1)});
document.querySelector(".x-show").addEventListener("click",function(){set(true,1)});
document.addEventListener("click",function(e){if(!w.matches&&d.classList.contains("x-side-on")&&!s.contains(e.target)&&!e.target.closest(".x-show"))set(false)});
document.addEventListener("keydown",function(e){if(e.key==="Escape"&&!w.matches)set(false)});
function fit(){var on=w.matches;try{if(localStorage.getItem("x-side")==="0")on=false}catch(e){}set(on)}
if(w.addEventListener)w.addEventListener("change",fit);else if(w.addListener)w.addListener(fit);
s.addEventListener("click",function(e){var a=e.target.closest("a");if(a&&!w.matches&&(a.getAttribute("href")||"").charAt(0)==="#")set(false)});
var on=s.querySelector("a.on"),K="x-sc:"+(s.querySelector("a")||s).getAttribute("href"),y=null;try{y=sessionStorage.getItem(K)}catch(e){}
if(y!==null)s.scrollTop=+y;if(on&&(y===null||on.offsetTop<s.scrollTop+50||on.offsetTop+on.offsetHeight>s.scrollTop+s.clientHeight-50))s.scrollTop=Math.max(0,on.offsetTop-s.clientHeight/3);
addEventListener("pagehide",function(){try{sessionStorage.setItem(K,s.scrollTop)}catch(e){}});
var as=[].slice.call(s.querySelectorAll('a[href^="#"]'));if(!as.length)return;
var hs=null;function find(){hs=as.map(function(a){try{return document.getElementById(decodeURIComponent(a.hash.slice(1)))}catch(e){return null}})}
var cur=null,tk=0;function spy(){tk=0;if(!hs)find();var k=-1;for(var i=0;i<hs.length;i++){if(!hs[i])continue;if(hs[i].getBoundingClientRect().top<140)k=i;else break}
var a=k<0?null:as[k];if(a===cur)return;if(cur)cur.classList.remove("at");if(a){a.classList.add("at");
var r=a.getBoundingClientRect(),q=s.getBoundingClientRect();if(r.top<q.top+40||r.bottom>q.bottom-40)s.scrollTop+=r.top-q.top-s.clientHeight/3}cur=a}
addEventListener("scroll",function(){if(!tk){tk=1;requestAnimationFrame(spy)}},{passive:true});
document.addEventListener("DOMContentLoaded",function(){find();spy()})})()}catch(e){}</script>'''


def _txt(x):
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', x))).strip()


KT = re.compile(r'^(第[一二三四五六七八九十百零〇\d]+[讲回篇卷站节门]|开场闲话|开讲之前|结业|附录[一二三四五六七八九十]*|原文)\s*[·：:\s]\s*(.+)$')


def kt(label):
    """『第一讲 · 磨砖作镜』→ ('第一讲', '磨砖作镜')；拆不开的 → ('', 原样)"""
    m = KT.match(label.strip())
    return (m.group(1), m.group(2).strip()) if m else ('', label.strip())


HTAG = re.compile(r'<h([1-5])((?:\s[^>]*)?)>(.*?)</h\1>', re.S)


def heads(body, pre='x-h', depth=2, cap=120):
    """正文里的小标题 → (补上 id 的正文, [(id, 文字, 层级 0/1)])。只有一个的最高一级（多半是篇名）不列；最多列两级，太多只列一级。"""
    found, n = [], [0]

    def sub(m):
        lv, attrs, inner = int(m.group(1)), m.group(2) or '', m.group(3)
        i = re.search(r'\bid="([^"]+)"', attrs)
        if i:
            hid = i.group(1)
        else:
            n[0] += 1
            hid = f'{pre}{n[0]}'
            attrs += f' id="{hid}"'
        t = _txt(inner)
        if t:
            found.append((hid, t, lv))
        return f'<h{lv}{attrs}>{inner}</h{lv}>'
    body = HTAG.sub(sub, body)
    lvs = sorted({lv for _, _, lv in found})
    while len(lvs) > 1 and sum(1 for f in found if f[2] == lvs[0]) == 1:
        lvs.pop(0)
    keep = lvs[:depth]
    out = [(h, t, keep.index(lv)) for h, t, lv in found if lv in keep]
    if len(out) > cap:
        out = [x for x in out if x[2] == 0]
    return body, out


def render(groups, here):
    """here：本页的文件名（不带 .html）。链接等于 here.html 的一项标红；一项都不是时，标组名。"""
    me = f'{here}.html'
    hit = any(it['href'] == me for g in groups for it in g['items'])
    lis = []
    for g in groups:
        if g.get('t'):
            if g.get('href'):
                on = ' class="on" aria-current="page"' if not hit and g['href'] == me else ''
                lis.append(f'<li class="x-g"><a href="{E(g["href"])}"{on}>{E(g["t"])}</a></li>')
            else:
                lis.append(f'<li class="x-g">{E(g["t"])}</li>')
        for it in g['items']:
            on = ' class="on" aria-current="page"' if it['href'] == me else ''
            k = f'<span>{E(it["k"])}</span>' if it.get('k') else ''
            sub = ''
            if it.get('sub') and it['href'] == me:
                sub = '<ol class="x-sub">' + ''.join(
                    f'<li class="d{lv}"><a href="#{E(h)}">{E(t)}</a></li>' for h, t, lv in it['sub']) + '</ol>'
            lis.append(f'<li class="x-i"><a href="{E(it["href"])}"{on}>{k}{E(it["t"])}</a>{sub}</li>')
    return ('<aside class="x-side" id="x-side" aria-label="目录"><div class="x-sh"><b>目录</b>'
            '<button type="button" class="x-hide" aria-controls="x-side">隐藏 ‹</button></div>'
            f'<ol>{"".join(lis)}</ol></aside><button type="button" class="x-show" aria-controls="x-side">目录</button>' + JS)


def add_head(doc):
    """把 HEAD 放进 </head> 前（没有 </head> 的放在 <body> 前）"""
    if '</head>' in doc:
        return doc.replace('</head>', HEAD + '</head>', 1)
    m = re.search(r'<body[^>]*>', doc)
    return doc[:m.start()] + HEAD + doc[m.start():] if m else HEAD + doc


def yw_groups(P, yw, back):
    """拆页讲义的原文页目录：原文各篇（当前一篇带本页小标题）+ 回讲义。
    yw：[(slug, 标题, body, 小标题)]；多篇时第一项是原文目录页；back：[(链接, 小字, 标题)]"""
    many = len(yw) > 1
    pages = yw[1:] if many else yw
    cn = '一二三四五六七八九十'

    def num(j):
        return cn[j - 1] if j <= 10 else ('十' + cn[j - 11] if j < 20 else str(j))
    items = [dict(href=f'{p[0]}.html', k=f'第{num(j)}篇' if many else '', t=p[1], sub=p[3] if len(p) > 3 else [])
             for j, p in enumerate(pages, 1)]
    return [dict(t=f'原文 · {num(len(pages))}篇' if many else '原文', href=f'{yw[0][0]}.html' if many else None, items=items),
            dict(t='讲义', href=None, items=[dict(href=h, k=k, t=t) for h, k, t in back])]
