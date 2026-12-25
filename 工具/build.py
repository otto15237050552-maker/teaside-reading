# 讲义页：给“2612 claude出品”里的讲义套上网站顶栏和页脚，按 pairs.py 在文末附上 foss“现代阅读版”里对应的原文；
# 再给每套书（中论、解深密、圆觉、楞严、金刚、瑜伽、参同契）出一个目录页。
# 用法：python3 -I build.py <讲义根> <foss根> <输出目录>
# 讲义原样保留，只改：<title>、顶栏、页脚、文末附录；讲义之间的链接改成网站内的新地址，
# 指向 claude.ai 的链接换成站内对应讲义，找不到对应的、以及指向本机 .md 的链接只留文字（落在本页附录里的改成跳到附录）。
import html
import os
import re
import sys
from urllib.parse import unquote

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import markdown
from markdown.extensions.toc import slugify_unicode
from pairs import pair, cn2int
from md2html import clean, drop_nanshi, CSS as RCSS
import split as SP
import split_cha as SPC
import split_gen as SPG
import split_zy as SPZ
import side as SD
import zhiyue_ren as ZR
import juan as JU
from media import externalize

# 拆成多页的讲义：总入口（简介）、讲义首页（地图）、每讲一页、原文目录和原文各篇。用户 12-15 定，先做永嘉集（split.py）；
# 12-16 定现有的宗门讲义都这样拆，先做茶边细读十份（split_cha.py）；南师讲法专题先不动
# 版式各异的传心法要带读、宛陵录、顿悟要门、佛法要领另有适配（split_gen.py）；传心法要喝茶细读、功勋五位本来就轻，不拆
SPLIT = {'yongjia', 'linji', 'erzu', 'yunmen', 'daoxin', 'shaoshi', 'caoshan', 'zuishang', 'dongshan', 'baizhang', 'mazu',
         'chuanxin', 'wanling', 'dunwu', 'fofa', *SPZ.SLUGS}  # 指月录茶边细读五册（12-25）另有适配 split_zy.py
# 样站（Claude artifact）一个版本最多 512 个文件，全拆放不下。用户 12-16 定：仍一讲一页，样站先拆最重的几份，
# 下面这些暂时整本一页（带原文附录）；正式网站（make.py 不带 --sample）全拆
SAMPLE_WHOLE = {'baizhang', 'zuishang', 'daoxin', 'chuanxin', 'wanling', 'dunwu', 'erzu', 'mazu'} if '--sample' in sys.argv else set()
SPLIT -= SAMPLE_WHOLE
# 没拆页的宗门讲义也换成左侧目录（用户 12-17 定，照永嘉集）：toc 原稿的目录（藏掉），grp 规划图里的分组标题，
# hide 藏原目录、正文回到居中的样式，num 目录项『一 · 某某』补成『第一讲』
SIDE1 = {
    'chuanxin-cha': dict(toc=r'<nav class="toc" aria-label="目录">', num='讲',
                         hide='.wrap>.toc{display:none!important}@media(min-width:1000px){.wrap{grid-template-columns:minmax(0,740px)!important}}'),
    'gongxun': dict(toc=r'<nav class="toc" aria-label="章节">', hide='nav.toc>a{display:none!important}'),
    'fofa': dict(toc=r'<nav class="dh"[^>]*>', grp=r'<div class="dy">\s*<h3>', hide='nav.dh{display:none!important}'),
}
OWN_YW = {'yongjia', *SPZ.SLUGS}  # 讲义里自带全书原文，不另配 foss 原文
SPLIT_MAP = {}  # slug → 锚点表，别的讲义链到 yongjia.html#l05 这类地方时改到对应分页

E = html.escape

GROUP_A = {"华严时": "hy.html", "阿含时": "ahan.html", "方等时": "fangdeng.html", "般若时": "bore.html", "法华涅槃时": "fh.html",
           "论 · 中观": "lun.html#zhongguan", "论 · 唯识": "lun.html#weishi", "宗门": "zong.html", "丹道": "pang.html#dandao"}
COLOR = {"华严时": "#b08a3e", "阿含时": "#66733f", "方等时": "#2a6d6f", "般若时": "#6f7474", "法华涅槃时": "#9a3f2e",
         "论 · 中观": "#a8692f", "论 · 唯识": "#4a5f73", "宗门": "#b0562f", "丹道": "#8a6744"}

# 套：键, 讲义文件夹里的关键词, 书名, 所属, 一句话
SETS = {
    "zhonglun": ("中论", "中论", "论 · 中观", "龙树造、青目释、鸠摩罗什译。四卷讲义，每卷文末附本卷各品原文。"),
    "jieshenmi": ("解深密经", "解深密经", "方等时", "玄奘译。五卷讲义，每卷文末附本卷原文分段。"),
    "yuanjue": ("圆觉经直解", "圆觉经直解", "方等时", "憨山德清《圆觉经直解》精读十六讲，另有通读卡、导读标准、累积表、说法稿和阅读底本。原文见阅读底本。"),
    "lengyan": ("楞严经宗通", "楞严经宗通", "方等时", "曾凤仪《楞严经宗通》精选十七段精读，每段文末附所讲各课的经文和《宗通》原文。"),
    "jingang": ("金刚经宗通", "金刚经宗通", "般若时", "曾凤仪《金刚经宗通》精读二十五讲，每讲文末附所讲各篇原文。"),
    "yuqie": ("瑜伽师地论", "瑜伽师地论", "论 · 唯识", "卷一至卷五、卷三十五、卷三十六的讲义，每卷文末附本卷原文。"),
    "zongjing": ("宗镜录", "宗镜录", "宗门", "永明延寿集，一百卷。每卷一份讲义，照原文次序一段不跳：先贴原文，再给白话，再一句一句讲。"),
    "dazhidu": ("大智度论", "大智度论", "论 · 中观", "龙树造、鸠摩罗什译，一百卷。已有卷一至卷五十和卷一百的讲义，照原文次序一段不跳：先贴原文，再给白话，再一句一句讲。"),
    "cantongqi": ("参同契阐幽", "参同契阐幽", "丹道", "朱元育《参同契阐幽》精读：第零讲象数工具箱，第一至二十三讲逐章读，每讲文末附所讲章节的经文和阐幽。"),
}
# 一卷一份讲义、站上又已有原文白话对照页的套（12-25 上站）：对照页和讲义按卷互相链。全站同一部原文只留一份，讲义不另附原文。
#   讲义都是各自设计的长页，图和字体嵌在页面里，生成时拆成单独文件（media.py）；页面自带的配色、日夜切换照原样保留（KEEP）
DZ_OF = {'zongjing': 'zm-zongjing-{:03d}', 'dazhidu': 'br-zhidu-{:03d}'}
KEEP = set(DZ_OF)
# 个别页面自带的顶栏固定在最上面，会盖住站内顶栏，改成往下滚了才贴顶
TWEAK = {'dazhidu-043': '<style>body>.gong{position:sticky;margin-bottom:-52px}</style>'}
# 暂不上站的套（讲义照样配对，但不生成页面）。cantongqi：用户 12-15 定，内容仍要商榷，目录地图里只留条目
HOLD = {'cantongqi'}

BOOKLV = [("通读卡", "card"), ("导读标准", "std"), ("导读目录", "toc"), ("累积总表", "table"), ("累积表", "table"),
          ("说法稿", "talk"), ("阅读底本", "text")]

# 单篇：文件名 → (slug, 标题, 所属)
SINGLE = {
    "《成唯识论证义》卷一讲义.html": ("weishi-1", "成唯识论证义 · 卷一讲义", "论 · 唯识"),
    "僧肇 宝藏论茶边细读.html": ("baozang", "宝藏论 · 茶边细读", "论 · 中观"),
    "僧肇 肇论茶边细读.html": ("zhaolun", "肇论 · 茶边细读", "论 · 中观"),
    "僧肇 金刚经注茶边细读.html": ("jingangzhu", "僧肇金刚经注 · 茶边细读", "般若时"),
    "南师讲楞严_读书笔记_全本.html": ("nanshi-lengyan", "南师讲楞严 · 读书笔记", "方等时"),
    "参同契_南怀瑾讲法_白话专题.html": ("nanshi-cantongqi", "石头参同契 · 南师讲法专题", "宗门"),
    "石头希迁_南怀瑾讲法_白话专题.html": ("nanshi-shitou", "石头希迁 · 南师讲法专题", "宗门"),
    "般若正观_南师讲心经读书笔记_全本.html": ("xinjing", "般若正观 · 南师讲《心经》读书笔记", "般若时"),
    "三际托空_南怀瑾讲法_白话专题.html": ("nanshi-sanji", "三际托空 · 南师讲法专题", "宗门"),
    "临济公案与开示_南怀瑾讲法_白话专题.html": ("nanshi-linji", "临济公案与开示 · 南师讲法专题", "宗门"),
    "临济录茶边细读.html": ("linji", "临济录 · 茶边细读", "宗门"),
    "二祖慧可茶边细读.html": ("erzu", "二祖慧可 · 茶边细读", "宗门"),
    "云门文偃茶边细读.html": ("yunmen", "云门文偃 · 茶边细读", "宗门"),
    "传心法要带读讲义.html": ("chuanxin", "传心法要 · 带读讲义", "宗门"),
    "传心法要！！！.html": ("chuanxin-cha", "传心法要 · 喝茶细读", "宗门"),
    "佛法要领 茶话研读.html": ("fofa", "佛法要领 · 茶话研读", "宗门"),
    "入道安心要方便法门 茶边细读.html": ("daoxin", "入道安心要方便法门 · 茶边细读", "宗门"),
    "功勋五位.html": ("gongxun", "功勋五位颂 · 细读", "宗门"),
    "十二因缘_南怀瑾讲法_白话专题.html": ("nanshi-12yinyuan", "十二因缘 · 南师讲法专题", "宗门"),
    "坦然而住_南怀瑾讲法_白话专题.html": ("nanshi-tanran", "坦然而住 · 南师讲法专题", "宗门"),
    "夹山目前无法_南怀瑾讲法_白话专题.html": ("nanshi-jiashan", "夹山目前无法 · 南师讲法专题", "宗门"),
    "宛陵录带读.html": ("wanling", "宛陵录 · 带读", "宗门"),
    "少室六门茶边细读.html": ("shaoshi", "少室六门 · 茶边细读", "宗门"),
    "无上密法与呸字法门_南怀瑾讲法_白话专题.html": ("nanshi-pei", "无上密法与呸字法门 · 南师讲法专题", "宗门"),
    "曹山本寂茶边细读.html": ("caoshan", "曹山本寂 · 茶边细读", "宗门"),
    "最上乘论茶边细读.html": ("zuishang", "最上乘论 · 茶边细读", "宗门"),
    "永嘉集 · 茶桌边的五十七讲.html": ("yongjia", "永嘉集 · 茶桌边的五十七讲", "宗门"),
    "洞山良价茶边细读.html": ("dongshan", "洞山良价 · 茶边细读", "宗门"),
    "百丈怀海-茶边细读-全十二回.html": ("baizhang", "百丈怀海 · 茶边细读", "宗门"),
    "顿悟要门带读.html": ("dunwu", "顿悟要门 · 带读", "宗门"),
    "马祖语录_茶边细读_全八回.html": ("mazu", "马祖语录 · 茶边细读", "宗门"),
    **{f"指月录茶边细读 · {v[0]}.html": (p, f"指月录{v[0]} · 茶边细读", "宗门") for p, v in zip(SPZ.SLUGS, SPZ.VOLS)},
}

