# 提示词页：python3 -I gen_prompts.py out [--preview] [--md 路径]
# 正式构建：在 gen_index.py 之后跑，生成 out/prompts.html，样式用 out/site.css。
# --preview：把 site.css 内联进页面，顶部标“初稿”，可以单独打开看。
# --md：同时导出一份纯文本 md，方便改稿。
import html, sys, os
E = html.escape
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1]
PREVIEW = "--preview" in sys.argv
MD = sys.argv[sys.argv.index("--md") + 1] if "--md" in sys.argv else None

TAG = "读经时反复用的几段提示词，分两条路排好，可以直接复制。"
INTRO = [
    "这一页收的是我读经时反复用的几段提示词。它们是我一次次对 AI 说话磨出来的：最早都是口述，啰嗦，同一个意思常要说好几遍；后来把常用的部分收拢，去掉道理，只留下要 AI 做的事。",
    "一篇文章走两条路之一。有现成材料的，先用「找全」把讲过的地方都翻出来，再看想写什么：讲一句话背后的道理，用「通义」；把一个人、一件事的来龙去脉串成故事，用「纪事」。没有现成材料的短篇原典，用「精读」，由 AI 完全发挥，一段一段带着读；想直接出讲义，用拼好的「茶边细读」。",
    "「语言风格」和「读者层次」贯穿始终：选定之后，接在每一段提示词后面。每篇文末写的“提示词：找全 → 通义”，指的就是这一页的段落。",
    "【】里的地方，换成你自己的题目和资料就能用。",
]

