# 把“现代阅读版”md 转成阅读页：python3 -I md2html.py <md根目录> <输出目录> [只生成这些 slug ...]
# 源文件路径以 @ 开头的，相对本脚本所在目录（如 @补充原文/…，是从 CBETA 取来自己转的）。
# 杂阿含、增一阿含（补充原文/ 里已从 CBETA 转好 101 卷）：用户 12-14 定先只在目录里链 CBETA，等他的整理稿，暂不出阅读页。
import sys, os, re, html
import markdown
from markdown.extensions.toc import slugify_unicode

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = OUT = None
E = html.escape
FONT = '<link href="https://fonts.googleapis.com/css2?family=Noto+Serif+SC:wght@500;600&display=swap" rel="stylesheet">'

# slug, 源文件, 书名, 卷次, 上级(链接, 名称), 五时/部类, 版本, CBETA 编号, 对照页
S = [
 ("hy-shu-001", "华严 现代格式/大方广佛华严经疏 现代格式/大方广佛华严经疏001 现代阅读.md", "大方广佛华严经疏", "卷一", ("../hy.html", "华严目录"), "华严时", "现代阅读", "T1735", None),
 ("hy-chao-001", "华严 现代格式/大方广佛华严经随疏演义钞 现代格式/大方广佛华严经随疏演义钞001 现代格式.md", "大方广佛华严经随疏演义钞", "卷一", ("../hy.html", "华严目录"), "华严时", "现代阅读", "T1736", None),
 ("hy-jinshizi", "华严 现代格式/金师子章 现代阅读.md", "华严经金师子章注", "全一卷", ("../hy.html", "华严目录"), "华严时", "现代阅读", "T1881", None),
 ("hy-wangjin", "华严 现代格式/妄尽还源观 现代阅读.md", "修华严奥旨妄尽还源观", "全一卷", ("../hy.html", "华严目录"), "华严时", "现代阅读", "T1876", None),
 ("hy-fajieguan", "华严 现代格式/华严法界观门 现代阅读.md", "注华严法界观门", "全一卷", ("../hy.html", "华严目录"), "华严时", "现代阅读", "T1884", None),
 ("hy-xinlun-001", "新华严经论 现代格式/新华严经论001 现代格式.md", "新华严经论", "卷一", ("../hy.html", "华严目录"), "华严时", "现代阅读", "T1739", None),
 ("fh-xuanyi-1a", "法华 现代格式/妙法莲华经玄义 现代格式/妙法莲华经玄义卷第一（上） 现代阅读版.md", "妙法莲华经玄义", "卷一上", ("../fh.html", "法华目录"), "法华涅槃时", "现代阅读", "T1716", None),
 ("fh-zhiguan-1a", "法华 现代格式/摩诃止观 现代格式/摩诃止观01 A 现代阅读.md", "摩诃止观", "卷一上", ("../fh.html", "法华目录"), "法华涅槃时", "现代阅读", "T1911", None),
 ("fh-xiaozhiguan", "法华 现代格式/小止观 现代格式/01 小止观 现代阅读版.md", "修习止观坐禅法要", "全一卷", ("../fh.html", "法华目录"), "法华涅槃时", "现代阅读", "T1915", None),
 ("fh-liumiao", "法华 现代格式/六妙法门 现代阅读版.md", "六妙法门", "全一卷", ("../fh.html", "法华目录"), "法华涅槃时", "现代阅读", "T1917", None),
 ("fh-zhiguandayi", "法华 现代格式/止观大意 现代阅读版.md", "止观大意", "全一卷", ("../fh.html", "法华目录"), "法华涅槃时", "现代阅读", "T1914", None),
 ("fh-sijiaoyi-01", "法华 现代格式/四教义 现代格式/四教义01  现代阅读.md", "四教义", "卷一", ("../fh.html", "法华目录"), "法华涅槃时", "现代阅读", "T1929", None),
 ("ah-chang-01", "阿含 现代阅读/长阿含经 现代阅读/长阿含经01 现代阅读.md", "长阿含经", "第一册", ("../ahan.html", "阿含时"), "阿含时", "现代阅读", "T0001", None),
 ("fd-lengqie-001", "楞伽经宗通 现代阅读/楞伽经宗通_卷一_现代阅读版/第001课-问题的开始.md", "楞伽经宗通", "第 001 课", ("../fangdeng.html", "方等时"), "方等时", "现代阅读", None, None),
 ("fd-siyi-01", "思益梵天所问经 现代阅读/思益梵天所问经01 现代阅读.md", "思益梵天所问经", "卷一", ("../fangdeng.html", "方等时"), "方等时", "现代阅读", "T0586", None),
 ("nb-niepan-01", "大般涅槃经 现代格式/大般涅槃经01 现代阅读.md", "大般涅槃经", "卷一", ("../fh.html#niepan", "法华涅槃时"), "法华涅槃时", "现代阅读", "T0374", None),
 ("zm-tanjing", "禅宗祖师 现代格式/祖师语录 现代阅读/六祖大师法宝坛经 现代阅读.md", "六祖大师法宝坛经", "全一卷", ("../zong.html", "禅宗谱系"), "宗门", "现代阅读", "T2008", None),
 ("zm-xinxinming", "禅宗祖师 现代格式/祖师语录 现代阅读/信心铭 现代阅读.md", "信心铭", "全篇", ("../zong.html", "禅宗谱系"), "宗门", "现代阅读", "T2010", None),
 ("zm-zhengdaoge", "永嘉集 现代阅读/01_永嘉证道歌.md", "永嘉证道歌", "全篇", ("../zong.html", "禅宗谱系"), "宗门", "现代阅读", "T2014", None),
 ("zm-mazu", "禅宗祖师 现代格式/祖师语录 现代阅读/马祖道一禅师广录 现代阅读.md", "马祖道一禅师语录", "全一卷", ("../zong.html", "禅宗谱系"), "宗门", "现代阅读", None, ("../a/mazu.html", "看茶边细读讲义")),
]
SLUGS = {s[0] for s in S}