# 讲义里指向 claude.ai 的链接 → 站内讲义
ART = {"8ETAAhw3Q8LEH8zXEgJVQB": "dongshan", "8BGZyUpw2pejXzbhfBWnta": "linji", "WqiZmwZUDpaE4HskcGz3ee": "zhaolun",
       "KxoF17GZzUPaMig2yrbTPH": "caoshan", "8jquhQnf9aKWd7KS6RsGcq": "dunwu", "Btu23dMuPxfoepR35s24E6": "wanling",
       "6FXdkkGXeqVXC57GLhGK7R": "yunmen", "AbSXNrMhkyPmUNoE4HGwCv": "zhonglun-1", "Lyy9tXmtAXoZz5Mvxsskfu": "chuanxin",
       "DGEBDbCPmHGJSwZD58ATBX": "shaoshi", "94dLn3E92MURbU6BXsmukq": "zhonglun-2", "7RcYUosa1MbJTSLekULW19": "yongjia",
       "5775dBcDpmspN92XR6GXcY": "jieshenmi-1", "1AhonKCtnHfZVToUDjD9cU": "erzu", "GTKkgMzHhKrMC6eD8tfCdL": "zuishang",
       "XydF13RpDQjRZ8FVvMqr77": "zhonglun-3", "VmP8pWJpxba9ZnZ2oqg9UZ": "daoxin", "KrMNzVxPcHbBtYH37BAEe1": "jieshenmi-2",
       "CeJtKx7pmtFrjBFMzoM5M1": "jieshenmi-3", "VkL626TFmRVv27TfV2LtN3": "jingangzhu", "ECDzoFLcSY4GyhsdpzHh7e": "jieshenmi-4",
       "ArzooFWDiEii1mNHQLDisz": "yuqie-5", "6bEsQTnrZdYQKMWNHRh9NR": "baozang", "71KZmAnypaB9d4dP833WTw": "yuqie-3",
       "MawsVh4BD5hVVWGNGJgzQH": "zhiyue-juan1", "8HEpd3pJVtVeyoTtCACRd5": "zhiyue-juan2", "BXJgT8gJLYKqxnXQr7jKvA": "zhiyue-juan3",
       "Up193e5VTVgRwFoL6MJPsi": "zhiyue-juan4", "DZegQBeKTYvw4MenY154bf": "zhiyue-juan5"}

HAN = re.compile(r'[㐀-䶿一-鿿豈-﫿，。、；：？！“”‘’（）《》〈〉「」『』…—·]')


def meta(rel):
    """→ (slug, 套键或 None, 标题, 所属, 排序键)"""
    name = os.path.basename(rel)
    stem = name[:-5]
    if name in SINGLE:
        slug, t, g = SINGLE[name]
        return slug, None, t, g, (0,)
    top = rel.split(os.sep)[0]
    for k, (book, key, g, _) in SETS.items():
        if key in top:
            break
    else:
        raise SystemExit(f"不认识的讲义：{rel}")
    for kw, suf in BOOKLV:
        if kw in name:
            tail = stem.split('_', 1)[1] if '_' in stem else stem
            return f"{k}-{suf}", k, tail.replace('_', ' · '), g, (0, BOOKLV.index((kw, suf)))
    if k in ("zhonglun", "jieshenmi"):
        n = cn2int(re.search(r'卷([一二三四五])', name).group(1))
        return f"{k}-{n}", k, f"卷{'一二三四五'[n-1]}讲义", g, (1, n)
    if k == "yuqie":
        if '茶桌' in name:
            return "yuqie-35b", k, "卷三十五 · 茶桌研读课", g, (1, 35, 1)
        cn = re.search(r'卷([一二三四五六七八九十]+)', name).group(1)
        n = cn2int(cn)
        return f"yuqie-{n}", k, f"卷{cn}{'研读讲义' if '研读' in name else '讲义'}", g, (1, n, 0)
    if k in DZ_OF:  # 宗镜录卷001 茶边细读 / 宗镜录卷088讲读·画在天上的台阶（全二十四讲） / 大智度论卷一百讲读·灯递到你手里…
        d = re.search(r'卷(\d+|一百)', name).group(1)
        n = 100 if d == '一百' else int(d)
        kind = next((x for x in ('讲读', '逐段细读') if x in name), '茶边细读')
        t = re.search(r'讲读·([^（(]+)|-(灯灯相续)', stem)
        t = next((x for x in t.groups() if x), '') if t else ''
        return f"{k}-{n:03d}", k, f"卷{'一百' if n == 100 else cnum(n)} · {t or kind}", g, (1, n)
    if k == "lengyan":
        n = int(re.search(r'第(\d+)段', name).group(1))
        return f"lengyan-{n:02d}", k, f"第 {n} 段精读", g, (1, n)
    m = re.search(r'第(\d+)讲_(.+)$', stem)
    n = int(m.group(1))
    return f"{k}-{n:02d}", k, f"第 {n} 讲 · {m.group(2)}", g, (1, n)


def _txt(x):
    x = re.sub(r'<(style|script)[^>]*>.*?</\1>', '', x, flags=re.S | re.I)
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', x))).strip()


def subtitle(s, k, lesson, n=0):
    """套目录页每讲下面的一行小字：从讲义的 h1 和 h1 下面一行里取本讲讲什么。"""
    if k in DZ_OF:
        return JU.about(s, k, n)
    m = re.search(r'<h1[^>]*>(.*?)</h1>(.{0,4000})', s, re.S | re.I)
    if not m or not lesson:
        return ''
    h1 = _txt(m.group(1))
    p = re.search(r'<(p|div)[^>]*>(.*?)</\1>', m.group(2), re.S | re.I)
    nxt = _txt(p.group(2)) if p else ''
    if k == 'lengyan':
        seg = [x.strip() for x in nxt.split('·')]
        return seg[1] if len(seg) > 1 and '讲：' not in seg[1] else ''
    if k in ('zhonglun', 'jieshenmi', 'yuqie'):
        return nxt.split('｜', 1)[1].strip() if '｜' in nxt else (nxt if len(nxt) < 60 else '')
    t = re.search(r'第 ?\d+ ?讲\s*(.+)$', h1)
    return t.group(1) if t else ''


# ---------- 链接 ----------
A_RE = re.compile(r'<a\b([^>]*?)\bhref\s*=\s*(["\'])(.*?)\2([^>]*)>(.*?)</a\s*>', re.S | re.I)


def target(slug, frag):
    if slug in SPLIT_MAP and frag in SPLIT_MAP[slug]:
        return SP.href_for(SPLIT_MAP[slug], frag, None)
    return f'{slug}.html' + ('#' + frag if frag else '')


def relink(s, rel, slugs, apx_ids, stat):
    here = os.path.dirname(rel)

    def plain(inner):
        return f'<span class="x-dl">{inner}</span>'

    def sub(m):
        pre, q, href, post, inner = m.groups()
        h = html.unescape(href)
        if h.startswith('https://claude.ai/'):
            m2 = re.search(r'/artifact/([A-Za-z0-9]+)', h)
            if m2 and m2.group(1) in ART:
                stat['art'] += 1
                frag = h.split('#', 1)[1] if '#' in h else ''
                return f'<a{pre}href="{target(ART[m2.group(1)], frag)}"{post}>{inner}</a>'
            stat['art_drop'] += 1
            return plain(inner)
        if re.match(r'[a-z]+:|#|//', h, re.I):
            return m.group(0)
        path, _, frag = h.partition('#')
        path = unquote(path)
        if path.endswith('.html'):
            tgt = os.path.normpath(os.path.join(here, path))
            if tgt in slugs:
                stat['html'] += 1
                return f'<a{pre}href="{target(slugs[tgt], frag)}"{post}>{inner}</a>'
            stat['html_drop'] += 1
            return plain(inner)
        if '.md' in path:
            b = os.path.basename(path)
            if b in apx_ids:
                stat['md_apx'] += 1
                return f'<a{pre}href="#{apx_ids[b]}"{post}>{inner}</a>'
            stat['md_drop'] += 1
            return plain(inner)
        stat['other'] += 1
        return m.group(0)

    return A_RE.sub(sub, s)


# ---------- 附录 ----------
CNS = "一二三四五六七八九十"


def h1_of(md):
    m = re.search(r'(?m)^#\s+(.+?)\s*$', md)
    return m.group(1) if m else None


def cantongqi_part(md, sec):
    if sec.startswith('序'):
        a = md.index('## 参同契阐幽序')
        b = md.index('\n## 上篇（上卷）')
        return md[a:b], '参同契阐幽序 · 总说'
    nums = [int(x) for x in re.findall(r'\d+', sec)]
    lo, hi = nums[0], nums[-1]
    out, names = [], []
    for b in re.split(r'(?m)^(?=#{2,3} )', md):
        m = re.match(r'### (\S+?章第([一二三四五六七八九十]+))\s*\n', b)
        if m and lo <= cn2int(m.group(2)) <= hi:
            out.append(b)
            names.append(m.group(1))
    return ''.join(out), '参同契阐幽 · ' + '、'.join(names)


def heading_part(md, sec):
    m = re.search(r'(?m)^## ' + re.escape(sec) + r'\s*$', md)
    rest = md[m.start():]
    n = re.search(r'(?m)^## ', rest[3:])
    return rest[:n.start() + 3] if n else rest


KW = re.compile(r'白话|导读|南怀瑾')


def clause_filter(p):
    """开头说明里提到白话、导读、南师白话的分句去掉。"""
    out = []
    for ln in p.split('\n'):
        if not KW.search(ln):
            out.append(ln)
            continue
        m = re.match(r'(\s*(?:>\s*|[-*]\s+|\d+\.\s+)?)(.*)$', ln)
        pre, body = m.group(1), m.group(2)
        body = ''.join(c for c in re.findall(r'[^。；]*[。；]?', body) if c and not KW.search(c))
        body = re.sub(r'；$', '。', body)
        if body.strip():
            out.append(pre + body)
    return '\n'.join(out)


BH_BLOCK = re.compile(r'(?m)^\*\*白话[^*\n]*\*\*[ \t]*\n.*?(?=^#{2,3} |^\*\*原文\*\*|\Z)', re.S)