# 任务提示词
TASKS = [
    dict(id="zhaoquan", name="找全", sub="穷尽式检索，滚雪球",
         use="有现成材料时的第一步。想知道一句话、一则公案或一个法门，在一个人的全部讲记里出现过几次，每次是在什么场合、对谁说的。",
         text="""你是一位严谨的文献检索与国学资料整理专家。请在【资料库】里，把所有讲到【关键词】的地方全部找出来。

1. 先按关键词搜第一遍，把搜到的每一段都读一遍。
2. 从这些段落里挑出新线索：别称、简称、相关人物，还有没点名、其实在讲同一件事的句子。
3. 拿新线索搜第二遍、第三遍，直到搜不出新段落为止。哪怕只有一句话提到，也要收进来。
4. 线索不够时，可以上网查这件事的来龙去脉，补充关键词；但摘录只取自【资料库】。
5. 每一处都联系上下文，交代当时的情境：他在对谁说、在讲什么、为什么说到这里。

输出：逐条列出，不省略、不合并。每条按【出处】+【完整原文摘录】+【上下文】来写。最后附上每一轮用过的关键词。""",
         note="只搜一遍关键词，总会漏掉没点名、却在讲同一件事的段落，所以要一轮一轮滚下去。",
         ex="南师讲记里永嘉禅师的“般若、解脱、法身”三句义；“坦然而住”这个法门；夹山的“目前无法，意在目前，不是目前法，非耳目之所到”；临济的公案和开示。"),
    dict(id="tongyi", name="通义", sub="一句话的道理，思想类",
         use="接在「找全」后面。同一句话他在不同场合讲过，每次落脚的道理不全一样，要把这些含义合起来讲透。",
         text="""关于【某句话 / 某个概念】，相关材料已经找全，附在下面。

1. 逐条读完。每一处先弄清当时的情境：他面对的是谁，想解决什么问题，所以这句话在那里是这层意思。
2. 尽量顺着原文、从原文的思想出发去解释，不做干巴巴的名词解释。
3. 各个场合下的讲法都要覆盖到，一个角度也不落。
4. 用你自己的话，把这些角度揉成一篇逻辑顺畅、层层递进的完整讲解，让我顺着读下来，就能把它的立体含义全部打通。""",
         note="", ex="南师讲记里的永嘉三句义：先「找全」，再「通义」。"),
    dict(id="jishi", name="纪事", sub="一个人、一件事的故事，叙事类",
         use="接在「找全」后面。同一个故事，比如一则公案、一段亲身经历，他在不同场合讲过好几次，说法略有出入，要把它们串成一篇有来龙去脉的叙事。",
         text="""请通读全文，只在这些材料里研究，不另外搜索。【某则公案 / 某段经历】他在不同地方、不同场合讲过好几次，每次说法略有出入，借它讲的道理也不一样。

1. 把所有讲法全部汇到一起，先理清故事本身：人物、时间、地点、起因、经过、结果。各处说法对不上的，并列写出，注明出处。
2. 按时间或情节的顺序，写成一篇有叙事性的文章。
3. 开头：先交代这个故事在他整个思想里的位置。
4. 中间：顺着情节展开，把他在各个场合借这个故事说的话，放回故事里相应的地方。专业术语保留，道理要讲明白。
5. 结尾：点出他为什么在不同场合各有侧重，背后一以贯之的是什么。""",
         note="", ex=""),
    dict(id="jingdu", name="精读", sub="没有现成材料，由 AI 带读一篇原典",
         use="和「找全」并列的另一条路。一篇短而要紧的原典，手边没有现成的讲记可以参考，由 AI 完全发挥，一段一段带着读。",
         text="""接下来你当我的老师，带我细细研读【篇名】。这一篇特别重要，请你主动带着我学。

1. 先画一张总图：讲清这一篇的核心主旨和整体脉络。
2. 再按逻辑分段带读。每一段都按这个顺序：先给原文；再把里面的专门名词用大白话讲透；接着深挖义理；最后点一下它和前后文怎么衔接。
3. 每讲完一个重点板块，提醒我下一块该盯住哪个难点。
4. 每一节都要讲详细、讲透。篇幅或上下文不够时，主动提出分几次、几轮完成。
5. 先列出分讲的规划，再按规划生成 html 文档。""",
         note="", ex="《永嘉集》第九。"),
    dict(id="chabian", name="茶边细读", sub="精读的成套版：带上围炉夜话的口吻，直接出讲义",
         use="把「精读」和「围炉夜话」拼好的一整段，复制过去就能用。像在茶桌边听老师讲，一讲一讲细细读完一篇原典，每讲出一份 html 讲义。",
         text="""接下来你当我的老师，带我细细研读【篇名】。这一篇特别重要，请你主动带着我学。

讲的口吻：别端着架子写论文。就像一位懂行的老师坐在我对面，边喝茶边聊，用自然、流畅、有温度的口语讲，把道理揉碎了说，听起来要连贯、过瘾。

1. 先画一张总图：讲清这一篇的核心主旨和整体脉络，再列出分几讲、每讲讲到哪里。
2. 按规划一讲一讲带读。每一段都按这个顺序：先给原文；再把里面的专门名词用大白话讲透；接着深挖义理；最后点一下它和前后文怎么衔接。
3. 每讲完一个重点板块，提醒我下一块该盯住哪个难点。
4. 每一节都要讲详细、说透，不赶进度。篇幅或上下文不够时，主动提出分几次、几轮完成。
5. 版式：原文像刻本一样单独排，白话另起，批注放在旁边。
6. 按这个标准完成你的规划，每一讲生成一份 html 文档。""",
         note="", ex="禅宗语录的茶边细读讲义：二祖慧可、马祖、临济、洞山、曹山、云门。"),
]