# 原文、白话左右对照页（用户 12-16 定：大智度论原文和白话两栏，每段对齐，白话可以隐藏；序和卷一分开）。对齐见 duizhao.py。
# slug, 原文 md, 白话 md, 书名, 卷次, 上级, 五时/部类, CBETA 编号, 本页收哪些二级标题（原文标题的正则；None＝其余）, 前页, 后页, 是否放白话译注
MODEL = "GPT 6 Astra Max"  # 用户 12-16 说明：现代阅读版的分段、标点和白话译文由它生成，对照页末尾注明
ZD, ZL, ZJ = "大智度论 现代格式/", "中论 现代阅读/", "宗镜录 现代格式/"
LUN_ZG = ("../lun.html#zhongguan", "中观")
DZ = [  # 用户 12-16 定：只做网站上已有的几卷；大智度论从般若时移到“论 · 中观”
 ("br-zhidu-xu", ZD + "大智度论卷1_现代阅读版.md", ZD + "大智度论卷001 现代白话译文.md", "大智度论", "序",
  LUN_ZG, "论 · 中观", "T1509", r"释论序", None, ("br-zhidu-001.html", "卷一"), True),
 ("br-zhidu-001", ZD + "大智度论卷1_现代阅读版.md", ZD + "大智度论卷001 现代白话译文.md", "大智度论", "卷一",
  LUN_ZG, "论 · 中观", "T1509", None, ("br-zhidu-xu.html", "序"), None, False),
 ("lun-zhonglun-01", ZL + "01 观因缘品第一.md", ZL + "01 观因缘品第一  现代白话.md", "中论", "观因缘品第一",
  LUN_ZG, "论 · 中观", "T1564", None, None, None, True),
 ("zm-zongjing-001", ZJ + "宗镜录卷001 现代阅读版.md", ZJ + "宗镜录卷001 现代白话译文.md", "宗镜录", "卷一",
  ("../zong.html", "宗门"), "宗门", "T2016", None, None, None, True),
]
SLUGS |= {d[0] for d in DZ}