def yuanwen_only(md):
    """原稿是“原文 + 白话 + 导读”结构的，只留原文：删白话译文、导读和南怀瑾白话整节，混排节里删白话段，二级标题重新编号。"""
    parts = re.split(r'(?m)^(?=## )', md)
    hs = [p.split('\n', 1)[0] for p in parts if p.startswith('## ')]
    if not any(KW.search(h) for h in hs):
        return md, False
    out = []
    for p in parts:
        if not p.startswith('## '):
            out.append(clause_filter(p))
            continue
        h = p.split('\n', 1)[0]
        if '南怀瑾' in h or (KW.search(h) and '原文' not in h):
            continue
        if '白话' in h:
            p = BH_BLOCK.sub('', p)
            p = re.sub(r'(?m)^\*\*原文\*\*[ \t]*\n', '', p)
        first, _, rest = p.partition('\n')
        first = re.sub(r'(与|及)?(对应)?白话(翻译|译文)?', '', first)
        out.append(first + '\n' + clause_filter(rest))  # 节内“先列原文，再列白话”之类的说明句也去掉
    md = ''.join(out)
    n = iter(range(len(CNS)))
    md = re.sub(r'(?m)^## [一二三四五六七八九十]、', lambda m: '## ' + CNS[next(n)] + '、', md)
    return md, True


# 只由链接组成的导航行（总目录 · 本卷目录 · 上一课 · 下一课）
NAV = re.compile(r'(?m)^[ \t>]*(?:\[[^\]\n]*\]\([^)\n]*\)[ \t]*[·|｜/、]?[ \t]*){2,}$\n?')


def piece_md(item, F):
    """foss 现代阅读稿 → (标题, 只留原文的 md, 是否删过白话/导读)"""
    src = open(os.path.join(F, item['f']), encoding='utf-8').read().lstrip('\ufeff')
    title = h1_of(src) or os.path.splitext(os.path.basename(item['f']))[0]
    title = re.sub(r'\s*现代(阅读|格式)版?$', '', title)
    sec = item.get('sec')
    if sec and item['f'].startswith('道家'):
        md, title = cantongqi_part(src, sec)
    elif sec:
        md = heading_part(src, sec)
        title = f'{title} · {sec}'
    else:
        md = src
    md = NAV.sub('', md)
    md = clean(md)
    md = re.sub(r'(?ms)^## 目录[ \t]*\n.*?(?=^## |\Z)', '', md)
    md = re.sub(r'\[([^\]]+)\]\(#[^)]*\)', r'\1', md)
    if item.get('drop_nanshi'):
        md = drop_nanshi(md)
    md, cut = yuanwen_only(md)
    return title, md, cut


def md_html(md, i):
    """md → (html, 字数)；锚点都加 x{i}- 前缀，一页里几篇不打架"""
    conv = markdown.Markdown(extensions=['tables', 'footnotes', 'sane_lists', 'fenced_code', 'toc'],
                             extension_configs={'toc': {'slugify': lambda v, sep: f'x{i}-' + slugify_unicode(v, sep)}})
    body = conv.convert(md)
    body = re.sub(r'(id|href)="(#?)(fn|fnref):', lambda m: f'{m.group(1)}="{m.group(2)}x{i}{m.group(3)}:', body)
    body = body.replace('<table>', '<div class="x-tw"><table>').replace('</table>', '</table></div>')
    n = len(HAN.findall(html.unescape(re.sub(r'<[^>]+>', '', body))))
    return body, n


def piece(i, item, F):
    title, md, cut = piece_md(item, F)
    body, n = md_html(md, i)
    h = (f'<details class="x-p" id="x{i}"><summary><span class="x-i">{i}</span><b>{E(title)}</b>'
         f'<small>{n:,} 字</small></summary><div class="x-t">{body}</div></details>')
    return h, n, cut


APX_CSS = r'''<style id="x-apx-css">
#x-apx{display:block;box-sizing:border-box;width:100%;max-width:none;margin:56px 0 0;padding:clamp(36px,6vw,64px) max(5vw,20px) 56px;
 background:#F4F3E8;border:0;border-top:2px solid #252525;border-radius:0;box-shadow:none;color:#333;text-align:left;clear:both;position:relative;z-index:1;
 font:16px/1.85 -apple-system,BlinkMacSystemFont,"PingFang SC","Hiragino Sans GB","Noto Sans SC","Microsoft YaHei",sans-serif;letter-spacing:.03em}
#x-apx *{box-sizing:border-box}
#x-apx .x-in{max-width:760px;margin:0 auto;padding:0}
#x-apx .x-k{margin:0 0 6px;padding:0;font-size:13px;letter-spacing:.14em;color:#666;text-indent:0}
#x-apx .x-h{font-family:"Noto Serif SC","Source Han Serif SC","Songti SC","STSong",serif;font-weight:500;font-size:clamp(24px,3.6vw,30px);line-height:1.35;
 letter-spacing:.1em;color:#252525;margin:0 0 14px;padding:0;border:0;background:none;text-align:left}
#x-apx .x-h::before,#x-apx .x-h::after{content:none}
#x-apx .x-m{font-size:14px;line-height:1.8;color:#666;margin:0 0 16px;padding:0;max-width:none;text-indent:0;text-align:left}
#x-apx .x-b{display:flex;flex-wrap:wrap;gap:10px 20px;align-items:center;margin:0 0 22px;font-size:14px}
#x-apx button{font:inherit;font-size:13px;line-height:1.6;color:#252525;background:transparent;border:1px solid #252525;border-radius:99px;padding:2px 14px;cursor:pointer;margin:0}
#x-apx a{color:#252525;text-decoration:none;border-bottom:1px solid #DCDAD0;background:none}
#x-apx a:hover{border-bottom-color:#252525}
#x-apx details.x-p{display:block;background:#FFFEF2;border:1px solid #DCDAD0;border-radius:0;margin:0 0 10px;padding:0;box-shadow:none}
#x-apx summary{display:flex;flex-wrap:wrap;gap:4px 14px;align-items:baseline;list-style:none;cursor:pointer;padding:14px 18px;margin:0;color:#252525;font-size:16px;background:none;border:0}
#x-apx summary::-webkit-details-marker{display:none}
#x-apx summary::marker{content:""}
#x-apx summary::after{content:"展开";margin-left:auto;font-size:12px;color:#666;border:1px solid #DCDAD0;border-radius:99px;padding:0 9px}
#x-apx details[open]>summary::after{content:"收起"}
#x-apx summary .x-i{font-size:12px;color:#999;min-width:1.6em}
#x-apx summary b{font-family:"Noto Serif SC","Source Han Serif SC","Songti SC","STSong",serif;font-weight:500;flex:1 1 16em}
#x-apx summary small{font-size:12px;color:#666;white-space:nowrap}
#x-apx .x-t{padding:8px clamp(18px,4vw,44px) 28px;border-top:1px solid #DCDAD0;color:#333;
 font-family:"Noto Serif SC","Source Han Serif SC","Songti SC","STSong",Georgia,serif;font-size:17px;line-height:1.95;letter-spacing:.04em}
#x-apx .x-t>:first-child{margin-top:16px}
#x-apx .x-t h1,#x-apx .x-t h2,#x-apx .x-t h3,#x-apx .x-t h4,#x-apx .x-t h5,#x-apx .x-t h6{display:block;width:auto;font-family:inherit;font-weight:600;color:#252525;line-height:1.5;
 margin:1.8em 0 .6em;padding:0;border:0;background:none;text-align:left;letter-spacing:.06em;text-indent:0}
#x-apx .x-t h1::before,#x-apx .x-t h2::before,#x-apx .x-t h3::before,#x-apx .x-t h4::before,#x-apx .x-t h1::after,#x-apx .x-t h2::after,#x-apx .x-t h3::after,#x-apx .x-t h4::after{content:none}
#x-apx .x-t h2{font-size:20px;padding-bottom:.4em;border-bottom:1px solid #DCDAD0}
#x-apx .x-t h3{font-size:18px}
#x-apx .x-t h4,#x-apx .x-t h5,#x-apx .x-t h6{font-size:16px}
#x-apx .x-t p{margin:0 0 1em;padding:0;max-width:none;text-indent:0;text-align:justify;font:inherit;color:inherit;background:none}
#x-apx .x-t strong{font-weight:600;color:#252525}
#x-apx .x-t blockquote{margin:1em 0;padding:.1em 0 .1em 1.1em;border:0;border-left:2px solid var(--xc,#b0895c);border-radius:0;background:none;color:#3d3a33;font:inherit;font-style:normal;quotes:none}
#x-apx .x-t blockquote::before,#x-apx .x-t blockquote::after{content:none}
#x-apx .x-t blockquote p{margin:.3em 0;text-align:left}
#x-apx .x-t ul,#x-apx .x-t ol{margin:0 0 1em;padding-left:1.5em}
#x-apx .x-t li{margin:.2em 0;padding:0}
#x-apx .x-t hr{border:0;border-top:1px solid #DCDAD0;margin:2em 0;height:0;background:none}
#x-apx .x-tw{overflow-x:auto;margin:1.2em 0;-webkit-overflow-scrolling:touch}
#x-apx table{border-collapse:collapse;font-size:15px;line-height:1.7;min-width:100%;margin:0}
#x-apx th,#x-apx td{border:1px solid #DCDAD0;padding:6px 10px;vertical-align:top;text-align:left;background:none;color:#333}
#x-apx th{background:#F4F3E8;font-weight:600}
#x-apx .footnote{font-size:14px;color:#666;margin-top:2em}
#x-apx .footnote hr{display:none}
@media(max-width:640px){#x-apx .x-t{font-size:16px;line-height:1.9}#x-apx .x-t p{text-align:left}#x-apx summary{padding:12px 14px}}
@media print{#x-apx details.x-p>.x-t{display:block}}
</style>'''

APX_JS = r'''<script>(function(){var a=document.getElementById('x-apx');if(!a)return;
var b=document.getElementById('x-all'),ds=a.querySelectorAll('details.x-p');
if(b)b.addEventListener('click',function(){var o=b.getAttribute('data-o')!=='1';for(var i=0;i<ds.length;i++)ds[i].open=o;b.setAttribute('data-o',o?'1':'0');b.textContent=o?'全部收起':'全部展开'});
function op(id){var t=id&&document.getElementById(id);if(!t||!a.contains(t))return;var d=t.closest('details');if(d&&!d.open)d.open=true}
document.addEventListener('click',function(e){var l=e.target.closest&&e.target.closest('a[href^="#x"]');if(l)op(decodeURIComponent(l.getAttribute('href').slice(1)))},true);
window.addEventListener('hashchange',function(){op(decodeURIComponent(location.hash.slice(1)))});
if(location.hash){op(decodeURIComponent(location.hash.slice(1)));var t=document.getElementById(decodeURIComponent(location.hash.slice(1)));if(t&&a.contains(t))setTimeout(function(){t.scrollIntoView()},0)}
})();</script>'''