# 语言风格：名, 适合, 正文
STYLES = [
    ("克制思辨", "深度的思想梳理、议论文章",
     "语言克制、精准，有思辨的深度；专业术语保留，但不要堆砌学术黑话，更不要写成心灵鸡汤或说教口吻。"),
    ("围炉夜话", "多视角讲透一个概念、带读原典",
     "别端着架子写论文。就像一位懂行的老师坐在我对面，边喝茶边聊，用自然、流畅、有温度的口语讲，把道理揉碎了说，听起来要连贯、过瘾。"),
    ("考据档案", "同一件事几种说法的比对、拼年谱",
     "绝对客观、冷静，像写史料档案。有一说一，只摆事实和文本证据，不加个人评价，不抒情，不过度引申。"),
    ("硬核拆解", "画思想底图、拆解复杂的法门",
     "别说废话，直接上干货。用现代人容易理解的逻辑框架和思维模型来拆解，信息密度要高，句子利落，让人一眼看清里面的因果和结构。"),
    ("通俗白话", "把极难读的古文、禅宗公案讲成大众读物",
     "用最接地气的现代白话来讲。碰到难懂的佛学名词，顺手拿日常生活里的例子打个比方；但核心义理不能跑偏。"),
    ("犀利机锋", "专讲临济、夹山这一类公案",
     "文字简短、利落，直指核心。不绕弯子，也不做温吞水式的总结，保留一点禅门原本那种一针见血、破人执着的锋芒。"),
]

# 读者层次：名, 写给, 正文
LEVELS = [
    ("入门", "没读过古书的朋友",
     "读者没读过古书，也不熟悉佛学名词。专门名词第一次出现就要解释；引了原文，紧跟着给白话；少用典故，用到就交代来历。"),
    ("进阶", "有一定传统文化基础的读者",
     "读者有一定传统文化基础，读得懂浅近的文言，知道常见的佛学名词。常见名相不必解释，专门的名相点一句就够；原文直接引，难句再串讲。"),
    ("深研", "熟悉经论、想看各家异说的读者",
     "读者熟悉经论名相，读过原典和一些注疏。基本名相不用解释，直接进入义理辨析；可以引注疏、比较各家的读法，标出异说和存疑的地方。"),
]

META = [("提示词", "找全 → 通义"), ("语言风格", "围炉夜话"), ("读者层次", "进阶"),
        ("模型", "Claude Opus 5.5，最高推理档"), ("生成时间", "2026 年 ×× 月 ×× 日"), ("消耗", "约 ×× 万 token")]
META_NOTE = "上面是格式示例，不是某一篇的实际记录。示例下面再附这一篇实际发给 AI 的全文，【】都已填好。"

APPX = [
    dict(id="lixiang", no="附一", name="立项", sub="整理一位前人的全部著作",
         use="这一段不是读某一篇用的，而是立一件更大的事：借 AI 把一位前人的全部著作整理成年谱和思想脉络。我当初是为南师的讲记写的。",
         text="""我想借 AI 的力量，把【某位前人】留下的庞杂著作系统整理一遍，理出他完整的思想脉络。主要做两件事：

一、拼一部精细的年谱。他在不同场合零散讲过自己的经历和见闻，同一件事常讲好几次，说法略有出入。把这些全部归位，还原当时的时间、地点、背景，以及他那时的感悟和成长。
二、把他的思想主线挖全。凭记忆随口只能说出几条，我要把所有重要的主线都系统地列出来。

请分两步：
1. 放开手脚去全网搜：不只看网页，各大社区平台、学术圈、开源项目都去翻，看有没有人已经用 AI 做过类似的事，比如整理名人全集、梳理思想脉络。
2. 不管网上有没有现成的，都结合现在的技术，设计一套能落地的整理方案：面对这么零散的材料，怎么一步步清洗、归档、比对，最后把年谱和思想脉络做出来。"""),
    dict(id="jingjian", no="附二", name="精简", sub="提示词写长了的时候",
         use="提示词写长了，可以接上这一句，让 AI 帮着精简：",
         text="去掉所有目标、原则和标准，只保留精准的执行动作。"),
]

# ---------------- html ----------------
def ptbox(text, cls="pbox"):
    return (f'<div class="{cls}"><div class="pbh"><span>提示词</span>'
            f'<button class="cp" type="button">复制</button></div><p class="pt">{E(text)}</p></div>')