LOCAL = re.compile(r'\[([^\]]+)\]\((?:[A-Za-z]:/|file:|/|\.{0,2}/?[^)#]*\.md)[^)]*\)')
def clean(md):
    md = md.lstrip('﻿')
    md = re.sub(r'^\s*---\s*\n.*?\n---\s*\n', '', md, count=1, flags=re.S)  # front matter
    md = re.sub(r'^\s*#\s+[^\n]*\n', '', md, count=1)  # 首个一级标题放进页头
    md = LOCAL.sub(r'\1', md)  # 本机路径、跨文件链接只留文字
    return md

CN = "一二三四五六七八九十"
def drop_nanshi(md):
    """楞严经宗通：删去“对应南怀瑾的白话”整节（近人译述，有版权），二级标题重新编号。
    导读里对南师观点的转述、比较保留。"""
    parts = re.split(r'(?m)^(?=## )', md)
    parts = [p for p in parts if not (p.startswith('## ') and '南怀瑾' in p.split('\n', 1)[0])]
    md = ''.join(parts)
    # 指向已删章节的说明句
    md = re.sub(r'[^。\n]*第二部分[^。\n]*。', '', md)
    md = md.replace('南怀瑾白话、', '').replace('、南怀瑾白话', '')
    md = re.sub(r'南怀瑾白话取自[^；。\n]*[；。]', '', md)
    n = iter(range(len(CN)))
    md = re.sub(r'(?m)^## [一二三四五六七八九十]、', lambda m: '## ' + CN[next(n)] + '、', md)
    return md

CSS = r'''
:root{color-scheme:light;--bg:#FFFEF2;--sand:#F4F3E8;--ink:#333;--head:#252525;--soft:#666;--line:#DCDAD0;
--serif:"Noto Serif SC","Source Han Serif SC","Songti SC","STSong",Georgia,serif;
--sans:-apple-system,BlinkMacSystemFont,"PingFang SC","Hiragino Sans GB","Noto Sans SC","Microsoft YaHei",sans-serif}
*{box-sizing:border-box;min-width:0}
html{background:var(--bg);scroll-padding-top:24px}
body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.85 var(--sans);letter-spacing:.03em;-webkit-font-smoothing:antialiased;-webkit-text-size-adjust:100%;overflow-x:clip}
a{color:var(--head);text-decoration:none;border-bottom:1px solid var(--line)}
a:hover,a:focus-visible{border-bottom-color:var(--head)}
.bar{display:flex;align-items:center;gap:8px 22px;padding:calc(12px + env(safe-area-inset-top,0px)) max(5vw,20px) 12px;border-bottom:1px solid var(--line);font-size:14px;overflow-x:auto}
.bar a{border:0;color:var(--soft);flex:none}
.bar .nm{font-family:var(--serif);font-size:17px;letter-spacing:.14em;color:var(--head);margin-right:auto}
.ph{background:var(--sand);padding:clamp(36px,6vw,72px) max(5vw,20px) clamp(28px,4vw,44px);border-left:0}
.ph .in{max-width:720px;margin:0 auto}
.kick{margin:0 0 14px;font-size:13px;color:#945C26;letter-spacing:.06em}
.kick a{color:#945C26;border-bottom-color:rgba(148,92,38,.3)}
.ph h1{font-family:var(--serif);font-weight:500;color:var(--head);font-size:clamp(28px,4.4vw,40px);line-height:1.3;letter-spacing:.1em;margin:0}
.ph h1 small{display:block;font-size:.5em;letter-spacing:.08em;color:var(--soft);margin-top:10px}
.chips{display:flex;flex-wrap:wrap;gap:8px;margin:22px 0 0}
.chips span,.chips a{font-size:13px;line-height:1.6;border:1px solid var(--head);border-radius:99px;padding:1px 12px;color:var(--head)}
.chips .f{background:var(--head);color:var(--bg)}
.chips .s{border-color:var(--line);color:var(--soft)}
.rd{width:min(720px,100% - 2*max(5vw,20px));margin:0 auto;padding:clamp(28px,5vw,56px) 0 40px}
.rd h2{font-family:var(--serif);font-weight:500;color:var(--head);font-size:23px;line-height:1.5;margin:2.4em 0 .9em;padding-bottom:.45em;border-bottom:1px solid var(--line)}
.rd h2:first-child{margin-top:0}
.rd h3{font-family:var(--serif);font-weight:500;color:var(--head);font-size:19px;margin:2em 0 .7em}
.rd h4,.rd h5,.rd h6{font-family:var(--serif);font-weight:600;color:var(--head);font-size:17px;margin:1.6em 0 .5em}
.rd p{margin:0 0 1.15em;text-align:justify;text-wrap:pretty}
.rd strong{color:var(--head);font-weight:600}
.rd blockquote{margin:1.3em 0;padding:.1em 0 .1em 1.2em;border-left:2px solid var(--c,#b0895c);font-family:var(--serif);color:#3d3a33}
.rd blockquote p{margin:.3em 0;text-align:left}
.rd ul,.rd ol{padding-left:1.5em;margin:0 0 1.2em}
.rd li{margin:.25em 0}
.rd hr{border:0;border-top:1px solid var(--line);margin:2.4em 0}
.tw{overflow-x:auto;margin:1.4em 0;-webkit-overflow-scrolling:touch}
.rd table{border-collapse:collapse;font-size:15px;line-height:1.7;min-width:100%}
.rd th,.rd td{border:1px solid var(--line);padding:8px 12px;vertical-align:top;text-align:left}
.rd th{background:var(--sand);font-weight:600;color:var(--head);white-space:nowrap}
.rd code{font-size:.9em;background:var(--sand);padding:0 .3em}
.footnote{font-size:14px;color:var(--soft);margin-top:3em;border-top:1px solid var(--line)}
.footnote hr{display:none}
.pn{width:min(720px,100% - 2*max(5vw,20px));margin:0 auto;padding:0 0 56px;display:flex;flex-wrap:wrap;gap:12px 28px;font-size:15px}
.ft{background:#252525;color:#bdb9ad;font-size:14px;line-height:1.8;padding:32px max(5vw,20px) calc(32px + env(safe-area-inset-bottom,0px))}
.ft a{color:#FFFEF2;border-bottom-color:#555}
.ft p{max-width:720px;margin:0 auto}
@media(max-width:640px){body{font-size:16px;line-height:1.8}.rd h2{font-size:21px}.rd p{text-align:left}}
'''