def appendix(pieces, total, cut, color):
    note = '下面是本讲所据的原文，取自“现代阅读版”：CBETA 原文转为简体，分段、加标点，排版由 AI 整理，未逐字校读，引文以 CBETA 为准。'
    if cut:
        note += '原稿里随文的白话译文和导读这里不收，只留原文。'
    btn = '<button type="button" id="x-all">全部展开</button>' if len(pieces) > 1 else ''
    return (f'<!--apx--><section id="x-apx" aria-label="原文附录" style="--xc:{color}">{APX_CSS}<div class="x-in">'
            f'<p class="x-k">附录 · 原文</p><h2 class="x-h">本讲对应的原文</h2>'
            f'<p class="x-m">共 {len(pieces)} 篇，约 {total:,} 字。{note}</p>'
            f'<p class="x-b">{btn}<a href="#x-bar">回到页首 ↑</a></p>'
            + ''.join(pieces) + f'</div></section>{APX_JS}<!--/apx-->')


def note_only(text, color):
    return (f'<!--apx--><section id="x-apx" aria-label="原文" style="--xc:{color}">{APX_CSS}<div class="x-in">'
            f'<p class="x-k">原文</p><p class="x-m">{text}</p></div></section><!--/apx-->')


# ---------- 拆页讲义的原文页 ----------
YW_SPLIT = 12000  # 一篇原文超过这么多字，按 ## 小节分页
YW_MIN = 1500     # 太短的小节并到下一节

YW_CSS = """<style id="x-yw-css">
#x-apx{margin-top:0}
#x-apx div.x-one{background:#FFFEF2;border:1px solid #DCDAD0}
#x-apx div.x-one>.x-t{border-top:0}
#x-apx .x-yw{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px;margin:0 0 8px}
#x-apx .x-yw a{display:flex;flex-direction:column;gap:4px;padding:16px 18px 14px;background:#FFFEF2;border:1px solid #DCDAD0;border-top:3px solid var(--xc,#b0895c)}
#x-apx .x-yw a:hover{border-color:var(--xc,#b0895c)}
#x-apx .x-yw b{font-family:"Noto Serif SC","Source Han Serif SC","Songti SC","STSong",serif;font-weight:500;font-size:17px;line-height:1.5;color:#252525}
#x-apx .x-yw small{font-size:12.5px;color:#666}
#x-apx .x-pg{display:flex;justify-content:space-between;gap:10px 20px;margin:32px 0 0;padding-top:16px;border-top:1px solid #DCDAD0;font-size:15px}
#x-apx .x-pg .n{margin-left:auto;text-align:right}
@media(max-width:640px){#x-apx .x-yw{grid-template-columns:1fr}}
</style>"""

YW_NOTE = '取自“现代阅读版”：CBETA 原文转为简体，分段、加标点，排版由 AI 整理，未逐字校读，引文以 CBETA 为准。'


def yw_pages(items, F, P, color):
    """拆页讲义（永嘉集以外）的原文页 → ([(slug, 标题, body, 本页小标题)], {附录锚点: (页, True)}, 总字数)。
    一篇一页；一篇超过 YW_SPLIT 字的按 ## 小节分页。只有一页时就是 P-yw，多页时 P-yw 是目录、P-yw-NN 各篇。"""
    chunks, first = [], {}  # (标题, md, 是否删过白话)
    for k, it in enumerate(items, 1):
        title, md, cut = piece_md(it, F)
        md = re.sub(r'\A\s*# [^\n]*\n', '', md)  # 篇名另有大标题
        first[f'x{k}'] = len(chunks)
        n = len(HAN.findall(md))
        secs = re.split(r'(?m)^(?=## )', md)
        if n <= YW_SPLIT or len(secs) < 3:
            chunks.append((title, md, cut))
            continue
        pre, secs = secs[0], secs[1:]
        groups, cur = [], None
        for x in secs:
            t = re.match(r'## (.*)', x).group(1).strip()
            cur = cur or ([], '')
            cur = (cur[0] + ([t] if t not in cur[0] else []), cur[1] + x)
            if len(HAN.findall(cur[1])) >= YW_MIN:
                groups.append(cur)
                cur = None
        if cur:
            if groups:
                groups[-1] = (groups[-1][0] + [t for t in cur[0] if t not in groups[-1][0]], groups[-1][1] + cur[1])
            else:
                groups.append(cur)
        for j, (ts, x) in enumerate(groups):
            chunks.append(('、'.join(ts), (pre if j == 0 else '') + x, cut))
    many = len(chunks) > 1
    slugs = [f'{P}-yw-{j:02d}' if many else f'{P}-yw' for j in range(1, len(chunks) + 1)]
    pages, total, cards = [], 0, ''
    for j, (t, md, cut) in enumerate(chunks):
        body, n = md_html(md, j + 1)
        body, hd = SD.heads(body, f'x{j + 1}-h')  # 左侧目录列本页小标题
        total += n
        note = YW_NOTE + ('原稿里随文的白话译文和导读这里不收，只留原文。' if cut else '')
        kick = f'原文 · 第 {j + 1} 篇，共 {len(chunks)} 篇' if many else '原文'
        pages.append((slugs[j], t, f'<section id="x-apx" aria-label="原文" style="--xc:{color}">{APX_CSS}{YW_CSS}<div class="x-in">'
                      f'<p class="x-k">{kick}</p><h2 class="x-h">{E(t)}</h2><p class="x-m">约 {n:,} 字。{note}</p>'
                      f'<div class="x-p x-one"><div class="x-t">{body}</div></div><!--PG--></div></section>', hd))
        cards += f'<a href="{slugs[j]}.html"><b>{E(t)}</b><small>约 {n:,} 字</small></a>'
    if many:
        cut = any(c[2] for c in chunks)
        note = YW_NOTE + ('原稿里随文的白话译文和导读这里不收，只留原文。' if cut else '')
        pages.insert(0, (f'{P}-yw', '原文目录', f'<section id="x-apx" aria-label="原文目录" style="--xc:{color}">{APX_CSS}{YW_CSS}<div class="x-in">'
                         f'<p class="x-k">原文</p><h2 class="x-h">原文 · 目录</h2><p class="x-m">共 {len(chunks)} 篇，约 {total:,} 字。{note}</p>'
                         f'<div class="x-yw">{cards}</div><!--PG--></div></section>', []))
    extra = {a: (slugs[i], True) for a, i in first.items()}
    return pages, extra, total


# ---------- 外套 ----------
BAR_CSS = """<style id="x-site">
html:root{color-scheme:light!important;--bg:#FFFEF2!important;--paper:#FFFEF2!important;--ink:#333333!important;--line:#DCDAD0!important;--card:#F4F3E8!important;--panel:#F4F3E8!important;--yw:#F4F3E8!important}
html{background:#FFFEF2}
body{background:#FFFEF2;color:#333333;-webkit-font-smoothing:antialiased;overflow-x:clip}
#x-bar{display:flex;flex-wrap:wrap;align-items:center;gap:4px 18px;margin:0;background:#FFFEF2;color:#252525;border-bottom:1px solid #DCDAD0;
 font:14px/1.6 -apple-system,BlinkMacSystemFont,"PingFang SC","Hiragino Sans GB","Noto Sans SC","Microsoft YaHei",sans-serif;letter-spacing:.03em;
 padding:12px max(5vw,20px);padding-top:calc(12px + env(safe-area-inset-top,0px));position:relative;z-index:30;text-align:left}
#x-bar a{color:#252525;text-decoration:none;border-bottom:1px solid #DCDAD0;padding-bottom:1px;background:none}
#x-bar a:hover{border-bottom-color:#1A1A1A}
#x-bar .nm{font-family:"Noto Serif SC","Source Han Serif SC","Songti SC","STSong",serif;font-size:17px;letter-spacing:.14em;border:0}
#x-bar .bc{color:#666666}
#x-bar .ax{margin-left:auto;font-size:13px;white-space:nowrap}
#x-bar .st{margin-left:auto;border:1px solid #252525;color:#252525;border-radius:99px;padding:0 10px;font-size:13px;white-space:nowrap}
#x-bar .ax+.st{margin-left:0}
.x-dl{color:inherit}
.x-scroll{overflow-x:auto;max-width:100%;-webkit-overflow-scrolling:touch}
.x-foot{background:#F4F3E8;color:#666666;border-top:1px solid #DCDAD0;font:14px/1.8 -apple-system,"PingFang SC","Microsoft YaHei",sans-serif;letter-spacing:.03em;
 padding:32px max(5vw,20px) calc(32px + env(safe-area-inset-bottom,0px));margin:0;text-align:left}
#x-apx+script+.x-foot,#x-apx~.x-foot{border-top:1px solid #DCDAD0}
.x-foot p{margin:0 auto;max-width:1040px}
.x-foot a{color:#252525;text-decoration:none;border-bottom:1px solid #DCDAD0}
img{max-width:100%;height:auto}
</style>"""

# 页面自带配色照原样保留（KEEP）时用：只留顶栏、页脚、宽表格的样式，不改讲义自己的颜色变量和底色
BAR_KEEP = re.sub(r'(?m)^(?:html:root|html|body|img)\{.*\n', '', BAR_CSS)
BAR_KEEP += """<style id="x-jn-css">.x-jn{display:flex;flex-wrap:wrap;justify-content:space-between;gap:8px 20px;margin:0;padding:20px max(5vw,20px);background:#FFFEF2;border-top:1px solid #DCDAD0;
 font:15px/1.7 -apple-system,BlinkMacSystemFont,"PingFang SC","Noto Sans SC","Microsoft YaHei",sans-serif;letter-spacing:.03em;position:static}
.x-foot{max-width:none!important;width:auto!important;margin:0!important;border-radius:0!important}.x-foot p{max-width:none!important;text-align:left!important}
body{overflow-x:clip}
.x-jn a{color:#252525;text-decoration:none;border-bottom:1px solid #DCDAD0}.x-jn a:hover{border-bottom-color:#1A1A1A}</style>"""

WRAP_JS = """<script>{for(const t of document.querySelectorAll('table')){if(t.closest('#x-apx'))continue;const p=t.parentElement;if(!p)continue;const o=getComputedStyle(p).overflowX;if(o==='auto'||o==='scroll')continue;const w=document.createElement('div');w.className='x-scroll';p.insertBefore(w,t);w.appendChild(t)}}</script>"""

FOOT = """<footer class="x-foot"><p>茶边读经（暂名）· 个人读书笔记，不是讲经说法 · 引文以 CBETA 为准 · <a href="../index.html#map">回到目录地图</a></p></footer>"""

FONT = '<link href="https://fonts.googleapis.com/css2?family=Noto+Serif+SC:wght@500;600&display=swap" rel="stylesheet">'