def task_sec(t, sand=False):
    note = f'<p class="nt">{E(t["note"])}</p>' if t["note"] else ""
    ex = f'<p class="ex"><b>用过的题目</b>　{E(t["ex"])}</p>' if t["ex"] else ""
    return f'''<section id="{t["id"]}" class="band{" sand" if sand else ""}"><div class="pr">
 <h2>{E(t["name"])}</h2><p class="sb">{E(t["sub"])}</p>
 <p class="use">{E(t["use"])}</p>
 {ptbox(t["text"])}
 {note}{ex}
</div></section>
'''

def cards(rows, label, cls):
    return f'<div class="{cls}">' + "".join(
        f'<div><b>{E(n)}</b><small>{label}：{E(f)}</small><p class="pt">{E(t)}</p>'
        f'<button class="cp" type="button">复制</button></div>' for n, f, t in rows) + '</div>'

def box(href, name, small):
    return f'<a href="{href}"><b>{name}</b><small>{small}</small></a>'
flow = ('<div class="flow">'
        '<div class="lane"><span class="ln">有现成材料</span>'
        + box("#zhaoquan", "找全", "把讲过的地方翻出来") + '<i aria-hidden="true">→</i>'
        '<span class="or">' + box("#tongyi", "通义", "一句话的道理 · 思想类")
        + box("#jishi", "纪事", "一个人的故事 · 叙事类") + '</span></div>'
        '<div class="lane"><span class="ln">没有现成材料</span>'
        + box("#jingdu", "精读", "AI 带读一篇原典") + '<span class="kit">成套版</span>'
        + box("#chabian", "茶边细读", "精读＋围炉夜话，出讲义").replace('<a ', '<a class="kb" ', 1) + '</div>'
        '<div class="thru"><span><a href="#fengge">语言风格</a>　·　<a href="#cengci">读者层次</a></span>'
        '<small>贯穿始终，接在每一段提示词后面</small></div>'
        '</div>')

appx = "".join(f'''<article id="{a["id"]}">
  <p class="an">{E(a["no"])}</p><h3>{E(a["name"])}</h3><p class="as">{E(a["sub"])}</p>
  <p class="au">{E(a["use"])}</p>
  {ptbox(a["text"], "pbox sm")}
 </article>''' for a in APPX)
meta = "".join(f'<dt>{E(a)}</dt><dd>{E(b)}</dd>' for a, b in META)