def page(slug, src, book, vol, parent, era, ver, cb, pair, color):
    path = os.path.join(HERE, src[1:]) if src.startswith('@') else os.path.join(SRC, src)
    if src.startswith('@') and not os.path.exists(path):  # 仓库里脚本在 工具/，补充原文/ 在上一层
        path = os.path.join(os.path.dirname(HERE), src[1:])
    md = clean(open(path, encoding='utf-8').read())
    if '楞严经宗通' in src: md = drop_nanshi(md)
    body = markdown.markdown(md, extensions=['tables', 'footnotes', 'sane_lists', 'fenced_code',
                                             'toc'], extension_configs={'toc': {'slugify': slugify_unicode}})
    body = re.sub(r'<table>', '<div class="tw"><table>', body).replace('</table>', '</table></div>')
    vchip = ('<span class="f">AI 白话译文 · 仅供参考</span>' if ver == '白话'
             else '<span class="f">CBETA 原文</span><span>转简体 · 标点照 CBETA</span>' if ver == 'CBETA'
             else '<span class="f">现代阅读版</span><span>原文 · 加标点分段</span>')
    cbs = f'<a href="https://cbetaonline.dila.edu.tw/zh/{cb}_001" rel="noopener">CBETA {cb} 原文 ↗</a>' if cb else ''
    pr = f'<a href="{E(pair[0])}">{E(pair[1])} →</a>' if pair else ''
    note = ('白话译文由 AI 依原文译出，只帮助读懂，不能代替原文。'
            if ver == '白话' else '正文据 CBETA 电子版转为简体，分段、标点和经号沿用 CBETA，不改底本用字；未逐字校读。'
            if ver == 'CBETA' else '正文是 CBETA 原文，只改为简体、重排段落、加现代标点和小标题，不改底本用字；排版由 AI 整理，未逐字校读。')
    title = f'{book} · {vol}'
    return f'''<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)} · 茶边读经</title>
<meta name="claude:search" content="{E(title)}（{E(ver)}）。茶边读经网站的经典阅读页，米白底、衬线标题的长文排版。">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>{FONT}
<style>{CSS}</style></head>
<body style="--c:{color}">
<nav class="bar"><a class="nm" href="../index.html">茶边读经</a><a href="{E(parent[0])}">{E(parent[1])}</a><a href="../index.html#map">目录地图</a></nav>
<header class="ph"><div class="in">
<p class="kick">{E(era) + " · " if era != parent[1] else ""}<a href="{E(parent[0])}">{E(parent[1])}</a></p>
<h1>{E(book)}<small>{E(vol)}</small></h1>
<div class="chips">{vchip}<span class="s">AI 整理 · 未逐字校</span>{cbs}{pr}</div>
</div></header>
<main class="rd">
{body}
</main>
<div class="pn"><a href="{E(parent[0])}">← 回到{E(parent[1])}</a>{pr}</div>
<footer class="ft"><p>{E(note)} 引文以 CBETA 为准。茶边读经（暂名）· 个人读书笔记，不是讲经说法。</p></footer>
</body></html>'''