def wrap(s, title, bar, tail, keep=False):
    t = f'<title>{E(title)} · 茶边读经</title>'
    has_title = re.search(r'<title[^>]*>.*?</title>', s, re.S | re.I)
    if has_title:
        s = re.sub(r'<title[^>]*>.*?</title>', lambda m: t, s, count=1, flags=re.S | re.I)
    head = FONT + (BAR_KEEP if keep else BAR_CSS) + ('' if has_title else t)
    if re.search(r'</head>', s, re.I):
        s = re.sub(r'</head>', lambda m: head + '</head>', s, count=1, flags=re.I)
    else:
        m = re.search(r'<meta charset[^>]*>', s, re.I) or re.search(r'<html[^>]*>', s, re.I) or re.search(r'<!doctype[^>]*>', s, re.I)
        i = m.end() if m else 0
        s = s[:i] + head + s[i:]
    if re.search(r'<body[^>]*>', s, re.I):
        s = re.sub(r'(<body[^>]*>)', lambda m: m.group(1) + bar, s, count=1, flags=re.I)
    else:
        masked = re.sub(r'<(style|script)[^>]*>.*?</\1>', lambda m: ' ' * len(m.group(0)), s, flags=re.S | re.I)
        m = re.search(r'<(header|div|nav|main|section|article|h1|a|p)\b', masked, re.I)
        s = s[:m.start()] + bar + s[m.start():]
    end = tail + FOOT + WRAP_JS
    if re.search(r'</body>', s, re.I):
        i = [m.start() for m in re.finditer(r'</body>', s, re.I)][-1]
        s = s[:i] + end + s[i:]
    else:
        m = re.search(r'</html>\s*$', s, re.I)
        s = (s[:m.start()] + end + s[m.start():]) if m else s + end
    return s


# ---------- 套目录页 ----------
SETCSS = r'''
.ls{list-style:none;padding:0;margin:0 0 2.4em;border-top:1px solid var(--line)}
.ls li{display:flex;flex-wrap:wrap;gap:2px 14px;align-items:baseline;padding:13px 0;border-bottom:1px solid var(--line)}
.ls a{font-family:var(--serif);font-size:18px;color:var(--head);border:0;line-height:1.5}
.ls a:hover{text-decoration:underline;text-decoration-color:var(--line);text-underline-offset:4px}
.ls small{flex:1 1 100%;font-size:13px;line-height:1.6;color:var(--soft)}
.ls .tg{margin-left:auto;font-size:12px;border:1px solid var(--line);border-radius:99px;padding:0 9px;color:var(--soft);white-space:nowrap}
.ls .tg a{font:inherit;color:inherit}
.rd h2.sh{font-size:20px;margin:0 0 .6em;border:0;padding:0}
'''


# 拆页讲义的总入口（用户 12-15 定：目录地图上只链这一页；先是书的简介，再分路进讲义、原文）
# 简介取自讲义“开讲之前·一个人，两种嗓音”一节，略作压缩，放到最前面。
HUB = {
    'yongjia': dict(
        kick='宗门 · 永嘉玄觉', sub='一宿觉', chips=['讲义 57 讲', '原文 13 篇'],
        intro=[
            '作者是唐代的永嘉玄觉，温州永嘉人，俗姓戴，先天二年（713）圆寂，跟六祖慧能同一年走。年少出家，经论读得很多，底子是天台止观。'
            '后来去曹溪见六祖，一番对答就得了印可，只住了一夜便走，所以人称“一宿觉”。',
            '这里读的其实是两样东西。一首歌，《证道歌》，一千八百来字，七言为主，唐宋以后几乎人人能背几句。'
            '一本小书，《永嘉集》：前面一篇魏静的序、一张“十门”的总纲，后面十篇正文，从立志拜师、吃饭穿衣讲起，一路讲到止、观、舍，讲到三乘、事理，'
            '最后是一封回信、一篇发愿文。中间还夹着宋初杨亿写的小传《无相大师行状》。',
            '同一个人，两种嗓音。《证道歌》是放声唱的，“一超直入如来地”，站在山顶上冲你喊；'
            '《永嘉集》是一笔一笔写的，“道不浪阶，随功涉位”，带着你从山脚一步一步往上走。',
        ],
        go=[('yongjia-jiang.html', '茶桌边的五十七讲', '讲义 · AI 初稿', '开讲之前先看全书地图；十三篇、五十七讲，一讲一页。'),
            ('yongjia-yw.html', '永嘉集原文 · 十三篇', '原文', '证道歌、行状、序与十门。先看目录，一篇一页；讲义作者已与 CBETA 本逐字对过。')],
        # 证道歌原文就是原文第一篇（与 r/zm-zhengdaoge 逐字相同），用户 12-15 指出重复，不另开卡片，只留一行直达
        also=('yongjia-yw-01.html', '只读证道歌？直接看原文第一篇 →'),
    ),
}

# 茶边细读十份（用户 12-16 定：现有的宗门讲义都照永嘉集拆）。简介取自各讲义“开场闲话”，压缩成三段；
# 入口卡（讲义、原文）和篇数由 build.py 按拆出来的页算，不在这里写。
HUB.update({
    'linji': dict(
        kick='宗门 · 临济义玄', sub='《镇州临济慧照禅师语录》',
        intro=[
            '临济义玄，唐代人，黄檗希运的弟子，咸通七、八年间（866 或 867）入灭。他在黄檗山上规规矩矩住了三年，一句话没问过；'
            '头一回开口，话没说完棒子就下来了，问了三回，打了三回。《临济录》记的，是他挨过这三顿棒以后，说了些什么，做了些什么。',
            '书分四部分：上堂九则，都很短；示众是对大众的长篇讲话，占了一半还多，临济的想法主要在这里；勘辨是他和来访的人过招；'
            '行录是他从黄檗山上的后生，到行脚，到入灭的故事。前头有序，末尾有塔记。他说话不说“众生”，说“尔”，就是“你”：'
            '“尔欲得识祖佛么？秖尔面前听法底。”',
            '唐末五代禅门分五家，宋以后能一直传下来的只剩临济、曹洞，临济的人又多得多，后人说“临天下，曹一角”。'
            '讲义把这一本当《传心法要》的下集来读：上集是道理，下集是这个道理长出了手脚。二十二回，四十四讲。',
        ]),
    'erzu': dict(
        kick='宗门 · 二祖慧可', sub='《答向居士书》《略说修道明心要法》',
        intro=[
            '一提慧可，多半想到雪夜立雪、断臂求法、“觅心了不可得”。这些最出名的场面，大多是他去世几百年后，'
            '在五代、宋初的灯录里才写成今天这个样子的。唐初道宣说他“发言入理，未加铅墨”：开口就在理上，却从没落成文章。',
            '手上只有两小篇。《答向居士书》：一位向居士来信，慧可回了一首十句的偈，道宣收进《续高僧传》，连信带偈两百五十来字，最早，也最靠得住。'
            '《略说修道明心要法》：出自敦煌本《楞伽师资记》慧可章，一千一百来字，引经多，比喻多，其中好几大段和题名五祖弘忍的《最上乘论》几乎一字不差。',
            '所以讲义把它当作“从慧可到弘忍这一路人共用的话”来读；敦煌写本错字多，随读随校。六回，十二讲。',
        ]),
    'yunmen': dict(
        kick='宗门 · 云门文偃', sub='一字禅',
        intro=[
            '云门文偃，嘉兴人，俗姓张，南汉乾和七年（949）四月十日入灭，活了八十多岁。先参睦州陈尊宿，后在雪峰义存门下得了印证：'
            '马祖、黄檗那边流下来的水，和石头、药山那边流下来的水，到他身上汇成了一股。他在岭南开法，是禅门五家里最晚立起来的两家之一。',
            '他说话最短。别人答一句，他答一个字：问杀了佛、杀了祖向哪里忏悔，他说“露”。《碧岩录》一百则公案里有十八则有他，'
            '圆悟说：“云门大师多以一字禅示人，虽一字中须具三句。”他还常常自问自答，书里叫“代云”，答的多是一句歪话，留一道缝给你。',
            '讲义读的是《指月录》卷二十云门章，连同雪窦、圆悟、妙喜诸家的拈颂评唱。十六回，三十二讲。',
        ]),
    'daoxin': dict(
        kick='宗门 · 四祖道信', sub='《入道安心要方便法门》',
        intro=[
            '道信（580—651），后来禅门称四祖。在皖公山随僧璨学了十来年，后来在湖北黄梅的双峰山一住三十多年，山中五百多人。'
            '在他以前，禅师多是一衣一钵、随处安身；到了他，第一次在一处扎下根，聚起几百人的团体，要立规矩，也要有一套能教给几百个根器不同的人的办法。',
            '这一篇就是那套办法，三千六百来字，夹在敦煌本《楞伽师资记》道信章里传下来。慧能批评过的“一行三昧”，弘忍的“守心”，'
            '北宗的“看心看净”，马祖的“即心是佛”，好多条线往上一追，都追到这座山上。',
            '讲义一句一句读。九回，十八讲。',
        ]),
    'shaoshi': dict(
        name='菩提达摩', kick='宗门 · 东土初祖', sub='一个达摩，八副面孔',
        intro=[
            '菩提达摩，禅门尊为东土初祖，史书多说他是南天竺人。最早提到他的是 547 年的《洛阳伽蓝记》，只有一个镜头：一位自称一百五十岁的西域老僧，'
            '在洛阳永宁寺塔下合掌赞叹，一连几天。见梁武帝、面壁九年、只履西归，这些大家熟悉的故事，是后来的书一层一层添上去的，'
            '到《指月录》里已经是完整的一套。',
            '挂在他名下的文章，这里收了八篇。《少室六门》里有六篇：二种入、安心法门、破相论、悟性论、血脉论、心经颂；另外两篇是敦煌写本，'
            '《达摩禅师观门》和《无心论》。能比较放心地算作他的，只有二种入，也就是四行观。破相论其实是神秀的《观心论》，别的几篇也都是后人写的。',
            '讲义照成书的先后，一篇一篇地看：这副面孔是谁画的，他要治的是什么病。一共三十五讲。想先听他的故事，从《指月录》那一格进去。',
        ],
        # 用户 12-25 定：讲义、原文两种颜色，一篇一格，原文放在对应讲义的正下方；讲义是同一份，各格进到讲这一篇的第一讲。
        # (篇名, 一句话, 讲义页, [(原文名, 原文页)])，按讲义的先后排
        first=('shaoshi-jiang.html', '从头读：先看课程地图与开场闲话 →'),
        chips0=['讲义 35 讲', '原文 9 篇'],
        pairs=[
            ('二种入 · 四行观', '少室第三门。附昙琳的序和托名梁武帝的碑颂。', 'shaoshi-01.html',
             [('二种入', 'shaoshi-yw-03.html'), ('四行观 · 昙琳序本', '../r/zm-sixing.html')]),
            ('安心法门', '少室第四门。人逐法，法逐人；阿谁修道。', 'shaoshi-04.html', [('安心法门', 'shaoshi-yw-03.html#x3-第四门-安心法门')]),
            ('破相论', '少室第二门，就是神秀的《观心论》。观心一法，总摄诸行。', 'shaoshi-06.html', [('破相论', 'shaoshi-yw-02.html')]),
            ('达摩禅师观门', '敦煌本，不在六门里。七种观门，大声念佛。', 'shaoshi-13.html', [('达摩禅师观门', '../r/zm-guanmen.html')]),
            ('无心论', '敦煌本，不在六门里。无心而能见闻觉知。', 'shaoshi-14.html', [('无心论', '../r/zm-wuxin.html')]),
            ('悟性论', '少室第五门。寂灭为体，离相为宗；附五更夜坐偈。', 'shaoshi-17.html', [('悟性论', 'shaoshi-yw-04.html')]),
            ('血脉论', '少室第六门。以心传心，不立文字；若欲觅佛，须是见性。', 'shaoshi-24.html', [('血脉论', 'shaoshi-yw-05.html')]),
            ('心经颂', '少室第一门。《心经》一句一句拆开，三十七首颂。', 'shaoshi-32.html', [('心经颂', 'shaoshi-yw-01.html')]),
            ('指月录 · 菩提达磨', '他的故事：得法、见梁武帝、面壁、传法慧可。', f'{ZR.lec(ZR.first("初祖菩提达磨"))}.html',
             [('指月录原文', ZR.yuan(ZR.BY['初祖菩提达磨'][0]))]),
        ]),
    'caoshan': dict(
        kick='宗门 · 曹山本寂', sub='枯木里龙吟',
        intro=[
            '曹山本寂（约 840—901），泉州莆田人，洞山良价的弟子。初到洞山，洞山问他叫什么，他说“本寂”；追问一句“那个呢”，他说“不名本寂”。'
            '后来他自己住一座山，因为敬慕住在曹溪的六祖，给山起名叫“曹”。',
            '曹洞宗的“曹”就是他。洞山开了头的五位，是曹山排开、讲细的；他还有自己的一套：三种堕、四禁偈、法身偈、“异类中行”。'
            '他从小读儒书，给《寒山子诗》作过注，下字有分量；惠洪编《禅林僧宝传》，开卷第一篇就是他。',
            '讲义读的是《指月录》卷十八曹山章，连同三种堕、法身偈、四禁偈与诸家评唱。十七回，三十四讲。',
        ]),
    'zuishang': dict(
        kick='宗门 · 五祖弘忍', sub='《最上乘论》',
        intro=[
            '五祖弘忍，蕲州黄梅人，俗姓周，七岁到四祖道信门下，674 或 675 年圆寂，世寿七十四。后来在黄梅东山另立道场，师徒两代合称“东山法门”。'
            '《坛经》里神秀、慧能作偈那一场，出题的、看偈的、半夜把衣法交给慧能的，都是他。',
            '这本小书又叫《修心要论》，大半是他平常教人的话。读它有点像兄弟分家以后回到老屋，翻出当年父亲给大家上课的讲义：'
            '神秀、慧能后来各说各的，可他们是在同一张桌子上长大的。',
            '八回，十六讲。',
        ]),
    'dongshan': dict(
        kick='宗门 · 洞山良价', sub='不说破',
        intro=[
            '洞山良价，咸通十年（869）入灭，和临济前后脚走。临济这一路是马祖、百丈、黄檗传下来的，洞山这一路是石头、药山、云岩传下来的。'
            '后来的曹洞宗，“洞”就是他，“曹”是他的弟子曹山本寂。',
            '他最在意的一件事是“不说破”。一辈子感激老师云岩，原话是：“我不重先师道德佛法，祇重他不为我说破。”'
            '他还留下一套禅宗里最像“体系”的话：五位君臣、功勋五位、《宝镜三昧》、三种渗漏，后人吵了六七百年。',
            '讲义读的是明代瞿汝稷《指月录》卷十六洞山章：生平、机缘、五位、宝镜三昧、渗漏、临终，连同后人的评唱。十九回，三十八讲。',
        ]),
    'baizhang': dict(
        kick='宗门 · 百丈怀海', sub='禅归海',
        intro=[
            '百丈怀海，福州长乐人，马祖身边的年轻侍者。马祖赏月时说“经入藏，禅归海”，海就是怀海。'
            '马祖身后他住到洪州大雄山，山崖陡峭，号称“百丈”。元和九年（814）入灭，谥大智禅师。',
            '人们记他三件事：立规矩，“百丈清规”和“一日不作，一日不食”都挂在他名下（原本的规式早已不存，讲义里另有交代）；'
            '接血脉，门下黄檗传临济，沩山传仰山，五家里两家出自他门下；讲道理，他广语里的“三句”，是马祖这一系最有条理的一套说法。',
            '讲义读的是《指月录》卷八百丈章。十二回，二十四讲。',
        ]),
    'mazu': dict(
        kick='宗门 · 马祖道一', sub='《马祖道一禅师广录》',
        intro=[
            '马祖道一（709—788），四川人，俗姓马。师父是南岳怀让，论辈分是六祖的徒孙。在江西洪州开法，门下入室弟子号称一百三十九人，'
            '百丈、南泉、西堂、大珠、大梅都出自他门下，后来的临济宗、沩仰宗也从这一支长出来。',
            '后来熟悉的那个禅宗，棒喝、机锋、公案、“平常心是道”，多半是从他手里成形的。慧能开了山，马祖把山上的路修了出来。'
            '讲义先递三根线头：即心是佛；道不用修，但莫污染；平常心是道。',
            '这本《广录》是宋人把各种灯录里马祖的材料编在一起的，读的是“禅门千年记忆里的马祖”。八回，十六讲。',
        ]),
})