PRCSS = r'''
.ph{max-width:900px;margin:0 auto}
.ph h1{font-family:var(--serif);font-weight:500;color:var(--head);font-size:clamp(34px,4.8vw,48px);letter-spacing:.14em;margin:0;line-height:1.25}
.ph .tag{max-width:680px}
.flow{display:grid;gap:14px;margin:40px 0 0;padding:24px 0 0;border-top:1px solid var(--line)}
.lane{display:flex;align-items:center;gap:10px 14px}
.ln{flex:none;width:7em;font-size:13px;color:var(--soft);letter-spacing:.06em}
.flow a{display:block;border:1px solid var(--line);background:var(--bg);padding:10px 18px 11px;transition:border-color .25s}
.lane>a,.flow .or>a{width:12.5em}
.flow a:hover,.flow a:focus-visible{border-color:var(--head)}
.flow b{display:block;font-family:var(--serif);font-weight:500;font-size:19px;color:var(--head);letter-spacing:.1em;line-height:1.5}
.flow small{display:block;font-size:13px;color:var(--soft);line-height:1.5}
.flow .or{display:flex;flex-direction:column;gap:8px}
.flow i{font-style:normal;color:#9a968b;font-size:20px}
.kit{font-size:12.5px;color:#945C26;letter-spacing:.1em;padding:0 2px}
.flow a.kb{border-style:dashed;border-color:#b9b5a7}
.thru{display:flex;flex-wrap:wrap;align-items:baseline;gap:4px 22px;background:var(--head);color:var(--bg);padding:12px 18px;margin-top:4px}
.thru a{display:inline;border:0;background:none;padding:0;color:var(--bg);font-family:var(--serif);font-size:18px;letter-spacing:.1em;text-decoration:underline;text-decoration-color:rgba(255,254,242,.35);text-underline-offset:5px}
.thru a:hover,.thru a:focus-visible{text-decoration-color:var(--bg)}
.thru small{display:inline;color:#cfcbbd;font-size:13.5px}
.pr{max-width:900px;margin:0 auto}
.pr h2{font-size:28px;margin:0;letter-spacing:.14em;line-height:1.4}
.pr .sb{margin:2px 0 0;color:#945C26;font-family:var(--serif);font-size:16px;letter-spacing:.06em}
.pr .use{margin:18px 0 22px;max-width:720px}
.pr>p.in2{max-width:720px;margin:0 0 1.3em;text-wrap:pretty}
.pr>h2+p.in2{margin-top:22px}
.pbox{background:var(--bg);border:1px solid var(--line);margin:0 0 18px}
.sand .pbox{border-color:#d3d0c3}
.pbh{display:flex;justify-content:space-between;align-items:center;gap:12px;padding:6px 8px 6px 22px;border-bottom:1px solid var(--line);font-size:13px;color:var(--soft);letter-spacing:.08em}
.pt{white-space:pre-wrap;font-family:var(--serif);font-size:16.5px;line-height:1.95;color:var(--head);margin:0;padding:20px 22px 22px;overflow-wrap:anywhere}
.cp{font:13px/1 var(--sans);letter-spacing:.06em;border:1px solid var(--head);background:transparent;color:var(--head);border-radius:99px;padding:0 16px;min-height:36px;cursor:pointer;transition:background .25s,color .25s}
.cp:hover,.cp:focus-visible{background:var(--head);color:var(--bg)}
.cp:focus-visible{outline:2px solid var(--head);outline-offset:2px}
.nt{font-size:15px;color:var(--soft);margin:0 0 10px;line-height:1.8}
.ex{font-size:15px;color:var(--soft);margin:0;line-height:1.8}
.ex b{color:var(--head);font-weight:600;letter-spacing:.06em}
.cards{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px;margin:26px 0 0}
.cards.c3{grid-template-columns:repeat(3,minmax(0,1fr))}
.cards>div{background:var(--sand);padding:20px 22px 18px;display:flex;flex-direction:column}
.sand .cards>div{background:var(--bg)}
.cards b{font-family:var(--serif);font-weight:500;font-size:20px;color:var(--head);letter-spacing:.12em}
.cards small{font-size:13.5px;color:#945C26;margin:2px 0 12px;line-height:1.6}
.cards .pt{padding:0;font-size:15.5px;line-height:1.9;flex:1}
.cards .cp{align-self:flex-start;margin-top:16px}
.meta{display:grid;grid-template-columns:auto minmax(0,1fr);gap:8px 26px;margin:22px 0 10px;padding:20px 24px;background:var(--bg);border:1px solid var(--line);font-size:15.5px;line-height:1.7;max-width:560px}
.meta dt{color:var(--soft);white-space:nowrap}
.meta dd{margin:0;color:var(--head);font-family:var(--serif)}
.fn{font-size:13.5px;color:var(--soft);margin:0;line-height:1.7}
/* 附录：小一号，双线起头，两栏并排 */
.apx{background:var(--sand);border-top:3px double #b9b5a7}
.apx .ah{font-family:var(--serif);font-weight:500;font-size:18px;letter-spacing:.4em;color:var(--soft);margin:0 0 4px}
.apx .ad{font-size:14px;color:var(--soft);margin:0 0 26px}
.apg{display:grid;grid-template-columns:minmax(0,1.7fr) minmax(0,1fr);gap:22px 40px;align-items:start}
.apg article{border-top:1px solid #b9b5a7;padding-top:14px}
.apg .an{margin:0;font-size:12.5px;letter-spacing:.2em;color:#945C26}
.apg h3{font-size:20px;margin:2px 0 0;letter-spacing:.12em;line-height:1.4}
.apg .as{margin:0 0 10px;font-size:14px;color:var(--soft)}
.apg .au{font-size:15px;line-height:1.8;margin:0 0 14px;color:var(--ink)}
.pbox.sm{border-style:dashed;border-color:#b9b5a7;background:transparent}
.pbox.sm .pbh{border-bottom-style:dashed;border-color:#b9b5a7;padding-left:16px}
.pbox.sm .pt{font-size:15px;line-height:1.85;padding:14px 16px 16px}
.drafttag{background:#8c3a2b}
@media(max-width:900px){.cards.c3{grid-template-columns:minmax(0,1fr)}.apg{grid-template-columns:minmax(0,1fr)}}
@media(max-width:640px){.cards{grid-template-columns:minmax(0,1fr)}
 .lane{flex-direction:column;align-items:stretch;gap:8px}.ln{width:auto}.lane>a,.flow .or>a{width:auto}.kit{align-self:center}.flow i{align-self:center;transform:rotate(90deg);line-height:1}
 .pt{padding:16px 16px 18px;font-size:16px}.pbh{padding-left:16px}}
'''