DZ_CSS = r'''
.dzbar{position:sticky;top:0;z-index:5;background:rgba(255,254,242,.95);-webkit-backdrop-filter:blur(6px);backdrop-filter:blur(6px);border-bottom:1px solid var(--line)}
.dzbar .in,.dz{width:min(1160px,100% - 2*max(5vw,20px));margin:0 auto}
.dzbar .in{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:0 48px;align-items:center;padding:9px 0;font-size:13px;line-height:1.6;color:var(--soft);letter-spacing:.08em}
.dzbar .lb{display:flex;align-items:center;justify-content:space-between;gap:12px;padding-left:24px}
.dzbar .lb small{font-size:12px;color:#8a867b;letter-spacing:.04em}
.dzbar button{flex:none;font:inherit;font-size:13px;letter-spacing:.06em;color:var(--head);background:var(--bg);border:1px solid var(--head);border-radius:99px;padding:2px 14px;cursor:pointer}
.dzbar button:hover,.dzbar button:focus-visible{background:var(--head);color:var(--bg)}
.dz{padding:clamp(24px,4vw,44px) 0 40px}
.dz .note{font-size:13.5px;line-height:1.8;color:var(--soft);margin:0 0 2.4em;padding:12px 16px;background:var(--sand)}
.dz .note p{margin:0}
.dz .r{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:0 48px}
.dz .y{font-family:var(--serif);font-size:17.5px;line-height:1.95;color:#2b2925}
.dz .b{font-size:15.5px;line-height:1.85;color:#57534a;border-left:1px solid var(--line);padding-left:24px}
.dz .y p,.dz .b p{margin:0 0 1.1em}
.dz .r{padding-bottom:1.1em}
.dz .y>:first-child,.dz .b>:first-child{margin-top:0}
.dz .y>:last-child,.dz .b>:last-child{margin-bottom:0}
.dz .y blockquote{font-size:17px}
.dz .b blockquote{font-family:var(--sans);font-size:15px;color:#57534a;border-left-color:var(--line)}
.dz .b strong{color:#3d3a33}
.dz .rh{padding-bottom:0}
.dz .rh h2,.dz .rh h3,.dz .rh h4{line-height:1.5}
.dz .rh h2{font-size:23px;margin:40px 0 18px!important}
.dz .rh h3{font-size:19px;margin:30px 0 14px!important}
.dz .rh h4{font-size:17px;margin:22px 0 10px!important}
.dz .rh .b h2,.dz .rh .b h3,.dz .rh .b h4{color:#57534a}
.dz .rh.first h2{margin-top:0!important}
.dz .fn .b{font-size:14px;color:var(--soft);padding-top:1.4em}
.dz .fn h4{margin-top:0}
.dzbar .in.solo,.dz.solo{width:min(720px,100% - 2*max(5vw,20px))}
.dz.solo .r,.dzbar .in.solo{grid-template-columns:minmax(0,1fr)}
.dz.solo .b,.dzbar .in.solo .ly{display:none}
.dzbar .in.solo .lb{padding-left:0}
.dz.solo .fn{display:none}
@media(max-width:760px){
.dzbar .in{grid-template-columns:minmax(0,1fr)}.dzbar .ly{display:none}.dzbar .lb{padding-left:0}
.dz .r{grid-template-columns:minmax(0,1fr)}
.dz .y{font-size:17px}
.dz .b{font-size:15px;border-left:2px solid var(--line);padding-left:14px;margin:.2em 0 .4em}
.dz .b blockquote{border-left:0;padding-left:0}
.dz .r{padding-bottom:1.6em}
.dz .rh .b{display:none}
.dz .fn .b{display:block}
}
'''