HUB.update({
    'chuanxin': dict(
        kick='宗门 · 黄檗希运', sub='裴休 集',
        intro=[
            '《传心法要》是黄檗希运说、宰相裴休记下的一卷语录，原文六千来字。它不讲故事，不设台阶，开口就是“诸佛与一切众生，唯是一心，更无别法”，'
            '然后翻来覆去、掰开揉碎，只讲这一件事。',
            '黄檗是百丈怀海的弟子、马祖的再传，门下出了临济义玄。裴休给这本书写序，用十二个字形容他：其言简，其理直，其道峻，其行孤。',
            '讲义把全书二十一节分成三篇、十讲：上篇直说一心，中篇名相归心，下篇问答破执。第十讲末尾有全书回顾。',
        ]),
    'wanling': dict(
        kick='宗门 · 黄檗希运', sub='黄檗断际禅师',
        intro=[
            '黄檗希运晚年住在宛陵（今安徽宣城）开元寺，宰相裴休早晚来问法，回去记下来，就是这卷四千五百来字的《宛陵录》。',
            '它翻来覆去只讲一件事：你的心本来就是佛，只要别在这颗心上另起一个心。全卷十节，前八节是问答，后两节是上堂开示；'
            '第二节开头“即心是佛，无心是道”八个字，是整卷的总纲。',
            '讲义分八讲读完一卷，原文印在黄纸上，讲的话写在旁边。末尾“不是一番寒彻骨”那段多半是后人添的，第八讲专门说，并附全卷总复习。',
        ]),
    'dunwu': dict(
        kick='宗门 · 大珠慧海', sub='《顿悟入道要门论》卷上',
        intro=[
            '大珠慧海，唐代建州人，俗姓朱。去江西见马祖，马祖说：“自家宝藏不顾，抛家散走作什么？”又说：“即今问我者，是汝宝藏。”他当下认出了自己的本心。'
            '后来回越州写了这篇论，马祖看了说“越州有大珠，圆明光透自在”，从此人称大珠和尚。',
            '这是一篇一问一答的入门手册：怎么开悟，从哪下手，下手之后心该放哪儿。整篇几乎围着一句话转：一切处无心。',
            '讲义按义理把卷上三十一小节分成十二讲：前五讲立根本，中间五讲把经教里的名相一个个收回到心上，最后两讲收口；末尾有全卷回顾。',
        ]),
    'fofa': dict(
        kick='宗门 · 刘洙源', sub='茶话研读',
        intro=[
            '《佛法要领》是刘洙源先生讲的一本小书，统共一万来字，由三份讲稿和十八通书信编成，虚云老和尚亲自作序。',
            '上编“四句要义”是全书骨架：为何事，依何义，修何行，悟何法；中编“发菩提心”把般若行落成一个观心的修法；下编“略解楞伽”给出经典根据；'
            '后面的书札，是老师手把手改作业。书里一句话可作全书提要：“佛法根本在心，行法根本在观。”',
            '讲义分六个单元、十六讲。每讲先说读哪里，再对着原文一段一段细读，最后收成一页小结，留几个问题回头琢磨。',
        ]),
})

HUB['zhiyue'] = dict(
    kick='宗门 · 指月录', sub='茶边细读 · 卷一至卷五',
    intro=[
        '《指月录》三十二卷，明代常熟人瞿汝稷编。他是个做官的读书人，不是和尚，从小爱读禅宗的书，读到痛快的地方就动手抄下来，'
        '抄了二十年，到万历二十三年（1595）攒成这一部。它论出身是一个读书人的读书笔记，后来成了明清两代读书人案头最常见的一部禅书。',
        '全书从过去七佛讲起，一路排到南宋的大慧宗杲。洞山、曹山、云门、临济这些人，嘴里动不动就是“世尊拈花”“维摩默然”“达磨不识”，'
        '好像人人都知道。这些话背后站着一批更老的故事，就在头五卷里：七佛和世尊是种子，应化圣贤是四周的土和水，西天祖师是根，'
        '东土祖师是主干，到南岳、青原、马祖、石头，树开始分叉。',
        '讲义五卷五册，回数和讲数连着排，七十六回、一百五十二讲。照原书次序走，原文一段不少，每一讲先念原文，再拿家常话慢慢说透。'
        '每册另有课程地图、随手查的字词，和本卷的原文全文。',
    ],
    also=('zhiyue-juan1-yw.html', '只看原文？从卷一原文读起，左侧目录可以按人直达 →'),
)