JS = r'''<script>{
const sel=el=>{const r=document.createRange();r.selectNodeContents(el);const s=getSelection();s.removeAllRanges();s.addRange(r)};
document.addEventListener('click',e=>{const b=e.target.closest('.cp');if(!b)return;
 const box=b.closest('.pbox,.cards>div');const el=box.querySelector('.pt');
 const done=t=>{b.textContent=t;clearTimeout(b._t);b._t=setTimeout(()=>{b.textContent='复制'},1800)};
 const fall=()=>{sel(el);done('已选中，按 Ctrl+C')};
 try{navigator.clipboard.writeText(el.innerText).then(()=>done('已复制'),fall)}catch(_){fall()}});
}</script>'''

FONT = '<link href="https://fonts.googleapis.com/css2?family=Noto+Serif+SC:wght@500;600&display=swap" rel="stylesheet">'
if PREVIEW:
    src = open(os.path.join(HERE, "gen_index.py"), encoding="utf-8").read()
    css = src[src.index("<style>\n") + 8: src.index("\n</style>")]
    STYLE = f"<style>{css}\n{PRCSS}</style>"
    PROMO = '<div class="promo drafttag">提示词页 · 初稿，还没放进网站</div>'
else:
    STYLE = f'<link rel="stylesheet" href="site.css"><style>{PRCSS}</style>'
    PROMO = '<div class="promo">个人读书笔记，不是讲经说法 · 引文以 CBETA 为准</div>'