DZ_JS = r'''<script>
(function(){var d=document.getElementById('dz'),t=document.getElementById('dzt'),bar=document.querySelector('.dzbar .in');
if(!d||!t)return;t.hidden=false;
function set(h,keep){var a=null,o=0;if(keep){var bh=bar.getBoundingClientRect().bottom,rs=d.querySelectorAll('.r');
for(var i=0;i<rs.length;i++){var r=rs[i].getBoundingClientRect();if(r.bottom>bh+8){a=rs[i];o=r.top;break}}}
d.classList.toggle('solo',h);bar.classList.toggle('solo',h);t.setAttribute('aria-pressed',h?'true':'false');t.textContent=h?'显示白话':'隐藏白话';
if(a)window.scrollBy(0,a.getBoundingClientRect().top-o);try{localStorage.setItem('dz-solo',h?'1':'0')}catch(e){}}
var h=false;try{h=localStorage.getItem('dz-solo')==='1'}catch(e){}set(h,false);
t.addEventListener('click',function(){set(!d.classList.contains('solo'),true)})})();
</script>'''


def _md(blocks):
    return markdown.markdown('\n\n'.join(b[2] for b in blocks), extensions=['tables', 'sane_lists'])


def dz_page(slug, src_y, src_b, book, vol, parent, era, cb, pick, prev, nxt, notes, color):
    if HERE not in sys.path:
        sys.path.insert(0, HERE)
    import duizhao
    ya = clean(open(os.path.join(SRC, src_y), encoding='utf-8').read())
    yb = clean(open(os.path.join(SRC, src_b), encoding='utf-8').read())
    rows, pre, extra = duizhao.pair(ya, yb)
    bad = duizhao.check(rows)
    if bad:
        print(f'  {slug}: 可疑的对齐 {len(bad)} 处', bad[:5])
    # 按二级标题切块，挑本页要的
    chunks, cur = [], None
    for r in rows:
        if r[0] == 'h' and (r[1] or r[2])[1] == 2:
            cur = [(r[1] or r[2])[2], []]
            chunks.append(cur)
        elif cur is None:
            cur = ['', []]
            chunks.append(cur)
        cur[1].append(r)
    if pick:
        mine = [c for c in chunks if re.search(pick, c[0])]
    else:
        others = [d[8] for d in DZ if d[1] == src_y and d[8]]
        mine = [c for c in chunks if not any(re.search(p, c[0]) for p in others)]
    out, ids = [], set()
    for _, rs in mine:
        for r in rs:
            if r[0] == 'h':  # 两边用原文的层级；一边没有就空着
                lv = min(4, (r[1] or r[2])[1])
                hid = ''
                if r[1]:  # 原文的小标题带锚点，原文稿自带的目录（#一-立心为宗 这类）才跳得过去
                    k = slugify_unicode(r[1][2], '-')
                    while k in ids:
                        k += '_'
                    ids.add(k)
                    hid = f' id="{E(k)}"'
                ty = f'<h{lv}{hid}>{E(r[1][2])}</h{lv}>' if r[1] else ''
                tb = f'<h{lv}>{E(r[2][2])}</h{lv}>' if r[2] else ''
                out.append(f'<div class="r rh{" first" if not out else ""}"><div class="y">{ty}</div><div class="b">{tb}</div></div>')
            else:
                out.append(f'<div class="r"><div class="y">{_md(r[1])}</div><div class="b">{_md(r[2])}</div></div>')
    note = ''
    if pre:
        t = ''
        for b in pre:
            x = re.sub(r'^>\s*', '', b[2].strip()).strip()
            t += ('' if not t or t.endswith('。') else ' · ') + x
        note = f'<div class="note"><p>{E(t)}</p></div>'
    fn = ''
    if notes and extra:
        bl = [b for h, bs in extra for b in bs]
        for k, b in enumerate(bl):  # 译注里提到本机文件名的，改成泛称
            bl[k] = (b[0], b[1], re.sub(r'依据[^《，。]{0,12}《[^》]*(?:\.md|现代阅读版)[^》]*》', '依据“现代阅读版”原文', b[2]))
        fn = (f'<div class="r fn"><div class="y"></div><div class="b"><h4>{E(extra[0][0][2])}</h4>{_md(bl)}</div></div>')
    title = f'{book} · {vol}'
    cbs = f'<a href="https://cbetaonline.dila.edu.tw/zh/{cb}_001" rel="noopener">CBETA {cb} 原文 ↗</a>' if cb else ''
    pv = f'<a href="{E(prev[0])}">← {E(prev[1])}</a>' if prev else ''
    nx = f'<a href="{E(nxt[0])}">{E(nxt[1])} →</a>' if nxt else ''
    return f'''<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)} · 原文白话对照 · 茶边读经</title>
<meta name="claude:search" content="{E(title)}（原文、白话左右对照）。茶边读经网站的经典阅读页，左栏原文、右栏 AI 白话译文，逐段对齐，白话可隐藏。">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>{FONT}
<style>{CSS}{DZ_CSS}</style></head>
<body style="--c:{color}">
<nav class="bar"><a class="nm" href="../index.html">茶边读经</a><a href="{E(parent[0])}">{E(parent[1])}</a><a href="../index.html#map">目录地图</a></nav>
<header class="ph"><div class="in">
<p class="kick">{E(era) + " · " if era != parent[1] else ""}<a href="{E(parent[0])}">{E(parent[1])}</a></p>
<h1>{E(book)}<small>{E(vol)}</small></h1>
<div class="chips"><span class="f">原文 · 白话对照</span><span>原文：现代阅读版</span><span>白话：AI 译文 · 仅供参考</span><span class="s">{E(MODEL)} 生成 · 未逐字校</span>{cbs}{pv}{nx}</div>
</div></header>
<div class="dzbar"><div class="in"><span class="ly">原文</span><span class="lb"><span>白话译文 <small>AI 所译，只帮助读懂</small></span><button type="button" id="dzt" aria-pressed="false" hidden>隐藏白话</button></span></div></div>
<main class="rd dz" id="dz">
{note}
{chr(10).join(out)}
{fn}
</main>
<div class="pn"><a href="{E(parent[0])}">← 回到{E(parent[1])}</a>{pv}{nx}</div>
<footer class="ft"><p>原文是 CBETA 原文，只改为简体，不改底本用字。分段、标点和白话译文由 {E(MODEL)} 生成，白话只帮助读懂，不能代替原文；两栏由程序逐段对齐，未逐字校读。引文以 CBETA 为准。茶边读经（暂名）· 个人读书笔记，不是讲经说法。</p></footer>
{DZ_JS}
</body></html>'''


COL = {"华严时": "#b08a3e", "阿含时": "#66733f", "方等时": "#2a6d6f", "般若时": "#6f7474", "法华涅槃时": "#9a3f2e", "宗门": "#b0562f", "论 · 中观": "#a8692f"}
if __name__ == '__main__':
    SRC, OUT, ONLY = sys.argv[1], sys.argv[2], set(sys.argv[3:])
    os.makedirs(os.path.join(OUT, 'r'), exist_ok=True)
    n = 0
    for s in S:
        if ONLY and s[0] not in ONLY:
            continue
        open(os.path.join(OUT, 'r', s[0] + '.html'), 'w', encoding='utf-8').write(page(*s, COL[s[5]]))
        n += 1
    for d in DZ:
        if ONLY and d[0] not in ONLY:
            continue
        open(os.path.join(OUT, 'r', d[0] + '.html'), 'w', encoding='utf-8').write(dz_page(*d, COL[d[6]]))
        n += 1
    print(n, 'pages')