HUBCSS = r'''
.hub{display:grid;grid-template-columns:repeat(var(--n,3),1fr);gap:14px;margin:6px 0 1.2em}
.also{margin:0 0 2.6em;font-size:14px}.also a{color:var(--c)}
.hub a{display:flex;flex-direction:column;gap:8px;padding:20px 20px 18px;border:1px solid var(--line);border-top:3px solid var(--c);
  border-radius:4px;background:var(--sand);color:var(--ink);text-decoration:none}
.hub a:hover{border-color:var(--c)}
.hub b{font-family:var(--serif);font-weight:500;font-size:19px;color:var(--head);line-height:1.45}
.hub i{font-style:normal;font-size:12px;color:var(--soft);letter-spacing:.06em}
.hub small{font-size:13.5px;line-height:1.7;color:var(--soft)}
.hub .go{margin-top:auto;font-size:13px;color:var(--c)}
.rd .intro p{margin:0 0 1.1em}
@media (max-width:720px){.hub{grid-template-columns:1fr}}
.pairs{--y:#8f5f28;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:26px 14px;margin:18px 0 2.6em}
.pr{display:grid;grid-template-rows:subgrid;grid-row:span 2;gap:0;border:1px solid var(--line);border-radius:4px;overflow:hidden}
.pr a{display:flex;flex-direction:column;gap:8px;border:0;padding:16px 18px 14px;color:var(--ink);text-decoration:none}
.pr .jy{border-top:4px solid var(--c);background:#fbf0e8}
.pr .yw{border-top:4px solid var(--y);background:#faf0dc;gap:4px}
.pr .ys{display:flex;flex-direction:column;background:#faf0dc}
.pr .yw+.yw{border-top:1px solid #e8d8b8}
.pr i,.key i{align-self:flex-start;font-style:normal;font-size:12px;line-height:1.6;letter-spacing:.08em;padding:0 9px;border-radius:3px;background:var(--c);color:#FFFEF2}
.pr .yw i,.key .y{background:var(--y,#8f5f28)}
.key i{align-self:center}
.pr b{font-family:var(--serif);font-weight:500;font-size:19px;color:var(--head);line-height:1.45}
.pr .yw b{font-size:16.5px}
.pr small{font-size:13.5px;line-height:1.7;color:var(--soft)}
.pr .go{margin-top:auto;font-size:13px;color:var(--c)}
.pr .yw .go{margin-top:0;color:var(--y)}
.pr a:hover b,.pr a:focus-visible b{text-decoration:underline;text-underline-offset:4px;text-decoration-thickness:1px}
.key{display:flex;flex-wrap:wrap;align-items:center;gap:6px 10px;margin:4px 0 0;font-size:14px;color:var(--soft)}
.key a{margin-left:auto;color:var(--c)}
@media (max-width:720px){.pairs{grid-template-columns:1fr;gap:20px}.key a{margin-left:0;flex-basis:100%}}
'''


def splitter(slug, s):
    """拆页用哪个适配：茶边细读一类 split_cha，另有配置的 split_gen，永嘉集 split"""
    if SPC.is_cha(s):
        return SPC
    if slug in SPG.CFG:
        return SPG
    return SP


def side1(s, slug, apx):
    """没拆页的宗门讲义：原稿目录 → 左侧目录（side.py），页内锚点；有原文附录的最后加一项"""
    cfg = SIDE1[slug]
    m = re.search(cfg['toc'], s)
    if not m:
        print(f'{slug}: 找不到原稿目录，不加左侧目录')
        return s
    toc = s[m.start():SPG._end(s, m.start())]
    links = [(h, _txt(t)) for h, t in re.findall(r'<a\b[^>]*href="#([^"]+)"[^>]*>(.*?)</a>', toc, re.S)]
    grp = {}  # 锚点 → 组名
    if cfg.get('grp'):
        cur = None
        for x in re.finditer(cfg['grp'] + r'(.*?)</h3>|href="#([^"]+)"', s, re.S):
            if x.group(2) is None:
                cur = _txt(re.sub(r'<(span|small)\b.*?</\1>', '', x.group(1), flags=re.S))
            elif cur:
                grp.setdefault(x.group(2), cur)
    groups = [dict(t=None, items=[])]
    for h, t in links:
        k, tt = SD.kt(t)
        n = re.match(r'([一二三四五六七八九十]+)\s*·\s*(.+)$', t)
        if cfg.get('num') and n:
            k, tt = f'第{n.group(1)}{cfg["num"]}', n.group(2)
        g = grp.get(h)
        if g and g != groups[-1].get('t'):
            groups.append(dict(t=g, items=[]))
        groups[-1]['items'].append(dict(href=f'#{h}', k=k, t=tt))
    if apx:
        groups.append(dict(t='附录', items=[dict(href='#x-apx', k='原文', t='本书原文')]))
    s = s.replace('</head>', SD.HEAD + f'<style id="x-side1">{cfg["hide"]}</style></head>', 1)
    b = re.search(r'<body[^>]*>', s).end()
    return s[:b] + '<!--nav-->' + SD.render(groups, slug) + '<!--/nav-->' + s[b:]


def cnum(n):
    d = '零一二三四五六七八九'
    if n < 10:
        return d[n]
    t, u = divmod(n, 10)
    return (d[t] if t > 1 else '') + '十' + (d[u] if u else '')


def pairs_html(h):
    """讲义、原文分两色：一篇一格，上面讲义，下面对应的原文。没生成的原文页（样站）不列。"""
    def yw(t, u):
        return f'<a class="yw" href="{E(u)}"><i>原文</i><b>{E(t)}</b><span class="go">读原文 →</span></a>'
    out = ''
    for t, d, u, ys in h['pairs']:
        ys = [x for x in ys if not x[1].startswith('../r/') or os.path.exists(os.path.join(sys.argv[3], x[1][3:]))]
        out += (f'<section class="pr"><a class="jy" href="{E(u)}"><i>讲义</i><b>{E(t)}</b><small>{E(d)}</small><span class="go">读讲义 →</span></a>'
                f'<div class="ys">{"".join(yw(*x) for x in ys)}</div></section>')
    return (f'<p class="key"><i>讲义</i>在上，<i class="y">原文</i>在下，一篇一格。<a href="{E(h["first"][0])}">{E(h["first"][1])}</a></p>'
            f'<div class="pairs">{out}</div>')


def hub_page(slug, title, g, parts, go=None, chips=None):
    h = dict(HUB[slug])
    if go:
        h['go'] = go
    if chips:
        h['chips'] = chips
    if h.get('chips0'):
        h['chips'] = h['chips0']
    c = COLOR[g]
    book = h.get('name') or title.split(' · ')[0]  # 一页收了不止一部书的，用人名
    cards = ''.join(f'<a href="{E(u)}"><i>{E(tag)}</i><b>{E(t)}</b><small>{E(d)}</small><span class="go">进去 →</span></a>'
                    for u, t, tag, d in h['go'])
    intro = ''.join(f'<p>{E(x)}</p>' for x in h['intro'])
    return f'''<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(book)} · 茶边读经</title>
<meta name="x-parts" content="{parts}"><meta name="x-hub" content="1">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>{FONT}
<style>{RCSS}{SETCSS}{HUBCSS}</style></head>
<body style="--c:{c}">
<nav class="bar"><a class="nm" href="../index.html">茶边读经</a><a href="../{GROUP_A[g]}">{E(g)}</a><a href="../index.html#map">目录地图</a></nav>
<header class="ph"><div class="in">
<p class="kick"><a href="../{GROUP_A[g]}">{E(h['kick'])}</a></p>
<h1>{E(book)}<small>{E(h['sub'])}</small></h1>
<div class="chips">{''.join(f'<span{" class=f" if i == 0 else ""}>{E(x)}</span>' for i, x in enumerate(h['chips']))}<span class="s">AI 初稿</span></div>
</div></header>
<main class="rd">
<h2 class="sh">简介</h2>
<div class="intro">{intro}</div>
<h2 class="sh">从这里进去</h2>
{pairs_html(h) if h.get('pairs') else f'<div class="hub" style="--n:{min(len(h["go"]), 3)}">{cards}</div>'}
{f'<p class="also"><a href="{E(h["also"][0])}">{E(h["also"][1])}</a></p>' if h.get('also') else ''}
</main>
<footer class="ft"><p>讲义由 AI 生成，是 AI 初稿，未经逐字校订。引文以 CBETA 为准。茶边读经（暂名）· 个人读书笔记，不是讲经说法。</p></footer>
</body></html>'''


def set_page(k, rows):
    book, _, g, desc = SETS[k]
    c = COLOR[g]
    lessons = [r for r in rows if r['sort'][0] == 1]
    books = [r for r in rows if r['sort'][0] == 0]
    napx = sum(r['npc'] for r in rows)

    word = '卷' if k in DZ_OF else '讲'

    def li(r):
        if k in DZ_OF:
            tag = f'<a href="../r/{DZ_OF[k].format(r["sort"][1])}.html">原文 · 白话对照</a>'
            return f'<li><a href="{r["slug"]}.html">{E(r["title"])}</a><span class="tg">{tag}</span><small>{E(r["sub"])}</small></li>'
        tag = (f'附原文 {r["npc"]} 篇' if r['npc'] else ('原文见阅读底本' if r['set'] == 'yuanjue' and r['sort'][0] == 1 else ''))
        sub = f'<small>{E(r["sub"][:90])}</small>' if r['sub'] else ''
        return f'<li><a href="{r["slug"]}.html">{E(r["title"])}</a>{f"<span class=tg>{tag}</span>" if tag else ""}{sub}</li>'

    chips = f'<span class="f">讲义 {len(lessons)} {word}</span>' + (f'<span>全书 {len(books)} 篇</span>' if books else '') + \
            (f'<span>附原文 {napx} 篇</span>' if napx else '') + '<span class="s">AI 初稿</span>'
    return f'''<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(book)} · 讲义 · 茶边读经</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>{FONT}
<style>{RCSS}{SETCSS}</style></head>
<body style="--c:{c}">
<nav class="bar"><a class="nm" href="../index.html">茶边读经</a><a href="../{GROUP_A[g]}">{E(g)}</a><a href="../index.html#map">目录地图</a></nav>
<header class="ph"><div class="in">
<p class="kick"><a href="../{GROUP_A[g]}">{E(g)}</a></p>
<h1>{E(book)}<small>讲义</small></h1>
<p style="margin:18px 0 0;color:var(--soft);font-size:15px">{E(desc)}</p>
<div class="chips">{chips}</div>
</div></header>
<main class="rd">
{f'<h2 class="sh">全书</h2><ol class="ls">' + ''.join(li(r) for r in books) + '</ol>' if books else ''}
<h2 class="sh">逐{word}</h2><ol class="ls">{''.join(li(r) for r in lessons)}</ol>
</main>
<footer class="ft"><p>讲义由 AI 生成，是 AI 初稿，未经逐字校订。{"" if k in DZ_OF else "附录原文取自“现代阅读版”，"}引文以 CBETA 为准。茶边读经（暂名）· 个人读书笔记，不是讲经说法。</p></footer>
</body></html>'''


def link_dz(OUT, k, rows):
    """原文白话对照页 r/ 上补一枚『本卷讲义』，和讲义按卷互相链"""
    n = 0
    for r in rows:
        p = os.path.join(OUT, 'r', DZ_OF[k].format(r['sort'][1]) + '.html')
        if not os.path.exists(p):
            print(f'{r["slug"]}: 没有对照页 {os.path.basename(p)}')
            continue
        s = open(p, encoding='utf-8').read()
        a = f'<a class="jy" href="../a/{r["slug"]}.html">本卷讲义 →</a>'
        s = re.sub(r'<a class="jy" .*?</a>', '', s)
        s, c = re.subn(r'(<div class="chips">.*?)(</div>)', lambda m: m.group(1) + a + m.group(2), s, count=1, flags=re.S)
        n += c
        open(p, 'w', encoding='utf-8').write(s)
    print(f'{k}: {n} 个对照页补上讲义链接')