page = f'''<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>提示词 · 茶边读经</title>
<meta name="claude:search" content="茶边读经网站的提示词页：读经时反复用的几段 AI 提示词，分两条路排好：有现成材料的“找全”之后接“通义”或“纪事”，没有现成材料的“精读”和它的成套版“茶边细读”；另有贯穿始终的六种语言风格、三档读者层次、文末标注格式和两则附录，每段都能一键复制。米白与沙色底，衬线标题，和网站其他页面同一套样式。也可以叫提示词库、读经方法、AI 读经流程。">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>{FONT}
{STYLE}</head>
<body>
{PROMO}
<div class="navw"><nav class="nav in"><a class="nm" href="index.html">茶边读经</a><a href="index.html#new">本周更新</a><a href="index.html#map">目录地图</a><a href="index.html#preface">写在前面</a><a href="index.html#tech">技术说明</a><a href="#top" aria-current="page" style="color:var(--head)">提示词</a></nav></div>
<section id="top" class="band sand"><div class="ph">
 <p class="kick"><a href="index.html#tech">首页 · 技术说明</a></p>
 <h1>提示词</h1>
 <p class="tag">{E(TAG)}</p>
 {flow}
</div></section>
<section class="band"><div class="pr">
 <h2>怎么用</h2>
 {"".join(f'<p class="in2">{E(p)}</p>' for p in INTRO)}
</div></section>
<hr>
{"".join(task_sec(t, sand=i % 2 == 0) for i, t in enumerate(TASKS))}
<section id="fengge" class="band"><div class="pr">
 <h2>语言风格</h2><p class="sb">贯穿始终，选定一种</p>
 <p class="use">它不改要 AI 做什么，只改文章读起来像什么。选定之后接在每一段提示词后面，一篇文章从头到尾用同一种。</p>
 {cards(STYLES, "适合", "cards")}
</div></section>
<section id="cengci" class="band sand"><div class="pr">
 <h2>读者层次</h2><p class="sb">写给谁看，也贯穿始终</p>
 <p class="use">和语言风格搭着用：风格管怎么说，层次管说多深、哪些要解释。</p>
 {cards(LEVELS, "写给", "cards c3")}
</div></section>
<section id="wenmo" class="band"><div class="pr">
 <h2>文末怎么写</h2><p class="sb">每篇都附</p>
 <p class="use">每篇文章末尾附一小块，写明这一篇走的哪几段、什么风格、写给谁、用的哪个模型。</p>
 <dl class="meta">{meta}</dl>
 <p class="fn">{E(META_NOTE)}</p>
</div></section>
<section id="fulu" class="band apx"><div class="pr">
 <h2 class="ah">附录</h2>
 <p class="ad">不属于上面两条路，但常用到的两段。</p>
 <div class="apg">{appx}</div>
</div></section>
<footer class="band dk"><div class="in">
 <p>茶边读经（暂名）· 个人读书笔记，不是讲经说法。<a href="index.html#map">回到目录地图</a></p>
</div></footer>
{JS}
</body></html>'''
os.makedirs(OUT, exist_ok=True)
open(os.path.join(OUT, "index.html" if PREVIEW else "prompts.html"), "w", encoding="utf-8").write(page)

# ---------------- md ----------------
if MD:
    L = ["# 提示词", "", f"> {TAG}", "", "## 怎么用", ""]
    for p in INTRO: L += [p, ""]
    L += ["```text", "有现成材料：  找全 → 通义（思想类） / 纪事（叙事类）", "没有现成材料：精读（成套版：茶边细读）",
          "贯穿始终：    语言风格 · 读者层次", "```", ""]
    for t in TASKS:
        L += [f"## {t['name']}　{t['sub']}", "", f"**用在**：{t['use']}", "", "```text", t["text"], "```", ""]
        if t["note"]: L += [t["note"], ""]
        if t["ex"]: L += [f"**用过的题目**：{t['ex']}", ""]
    L += ["## 语言风格　贯穿始终，选定一种", "", "它不改要 AI 做什么，只改文章读起来像什么。选定之后接在每一段提示词后面，一篇文章从头到尾用同一种。", ""]
    for n, f, t in STYLES: L += [f"### {n}", "", f"适合：{f}", "", "```text", t, "```", ""]
    L += ["## 读者层次　写给谁看，也贯穿始终", "", "和语言风格搭着用：风格管怎么说，层次管说多深、哪些要解释。", ""]
    for n, f, t in LEVELS: L += [f"### {n}", "", f"写给：{f}", "", "```text", t, "```", ""]
    L += ["## 文末怎么写", "", "每篇文章末尾附一小块，写明这一篇走的哪几段、什么风格、写给谁、用的哪个模型。", ""]
    L += [f"- {a}：{b}" for a, b in META] + ["", META_NOTE, "", "---", "", "## 附录", ""]
    for a in APPX:
        L += [f"### {a['no']}　{a['name']}　{a['sub']}", "", a["use"], "", "```text", a["text"], "```", ""]
    open(MD, "w", encoding="utf-8").write("\n".join(L))
print("ok", "preview" if PREVIEW else "", MD or "")