def main():
    H, F, OUT = sys.argv[1:4]
    os.makedirs(os.path.join(OUT, 'a'), exist_ok=True)
    rels = sorted(os.path.relpath(os.path.join(r, n), H) for r, _, fs in os.walk(H) for n in fs if n.endswith('.html'))
    metas = {rel: meta(rel) for rel in rels}
    rels = [r for r in rels if metas[r][1] not in HOLD]
    metas = {r: metas[r] for r in rels}
    slugs = {rel: m[0] for rel, m in metas.items()}
    dup = [s for s in set(slugs.values()) if list(slugs.values()).count(s) > 1]
    assert not dup, dup
    for rel in rels:
        if slugs[rel] in SPLIT:
            raw = open(os.path.join(H, rel), encoding='utf-8').read()
            if splitter(slugs[rel], raw) is not SP and not any(
                    os.path.exists(os.path.join(F, it['f'])) for it in pair(H, F, rel)):
                print(f'{slugs[rel]}: 原文没进仓库，不拆页，整本一页')  # 这类拆法要把原文单独成页
                SPLIT.discard(slugs[rel])
                continue
            SPLIT_MAP[slugs[rel]] = splitter(slugs[rel], raw).idmap(raw, slugs[rel])
    rows = []
    for rel in rels:
        slug, k, title, g, sort = metas[rel]
        s = open(os.path.join(H, rel), encoding='utf-8', errors='replace').read()
        items = [] if slug in OWN_YW or k in DZ_OF else pair(H, F, rel)  # 永嘉集、指月录讲义自带全书原文，单独成页，不另附
        miss = [it['f'] for it in items if not os.path.exists(os.path.join(F, it['f']))]
        if miss:  # 按上架清单没拷进仓库的原文（如佛法要领）：讲义照出，不附这些原文
            print(f'{slug}: 找不到 {len(miss)} 篇原文，不附：{miss[0]}' + (' 等' if len(miss) > 1 else ''))
            items = [it for it in items if it['f'] not in miss]
        c = COLOR[g]
        pcs, total, cut = [], 0, False
        apx_ids = {}
        for i, it in enumerate(items, 1):
            h, n, ct = piece(i, it, F)
            pcs.append(h)
            total += n
            cut |= ct
            apx_ids.setdefault(os.path.basename(it['f']), f'x{i}')
        stat = dict(art=0, art_drop=0, html=0, html_drop=0, md_apx=0, md_drop=0, other=0)
        s = relink(s, rel, slugs, apx_ids, stat)
        # 原稿的小毛病：pandoc 生成的乱码标题块（正文另有 h1）；正文里裸写的 claude.ai 链接（私人 artifact，站外打不开）
        s = re.sub(r'<header id="title-block-header">\s*<h1 class="title">[^<]*\ufffd[^<]*</h1>\s*</header>\s*', '', s)
        s = re.sub(r'[：:]?\s*https://claude\.ai/artifact/[A-Za-z0-9]+', '（未收入本站）', s)
        s = re.sub(r'<link\b[^>]*cdn\.jsdelivr\.net[^>]*>\s*', '', s)  # 站外字体（宗镜录卷四十三的霞鹜文楷屏幕版），退回系统楷体
        if pcs:
            tail = appendix(pcs, total, cut, c)
        elif k == 'yuanjue' and sort[0] == 1:
            tail = note_only('本讲所讲的《圆觉经直解》原文，见本套的 <a href="yuanjue-text.html">阅读底本</a>。', c)
        elif k in DZ_OF:  # 前后卷
            same = sorted((metas[x][4][-1], metas[x][0], metas[x][2]) for x in rels if metas[x][1] == k)
            j = [x[1] for x in same].index(slug)
            a, b = same[j - 1] if j else None, same[j + 1] if j + 1 < len(same) else None
            tail = ('<!--nav--><nav class="x-jn" aria-label="前后卷">'
                    + (f'<a href="{a[1]}.html">← {E(a[2].split(" · ")[0])}</a>' if a else '<span></span>')
                    + f'<a href="{k}.html">《{E(SETS[k][0])}》讲义目录</a>'
                    + (f'<a href="{b[1]}.html">{E(b[2].split(" · ")[0])} →</a>' if b else '<span></span>') + '</nav><!--/nav-->')
        else:
            tail = ''
        book = SETS[k][0] if k else None
        full = f'{book} · {title}' if k else title
        crumbs = (f'<a href="../index.html#map">目录地图</a> / <a href="../{GROUP_A[g]}">{E(g)}</a>'
                  + (f' / <a href="{k}.html">{E(book)}</a>' if k else '') + f' / {E(title)}')
        bar = ('<div id="x-bar"><a class="nm" href="../index.html">茶边读经</a>'
               f'<span class="bc">{crumbs}</span>'
               + ('<a class="ax" href="#x-apx">原文附录 ↓</a>' if pcs else '')
               + (f'<a class="ax" href="../r/{DZ_OF[k].format(sort[1])}.html">原文 · 白话对照</a>' if k in DZ_OF else '')
               + '<span class="st">AI 初稿</span></div>')
        if slug in SPZ.SLUGS:  # 指月录五册：本册首页就是 slug.html；总入口最后另出
            for pg, t, doc, cnt in SPZ.split(s, slug, title):
                cr = (f'<a href="../index.html#map">目录地图</a> / <a href="../{GROUP_A[g]}">{E(g)}</a> / <a href="{SPZ.BOOK}.html">指月录</a>'
                      + (f' / {E(t)}' if pg == slug else f' / <a href="{slug}.html">{SPZ.VOLS[SPZ.SLUGS.index(slug)][0]}</a> / {E(t)}'))
                b = ('<div id="x-bar"><a class="nm" href="../index.html">茶边读经</a>'
                     f'<span class="bc">{cr}</span><span class="st">AI 初稿</span></div>')
                d = wrap(doc, f'指月录 · {t}', b, '')
                open(os.path.join(OUT, 'a', pg + '.html'), 'w', encoding='utf-8').write(d)
                if pg == slug:
                    out = d
        elif slug in SPLIT:
            short = title.split(' · ')[0]
            go = chips = None
            mod = splitter(slug, s)
            if mod is not SP:  # 原文不附在文末，单独成页
                yw, extra, ytot = yw_pages(items, F, slug, c)
                parts = mod.split(s, slug, title, yw, extra)
                nl = sum(1 for p in parts if re.fullmatch(rf'{re.escape(slug)}-\d+', p[0]))
                nh = nl  # 茶边细读一回一页时，页数是回数，讲数另数
                if mod is SPC and SPC.PER == 'hui':
                    nl = len(set(re.findall(r'<section class="lec" id="(l\d+)"', s)))
                ny = len(yw) - (1 if len(yw) > 1 else 0)
                kind = '茶边细读' if mod is SPC else title.split(' · ')[-1]
                go = [(f'{slug}-jiang.html', f'{kind} · {cnum(nl)}讲', '讲义 · AI 初稿',
                       (f'先看课程地图和开场闲话，再一回一页往下读（共{cnum(nh)}回）；词语表、结业各一页。'
                        if SPC.PER == 'hui' else '先看课程地图和开场闲话，再一讲一页往下读；词语表、结业各一页。') if mod is SPC
                       else '先看课程规划，再一讲一页往下读。'),
                      (f'{slug}-yw.html', f'原文 · {yw[0][1]}' if ny == 1 else f'原文 · {cnum(ny)}篇', '原文',
                       f'取自“现代阅读版”，约 {ytot:,} 字，' + ('一页读完。' if ny == 1 else '先看目录，一篇一页。'))]
                chips = [f'讲义 {nl} 讲', f'原文 {ny} 篇' if ny > 1 else f'原文约 {ytot:,} 字']
            else:
                parts = SP.split(s, slug, title)
            for pg, t, doc, cnt in parts:
                cr = (f'<a href="../index.html#map">目录地图</a> / <a href="../{GROUP_A[g]}">{E(g)}</a> / '
                      f'<a href="{slug}.html">{E(short)}</a> / {E(t)}')
                b = ('<div id="x-bar"><a class="nm" href="../index.html">茶边读经</a>'
                     f'<span class="bc">{cr}</span><span class="st">AI 初稿</span></div>')
                d = wrap(doc, f'{short} · {t}', b, '')
                open(os.path.join(OUT, 'a', pg + '.html'), 'w', encoding='utf-8').write(d)
            # 总入口：更新记录数字数时按 x-parts 把讲义各页加上（原文页不算，入口页本身不算）
            out = hub_page(slug, title, g, ' '.join(f'{p}.html' for p, _, _, cnt in parts if cnt), go, chips)
            open(os.path.join(OUT, 'a', slug + '.html'), 'w', encoding='utf-8').write(out)
            print(f'{slug}: 拆成 {len(parts)} 页')
        else:
            if slug in SIDE1:
                s = side1(s, slug, bool(pcs))
            out = externalize(wrap(s, full, bar, TWEAK.get(slug, '') + tail, k in KEEP), os.path.join(OUT, 'a'))
            open(os.path.join(OUT, 'a', slug + '.html'), 'w', encoding='utf-8').write(out)
        rows.append(dict(rel=rel, slug=slug, set=k, title=title, full=full, group=g, sort=sort, npc=len(pcs),
                         apx=total, size=len(out.encode()), sub=subtitle(s, k, sort[0] == 1, sort[-1]), stat=stat))
    for k in SETS:
        if k in HOLD:
            continue
        rs = sorted([r for r in rows if r['set'] == k], key=lambda r: r['sort'])
        open(os.path.join(OUT, 'a', k + '.html'), 'w', encoding='utf-8').write(set_page(k, rs))
        if k in DZ_OF:
            link_dz(OUT, k, rs)
    zy = [r for r in rows if r['slug'] in SPZ.SLUGS]
    if zy:  # 指月录茶边细读的总入口：简介 + 五册
        go = [(f'{p}.html', f'{v[0]} · {v[1]}', f'讲义 · {v[3]}', v[2]) for p, v in zip(SPZ.SLUGS, SPZ.VOLS)]
        out = hub_page(SPZ.BOOK, '指月录', '宗门', '', go, ['茶边细读', '讲义五册 152 讲', '附五卷原文'])
        open(os.path.join(OUT, 'a', SPZ.BOOK + '.html'), 'w', encoding='utf-8').write(out)
    # 报告
    tot = {}
    for r in rows:
        for a, b in r['stat'].items():
            tot[a] = tot.get(a, 0) + b
        print(f"{r['slug']:18} {r['size']/1024:8.0f}K  原文{r['npc']:3}篇 {r['apx']:>8,}字  {r['full']}")
    print('讲义', len(rows), '篇；有附录', sum(1 for r in rows if r['npc']), '篇；附原文', sum(r['npc'] for r in rows), '篇；链接', tot)
    print('总大小', f"{sum(r['size'] for r in rows)/1e6:.1f} MB")
    import json
    json.dump([{k2: v for k2, v in r.items() if k2 != 'stat'} for r in rows], open(os.path.join(OUT, 'a-index.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, indent=0)


if __name__ == '__main__':
    main()
