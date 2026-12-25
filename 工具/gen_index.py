exec(open(__file__.replace("gen_index.py","gen_data.py"),encoding="utf-8").read())
def mh(t, d=""): return f'<div class="mh"><h3 class="mt">{E(t)}</h3>' + (f'<p>{E(d)}</p>' if d else '') + '</div>'
# 目录地图只留四门（用户 12-15 定）：经（五时图示，每一段点进各时的目录页）、论、宗门、旁通各自成页
def door(id_, nm, sub, desc, href, subs, st, c):
    chips = "".join(f'<a href="{h}">{E(t)}</a>' for t, h in subs)
    return (f'<div class="door" id="{id_}" style="--c:{c}"><div class="dh"><h3><a href="{href}">{E(nm)}</a></h3><small>{E(sub)}</small></div>'
            f'<p class="dd">{E(desc)}</p><div class="dsub">{chips}</div>'
            f'<div class="dst"><span>{st[0]} 部 · {st[1]} 部可读</span><a href="{href}">进入{E(nm)} →</a></div></div>')
_zw = zen_works()
ZEN_ST = (len(_zw) + len(ZONG), sum(1 for _, h, _ in _zw if h) + stats(ZONG)[1])
MAP = ('<div class="doors">'
       '<div class="door jing" id="jing" style="--c:#945C26"><div class="dh"><h3>经</h3><small>依天台五时</small></div>'
       '<p class="gatha">华严最初三七日，阿含十二方等八，二十二年般若谈，法华涅槃共八年。</p>'
       '<p class="dd">长短按说法年数排（华严只有三七日，放大了一点才点得到）。点图上的哪一时，就进哪一时的目录。</p>'
       + timeline() +
       '<p class="fine">归类按天台五时的大致做法。楞伽、楞严、圆觉几部，各家判法不一，这里放在方等；禅经按内容附在阿含时。</p></div>'
       + door("lun", "论", "中观 · 唯识", "中观读龙树与僧肇，唯识读瑜伽行派的论典。", "lun.html",
              [(l["nm"], f'lun.html#{l["id"]}') for l in LUN], stats(i for l in LUN for i in l["items"]), "#a8692f")
       + door("zong", "宗门", "禅宗谱系 · 宗门总论", "按师承从释迦排到五宗，祖师名下挂讲义和原典；后附《宗镜录》等总论。", "zong.html",
              [("禅宗谱系", "zong.html#l-chan"), ("宗门总论", "zong.html#zg")], ZEN_ST, ZC)
       + door("pang", "旁通", "密乘 · 丹道", "汉地显密与藏传诸法；《参同契》《悟真篇》一系的丹经。", "pang.html",
              [(l["nm"], f'pang.html#{l["id"]}') for l in PANG], stats(i for l in PANG for i in l["items"]), "#8a6744")
       + '</div>')
TL = "".join(f'<a class="tile" href="{h}"><span class="ti" style="--img:url(img/t-{i}.png)"><em>{E(n)}</em></span><small>{E(s)}</small></a>' for i,n,s,h in TILES)
NWORK = count(HY) + count(FH) + sum(len(g[1]) for w in WUSHI for g in w["groups"]) + sum(len(l["items"]) for l in LUN + PANG) + len(ZONG) + 29 + 3
PAGE = r'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>茶边读经</title>
<meta name="claude:search" content="一个用 AI 读佛经与祖师语录的个人笔记网站样稿。首页有琥珀深木色淡化马赛克底图上竖排的《金刚经》经句、五时与宗派的马赛克色块入口、按天台五时（华严、阿含、方等、般若、法华涅槃）排经的目录地图和说法年数比例条，论、宗门（禅宗按师承画成谱系树）、旁通（密乘、丹道）另列，华严、法华各有子目录。仿 Aesop 的米白与沙色底。也可以叫读经笔记、佛典导读、经藏目录、五时八教。">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Noto+Serif+SC:wght@500;600&display=swap" rel="stylesheet">
<style>
:root{color-scheme:light;
--bg:#FFFEF2;--sand:#F4F3E8;--ink:#333333;--head:#252525;--soft:#666666;--line:#DCDAD0;--hover:#1A1A1A;
--serif:"Noto Serif SC","Source Han Serif SC","Songti SC","STSong",Georgia,serif;
--sans:-apple-system,BlinkMacSystemFont,"PingFang SC","Hiragino Sans GB","Noto Sans SC","Microsoft YaHei",sans-serif}
:root[data-theme]{color-scheme:light}
*{box-sizing:border-box;min-width:0}
html{background:var(--bg);scroll-padding-top:24px}
body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.85 var(--sans);letter-spacing:.03em;-webkit-font-smoothing:antialiased;text-rendering:optimizeLegibility;overflow-x:clip;-webkit-text-size-adjust:100%}
h1,h2,h3{font-family:var(--serif);color:var(--head);font-weight:500;letter-spacing:.04em}
a{color:var(--head);text-decoration:none;border-bottom:1px solid var(--line);padding-bottom:1px;transition:border-color .25s,color .25s}
a:hover,a:focus-visible{color:var(--hover);border-bottom-color:var(--hover)}
.band{padding:clamp(36px,5vw,72px) max(5vw,20px,env(safe-area-inset-right,0px)) clamp(36px,5vw,72px) max(5vw,20px,env(safe-area-inset-left,0px))}
.in{max-width:1240px;margin:0 auto}
.sand{background:var(--sand)}
.top{padding-top:calc(16px + env(safe-area-inset-top,0px));padding-bottom:clamp(32px,4vw,56px)}
.nav{display:flex;align-items:center;gap:6px 26px;overflow-x:auto;font-size:14px;border-bottom:1px solid var(--line)}
.nav a{flex:none;border:0;color:var(--soft);padding:10px 0}
.nav a:hover,.nav a:focus-visible{color:var(--hover)}
.nav .nm{color:var(--head);margin-right:auto;font-family:var(--serif);font-size:17px;letter-spacing:.14em}
.hero{padding:clamp(44px,8vw,104px) 0 0;max-width:680px}
h1{font-size:clamp(38px,6vw,52px);line-height:1.15;margin:0;letter-spacing:.14em}
.tag{font-family:var(--serif);font-size:clamp(18px,2.2vw,21px);line-height:1.85;margin:24px 0 0;color:var(--ink)}
.note{font-size:13px;color:var(--soft);margin:10px 0 0}
.nums{display:flex;flex-wrap:wrap;gap:10px 52px;margin:44px 0 0;padding:20px 0 0;border-top:1px solid var(--line)}
.nums div{font-size:14px;color:var(--soft)}
.nums b{display:block;font-family:var(--serif);font-size:30px;line-height:1.3;color:var(--head);font-weight:500}
.maph{display:flex;flex-wrap:wrap;align-items:baseline;gap:4px 22px;margin:0 0 36px}
.maph h2{font-size:26px;margin:0}
.maph p{margin:0;color:var(--soft);font-size:15px}
.grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:44px 40px}
.line h3,.zen h3{font-size:20px;margin:0;line-height:1.4}
.line h3::before,.zen h3::before{content:"";display:inline-block;width:18px;height:3px;background:var(--c);vertical-align:middle;margin:0 10px 3px 0}
.ld{margin:2px 0 16px;font-size:14px;color:var(--soft);line-height:1.6}
.line ol{list-style:none;margin:0;padding:0 0 0 26px;position:relative}
.line ol::before{content:"";position:absolute;left:7px;top:10px;bottom:16px;width:2px;background:var(--c)}
.st{position:relative;padding:0 0 18px;line-height:1.55}
.st::before{content:"";position:absolute;left:-26px;top:4px;width:16px;height:16px;border-radius:50%;background:var(--sand);border:2px solid var(--c)}
.st.on::before{background:var(--c)}
.st b,.st>a{font-family:var(--serif);font-weight:500;font-size:17px;color:var(--head)}
/* 《宗镜录》的字号跟谱系里的达摩一样（用户 12-26 定） */
.zg .st>a[href*=zongjing]{font-size:19px}
@media(max-width:760px){.zg .st>a[href*=zongjing]{font-size:18px}}
.st small{display:block;font-size:13.5px;color:var(--soft);margin-top:3px;letter-spacing:.02em}
.now,.star,.ext{font-style:normal;font-size:12px;border-radius:99px;padding:0 8px;margin-left:8px;vertical-align:2px;white-space:nowrap;letter-spacing:.04em}
.now{background:var(--head);color:var(--bg)}
.ext{border:1px solid var(--line);color:var(--soft)}
.star{border:1px solid var(--soft);color:var(--soft)}
.zen{margin-top:60px;padding-top:40px;border-top:1px solid var(--line)}
.zen h3{font-size:22px}
.legend{display:flex;flex-wrap:wrap;gap:6px 26px;margin:18px 0 0;padding:20px 0 0;border-top:1px solid var(--line);font-size:14px;color:var(--soft)}
.legend span::before{content:"";display:inline-block;width:12px;height:12px;border-radius:50%;margin-right:8px;vertical-align:-1px;border:2px solid var(--head)}
.legend .a::before{background:var(--head)}
.read{max-width:680px;margin:0 auto}
.read h2{font-size:26px;line-height:1.4;margin:0 0 1.2em;padding-bottom:.6em;border-bottom:1px solid var(--line)}
.read p{margin:0 0 1.5em;text-wrap:pretty}
.read b{color:var(--head);font-weight:600}
.draft{font-size:13px;color:#8c3a2b;margin:-.6em 0 1.6em}
.steps{list-style:none;margin:28px 0 32px;padding:0}
.steps li{position:relative;padding:0 0 24px 30px;margin:0}
.steps li::before{content:"";position:absolute;left:0;top:10px;width:12px;height:12px;border-radius:50%;background:var(--bg);border:2px solid var(--head)}
.steps li:not(:last-child)::after{content:"";position:absolute;left:5px;top:26px;bottom:2px;width:1px;background:var(--line)}
.steps b{display:block;font-family:var(--serif);font-weight:500;font-size:18px;color:var(--head)}
.steps span{color:var(--soft);font-size:16px}
.kinds{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px;margin:8px 0 32px}
.kinds div{background:var(--sand);padding:18px 20px}
.kinds b{display:block;font-family:var(--serif);font-weight:500;font-size:18px;color:var(--head)}
.kinds small{display:block;color:var(--soft);font-size:13px;margin-bottom:4px}
.kinds p{margin:0;font-size:15px;line-height:1.75;color:var(--soft)}
.chips{display:flex;flex-wrap:wrap;gap:10px;margin:6px 0 12px}
.chips span{border:1px solid var(--head);color:var(--head);border-radius:99px;padding:2px 12px;font-size:14px}
.chips span.f{background:var(--head);color:var(--bg)}
h3.sub{font-size:20px;margin:2.2em 0 .8em}
hr{border:0;border-top:1px solid var(--line);margin:0}
footer{font-size:14px;line-height:1.8;color:var(--soft);border-top:1px solid var(--line)}
footer p{margin:0 0 4px}
@media(max-width:1000px){.grid{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:640px){body{font-size:16px;line-height:1.8}.grid{grid-template-columns:minmax(0,1fr);gap:36px}.kinds{grid-template-columns:minmax(0,1fr)}
 .nums{gap:10px 30px}.nums b{font-size:26px}}

.promo{background:#333333;color:#FFFEF2;font-size:13px;text-align:center;padding:9px 16px;padding-top:calc(9px + env(safe-area-inset-top,0px));letter-spacing:.04em;line-height:1.6}
.navw{padding:0 max(5vw,20px)}
.nav{border-bottom:0}
.hero{display:grid;grid-template-columns:minmax(0,5fr) minmax(0,7fr);align-items:stretch;border-top:1px solid var(--line);max-width:none;padding:0}
.ht{padding:clamp(44px,6vw,96px) clamp(24px,4vw,64px) clamp(44px,6vw,96px) max(5vw,20px);align-self:center}
.hi{position:relative;min-height:clamp(340px,44vw,600px);overflow:hidden;background:#8f5d36}
.hi svg{position:absolute;inset:0;width:100%;height:100%;display:block}
.kick{font-size:13px;color:#945C26;margin:0 0 16px;letter-spacing:.04em}
.ht h1{font-size:clamp(38px,5vw,52px)}
.btn{display:inline-flex;align-items:center;gap:14px;margin-top:34px;padding:12px 26px;min-height:46px;border:1px solid #333333;color:var(--head);font-size:15px}
.btn:hover,.btn:focus-visible{background:#252525;color:var(--bg);border-color:#252525}
.sh{font-size:26px;margin:0 0 26px}
.tiles{display:grid;grid-template-columns:repeat(7,minmax(0,1fr));gap:16px}
.tile{display:block;border:0;color:var(--head);padding:0}
.tile .ti{display:block;aspect-ratio:4/3;overflow:hidden;background:#8f5d36}
.tile svg{width:100%;height:100%;display:block}
.tile b{display:block;font-weight:500;font-size:15px;margin-top:12px;letter-spacing:.06em}
.tile small{display:block;font-size:13px;color:var(--soft);line-height:1.5}
.tile:hover b{text-decoration:underline;text-underline-offset:4px;text-decoration-thickness:1px}
.duo{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);align-items:stretch;background:var(--bg)}
.duo .si{position:relative;min-height:clamp(320px,40vw,620px);overflow:hidden;background:#3a2418}
.duo .si svg{position:absolute;inset:0;width:100%;height:100%;display:block}
.duo .sx{padding:clamp(44px,6vw,96px) max(5vw,20px) clamp(44px,6vw,96px) clamp(24px,5vw,80px);align-self:center;max-width:760px}
.duo .sx h2{font-size:26px;line-height:1.4;margin:0 0 1.2em;padding-bottom:.6em;border-bottom:1px solid var(--line)}
.duo .sx p{margin:0 0 1.5em;text-wrap:pretty}
footer.dk{background:#252525;color:#bdb9ad;border-top:0}
footer.dk a{color:#FFFEF2;border-bottom-color:#555}

.cf{background:linear-gradient(160deg,rgba(40,20,8,.08),rgba(28,13,4,.5)),url(img/hero.png) center/cover;image-rendering:pixelated;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:18px;color:#FFFEF2}
.vq{writing-mode:vertical-rl;text-shadow:0 1px 12px rgba(30,14,4,.35);font-family:var(--serif);font-weight:500;font-size:clamp(34px,4.4vw,56px);line-height:1.6;letter-spacing:.32em;margin:0}
.src{font-size:14px;letter-spacing:.1em;color:#f0dcc0;margin:0}
.tile .ti{display:grid;place-items:center;background:linear-gradient(rgba(25,12,5,.2),rgba(25,12,5,.2)),var(--img) center/cover;image-rendering:pixelated}
.tile em{font-style:normal;font-family:var(--serif);font-weight:500;font-size:clamp(22px,2.2vw,30px);letter-spacing:.2em;color:#FFFEF2;padding-left:.2em}
.tile small{margin-top:10px;font-size:14px;color:var(--ink)}
.tile:hover small{text-decoration:underline;text-underline-offset:4px;text-decoration-thickness:1px}
.duo .si.cf2{background:linear-gradient(160deg,rgba(5,25,26,.08),rgba(5,25,26,.45)),url(img/preface.png) center/cover;image-rendering:pixelated;display:grid;place-items:center}
.pq{writing-mode:vertical-rl;font-family:var(--serif);font-weight:500;font-size:clamp(28px,3.4vw,44px);line-height:1.7;letter-spacing:.3em;color:#FFFEF2;margin:0}
@media(max-width:760px){.hi.cf{min-height:78vw}.vq{font-size:40px}.duo .si.cf2{min-height:64vw}}
@media(prefers-reduced-motion:no-preference){.tile svg{transition:transform .6s ease}.tile:hover svg{transform:scale(1.04)}.btn{transition:background .25s,color .25s}}
@media(max-width:1000px){.tiles{grid-template-columns:repeat(4,minmax(0,1fr))}}
@media(max-width:760px){.hero,.duo{grid-template-columns:minmax(0,1fr)}.hi{order:-1;min-height:62vw}.duo .si{min-height:62vw}
 .tiles{display:flex;overflow-x:auto;scroll-snap-type:x mandatory;gap:12px;margin-right:calc(-1*max(5vw,20px));padding-right:max(5vw,20px)}
 .tile{flex:0 0 42%;scroll-snap-align:start}}

/* 禅宗谱系：主干 */
.zen .cap{display:block;font-style:normal;font-size:13px;color:#945C26;letter-spacing:.08em;line-height:1.5}
.trunk{display:grid;grid-template-columns:repeat(8,minmax(0,1fr));margin-top:30px}
.trunk .cap{grid-row:1;padding:0 0 10px;margin-right:18px;border-bottom:1px solid var(--line)}
.tn{grid-row:2;position:relative;padding:34px 14px 0 0}
.tn::before{content:"";position:absolute;left:0;right:0;top:19px;height:2px;background:var(--c)}
.tn::after{content:"";position:absolute;left:0;top:12px;width:12px;height:12px;border-radius:50%;background:var(--sand);border:2px solid var(--c)}
.tn.sm::after{left:2px;top:15px;width:8px;height:8px}
.tn.on::after{background:var(--c)}
.tn.end{padding-left:24px}
.tn.end::before{left:7px;right:auto;width:2px;height:auto;bottom:-44px}
.tn .nn{display:block;font-family:var(--serif);font-weight:500;line-height:1.45}
.tn.big .nn{font-size:19px;color:var(--head)}
.tn.sm .nn{font-size:15px;color:#9a968b}
.tn .sub{display:block;font-size:12.5px;color:var(--soft);line-height:1.5;margin-top:2px}
/* 六祖门下分支 */
.fork2{position:relative;display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.3fr) minmax(0,.55fr);gap:0 36px;margin-top:44px}
.fork2::before{content:"";position:absolute;top:0;left:7px;width:calc(87.5% + 2px);height:2px;background:var(--c)}
.fork2 .fc{display:none}
.fork2>.tree{margin-left:7px;padding-top:6px}
.fork2>.tree>li::before{top:-6px}
/* 树 */
.tree,.tree ul{list-style:none;margin:0;padding:0}
.tree li{position:relative;padding:0 0 4px 22px}
.tree li::before{content:"";position:absolute;left:0;top:0;bottom:0;width:2px;background:var(--c)}
.tree li:last-child::before{bottom:auto;height:19px}
.tree li::after{content:"";position:absolute;left:0;top:18px;width:15px;height:2px;background:var(--c)}
.fork2>.tree>li:last-child::before{height:25px}
.nd{display:flex;flex-wrap:wrap;align-items:baseline;gap:0 10px;line-height:28px;padding-top:4px}
.nd .nn{font-family:var(--serif);font-weight:500}
.nd.big .nn{font-size:19px;color:var(--head)}
.nd.sm .nn{font-size:14.5px;color:#9a968b}
.ar{font-weight:400;color:#c3bdae;margin:0 .4em;font-family:var(--sans,inherit)}
.gen{font-style:normal;font-size:12px;color:var(--soft);letter-spacing:.04em}
.sch{font-style:normal;font-size:12px;line-height:20px;color:var(--c);border:1px solid var(--c);border-radius:99px;padding:0 9px;letter-spacing:.06em;align-self:center}
.wk{margin:0 0 6px;font-size:13.5px;line-height:1.8;color:var(--soft)}
.wk span,.wk a{display:inline-block;margin-right:14px}
.wk .lk a{margin-right:14px}
.nn .w{white-space:nowrap}
.wk span{color:var(--ink)}
.wk .now{margin:0 14px 0 -8px}
.tn .wk{margin-top:6px}
.note2{margin:2px 0 0;font-size:13px;color:var(--soft);line-height:1.6}
.oth2{margin-top:48px;padding-top:24px;border-top:1px dashed var(--line)}
.oth2 .tree{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px 40px;margin-top:12px}
.oth2 .tree li{padding-left:0}
.oth2 .tree li::before,.oth2 .tree li::after{display:none}
@media(max-width:1000px){.fork2{gap:0 24px}.fork2>.tree{margin-left:7px}}
@media(max-width:760px){
 .trunk{display:block;position:relative;margin-top:22px}
 .trunk::before{content:"";position:absolute;left:7px;top:6px;bottom:0;width:2px;background:var(--c)}
 .trunk .cap{margin:0;padding:14px 0 6px 30px;border:0}
 .trunk .cap:first-child{padding-top:0}
 .tn{padding:2px 0 12px 30px}
 .tn::before{display:none}
 .tn::after{top:8px}
 .tn.sm::after{left:2px;top:11px}
 .tn.end{padding-left:30px}
 .tn .nn{display:inline}
 .tn .sub{display:inline;margin-left:8px}
 .fork2{display:block;margin:0;padding-top:6px}
 .fork2::before{left:7px;top:0;width:2px;height:34px}
 .fork2 .fc{display:block;padding:8px 0 10px 30px}
 .fork2>.tree{margin:0 0 0 7px;padding-top:0}
 .fork2>.tree+.tree{margin-top:18px}
 .fork2>.tree>li::before{top:0}
 .fork2>.tree>li:last-child::before{height:19px}
 .fork2>.tree:not(.c3)>li:last-child::before{height:auto;bottom:-18px}
 .oth2 .tree{grid-template-columns:minmax(0,1fr)}
 .nd.big .nn,.tn.big .nn{font-size:18px}}

/* 五时目录 */
.mh{display:flex;flex-wrap:wrap;align-items:baseline;gap:4px 22px;margin:76px 0 28px;padding-top:30px;border-top:1px solid var(--line)}
.mh:first-child{margin-top:0;padding-top:0;border-top:0}
.mt{font-size:22px;margin:0;letter-spacing:.2em}
.mh p{margin:0;font-family:var(--serif);font-size:15px;color:#945C26;letter-spacing:.08em}
.tl{display:flex;gap:3px;margin:0 0 44px}
.tl a{flex:var(--g,1) 1 0;min-width:74px;display:block;border:0;border-top:6px solid var(--c);padding:10px 8px 0 0}
.tl b{display:block;font-family:var(--serif);font-weight:500;font-size:15px;color:var(--head);white-space:nowrap}
.tl small{display:block;font-size:12.5px;color:var(--soft);white-space:nowrap}
.tl a:hover b,.tl a:focus-visible b{text-decoration:underline;text-underline-offset:4px;text-decoration-thickness:1px}
.grid.g5{grid-template-columns:repeat(5,minmax(0,1fr));gap:44px 28px}
.grid.g2{grid-template-columns:repeat(2,minmax(0,1fr))}
.wl h3 small{font-family:var(--sans);font-size:13px;color:var(--soft);margin-left:10px;letter-spacing:.04em}
.gh{margin:20px 0 10px;font-size:12.5px;letter-spacing:.24em;color:var(--soft)}
.wl .st b,.wl .st>a{font-size:16px}
.go{display:block;border:1px solid var(--c);background:var(--bg);padding:14px 16px;margin:18px 0 6px;transition:background .25s}
.go b{display:block;font-family:var(--serif);font-weight:500;font-size:17px;color:var(--head)}
.go small{display:block;font-size:13px;color:var(--soft);line-height:1.6;margin-top:4px}
.go:hover,.go:focus-visible{background:var(--c);border-color:var(--c)}
.go:hover b,.go:hover small,.go:focus-visible b,.go:focus-visible small{color:#FFFEF2}
.tgs{display:block;margin-top:5px;line-height:1.5}
.tg{font-style:normal;font-size:11.5px;letter-spacing:.04em;color:var(--soft);border:1px solid var(--line);border-radius:3px;padding:0 5px;margin:0 5px 4px 0;display:inline-block;line-height:18px}
.tg.j{color:var(--head);border-color:#9a968b}
.st .nt{color:#8c3a2b}
.st .lk{font-size:13px;white-space:nowrap}
.fine{font-size:13.5px;color:var(--soft);margin:32px 0 0;line-height:1.7}
.doors{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:22px}
.door{display:flex;flex-direction:column;gap:12px;background:var(--bg);border:1px solid var(--line);border-top:4px solid var(--c);padding:26px 28px 20px}
.door.jing{grid-column:1/-1;padding-bottom:26px}
.dh{display:flex;flex-wrap:wrap;align-items:baseline;gap:4px 16px}
.door h3{font-size:30px;letter-spacing:.24em;margin:0;line-height:1.3}
.door h3 a{border:0;color:var(--head)}
.door h3 a:hover{color:var(--c)}
.dh small{font-size:14px;color:#945C26;letter-spacing:.08em}
.gatha{margin:0;font-family:var(--serif);font-size:16px;color:#945C26;letter-spacing:.08em}
.dd{margin:0;font-size:15px;line-height:1.75;color:var(--ink)}
.dsub{display:flex;flex-wrap:wrap;gap:8px}
.dsub a{font-size:13.5px;border:1px solid var(--line);border-radius:99px;padding:2px 13px;color:var(--head)}
.dsub a:hover{border-color:var(--c)}
.dst{margin-top:auto;display:flex;flex-wrap:wrap;justify-content:space-between;gap:4px 12px;align-items:baseline;padding-top:14px;border-top:1px solid var(--line);font-size:13.5px;color:var(--soft)}
.dst a{color:var(--c);border:0;font-size:14px}
.door .tl{margin:14px 0 0}
.door.jing h3{font-size:48px;letter-spacing:.3em}
.door.jing .dh small{font-size:15px}
@media(min-width:761px){.door .tl a{text-align:center;padding:14px 6px 0}
 .door .tl b{font-size:22px;letter-spacing:.06em}
 .door .tl small{font-size:13.5px;margin-top:2px}
 .door .tl small.ct{margin-top:8px}}
@media(max-width:760px){.door.jing h3{font-size:40px}.door .tl b{font-size:18px}.door .tl a{grid-template-columns:6.6em 4.4em minmax(0,1fr)}}
.door .fine{margin:6px 0 0}
.tl small.ct{margin-top:6px;color:var(--ink)}
.tl small.ct span{display:block}
.door .tl a{min-width:92px}
@media(max-width:900px){.doors{grid-template-columns:minmax(0,1fr)}}
.legend .c::before{border-style:dashed;border-color:#8c3a2b}
.zen{margin-top:0;padding-top:0;border-top:0}
.gol{list-style:none;margin:14px 0 0;padding:0}
.gol li{padding:9px 0;border-bottom:1px solid var(--line);font-size:15px;line-height:1.5}
.gol a{border:0;font-family:var(--serif);color:var(--head)}
.gol a:hover{text-decoration:underline;text-underline-offset:4px}
.gol small{display:block;font-size:12.5px;color:var(--soft)}
.nd.mid .nn{font-size:16.5px;color:var(--ink)}
.tn.mid .nn{font-size:17px;color:var(--ink)}
.wk.ys,.wk.ys span{color:var(--soft)}
.yl{font-style:normal;font-size:11.5px;border:1px solid var(--line);border-radius:3px;padding:0 5px;margin-right:10px;line-height:18px;display:inline-block;color:var(--soft)}
.oth2{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:28px 44px}
.oth2 .tree{display:block;margin-top:12px}
.oth2 .tree li{padding-bottom:10px}
.zg ol{margin-top:16px}
.nt3::before,.nt3::after{display:none}
.tiles{grid-template-columns:repeat(5,minmax(0,1fr))}
@media(max-width:1000px){.grid.g5{grid-template-columns:repeat(2,minmax(0,1fr))}.tiles{grid-template-columns:repeat(5,minmax(0,1fr))}}
@media(max-width:760px){.tl{display:grid;gap:10px}.tl a{display:grid;grid-template-columns:6.2em 4.6em minmax(0,1fr);align-items:center;min-width:0;border-top:0;padding:0}.tl a::after{content:"";grid-column:3;grid-row:1;height:10px;background:var(--c);width:calc(var(--g) * 100% / 22)}.tl small.ct{grid-column:1/-1;margin-top:0;font-size:12.5px}.tl small.ct span{display:inline}.tl small.ct span+span::before{content:" · "}.door .tl a{min-width:0}}
@media(max-width:640px){.grid.g5,.grid.g2,.oth2{grid-template-columns:minmax(0,1fr)}.mh{margin-top:56px}}

/* 本周更新 */
.upd{display:grid;grid-template-columns:minmax(0,3fr) minmax(0,9fr);gap:24px 56px;align-items:start}
.upd-s{border-top:1px solid var(--line);padding-top:18px}
.upd-s div{font-size:14px;color:var(--soft);margin-bottom:16px}
.upd-s b{display:block;font-family:var(--serif);font-size:30px;line-height:1.3;color:var(--head);font-weight:500}
.upd-s p{font-size:15px;line-height:1.8;color:var(--soft);margin:0}
.upd-l{list-style:none;margin:0;padding:0;border-top:1px solid var(--line)}
.upd-l li{display:grid;grid-template-columns:7em minmax(0,1fr) auto;gap:2px 24px;padding:15px 0;border-bottom:1px solid var(--line);align-items:baseline}
.upd-l .wg{font-family:var(--serif);font-size:17px;color:var(--head);padding-left:16px;position:relative;white-space:nowrap}
.upd-l .wg::before{content:"";position:absolute;left:0;top:.62em;width:8px;height:8px;background:var(--c)}
.upd-l .wa{font-size:15.5px;line-height:1.95}
.upd-l .wa a{border:0;margin-right:1.2em;white-space:nowrap;text-decoration:underline;text-decoration-color:rgba(37,37,37,.22);text-underline-offset:5px;text-decoration-thickness:1px}
.upd-l .wa a:hover{text-decoration-color:var(--head)}
.upd-l .wa small{color:var(--soft);font-size:13px}
.upd-l .wn{font-size:13.5px;color:var(--soft);white-space:nowrap;text-align:right}
.more{display:inline-block;margin-top:22px;font-size:15px}
.stx{display:grid;grid-template-columns:auto minmax(0,1fr);gap:6px 18px;margin:18px 0 0;font-size:15px;line-height:1.75}
.stx dt{color:var(--head);font-weight:600;white-space:nowrap}
.stx dd{margin:0;color:var(--soft)}
.sts{display:flex;flex-wrap:wrap;gap:6px;margin:8px 0 14px}
.sts i{font-style:normal;font-size:12.5px;line-height:1.7;border:1px solid var(--head);border-radius:99px;padding:0 10px;color:var(--head);white-space:nowrap}
.sts i.q0{background:var(--head);color:var(--bg)}
.sts i.chg{border-style:dashed}
.ul-t td .sts{margin:8px 0 0}
/* 更新记录表 */
.read.wide{max-width:900px}
.ul-t{width:100%;border-collapse:collapse;font-size:15px;line-height:1.7;margin:8px 0 0}
.ul-t th{font-weight:500;font-size:13px;color:var(--soft);text-align:left;padding:10px 14px 10px 0;border-bottom:1px solid var(--head);white-space:nowrap}
.ul-t td{padding:13px 14px 13px 0;border-bottom:1px solid var(--line);vertical-align:baseline}
.ul-t td small{display:block;font-size:13px;color:var(--soft);line-height:1.6;margin-top:2px}
.ul-t .r{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap;padding-left:22px;padding-right:0}
.ul-t tfoot td{border-bottom:0;border-top:1px solid var(--head);font-weight:600;color:var(--head)}
.ul-t .om{display:none}
.fn{font-size:13.5px;color:var(--soft);margin:18px 0 0!important}
@media(max-width:760px){.upd{grid-template-columns:minmax(0,1fr);gap:8px}.upd-s{display:flex;flex-wrap:wrap;gap:4px 40px}.upd-s p{flex-basis:100%}
.upd-l li{grid-template-columns:minmax(0,1fr) auto}.upd-l .wa{grid-column:1/-1}.upd-l .wn{grid-row:1;grid-column:2}
.ul-t .hm{display:none}.ul-t .om{display:block}.ul-t{font-size:14.5px}}
</style>
</head>
<body>
<div class="promo">个人读书笔记，不是讲经说法 · 引文以 CBETA 为准</div>
<div class="navw"><nav class="nav in"><a class="nm" href="#">茶边读经</a><a href="#map">目录地图</a><a href="#jing">经</a><a href="lun.html">论</a><a href="zong.html">宗门</a><a href="pang.html">旁通</a><a href="#preface">写在前面</a><a href="#tech">技术说明</a><a href="prompts.html">提示词</a><a href="#new">本周更新</a><a href="#log">更新记录</a><a href="#contact">联系</a></nav></div>

<section class="hero">
 <div class="ht">
  <p class="kick">__KICK__</p>
  <h1>茶边读经</h1>
  <p class="tag">一句经文，几家读法。<br>一个读者用 AI 读经的笔记。</p>
  <a class="btn" href="#map">进入目录地图 <span aria-hidden="true">→</span></a>
  <div class="nums"><div><b>五时</b>排经</div><div><b>__NW__</b>部典籍</div><div><b>__NX__</b>__NXL__</div><div><b>__NJ__</b>篇讲义</div><div><b>__NR__</b>篇可读</div></div>
 </div>
 <div class="hi cf"><p class="vq">应无所住<br>而生其心</p><p class="src">《金刚经》</p></div>
</section>

<section id="cats" class="band"><div class="in">
 <h2 class="sh">按五时与宗派浏览</h2>
 <div class="tiles">__TILES__</div>
</div></section>

<section id="map" class="band sand"><div class="in">
 <div class="maph"><h2>目录地图</h2><p>经、论、宗门、旁通四门，各有一页目录。</p></div>
 __MAP__
</div></section>

<section id="preface" class="duo">
 <div class="si cf2"><p class="pq">观点可以灵活<br>出处不能错</p></div>
 <div class="sx"><h2>写在前面</h2>
 <p>这里是我用 AI 读经的笔记。</p>
 <p>读经最难的往往不是查字，而是一句话常有好几种读法：换一部注疏、换一个宗门，意思就转了。AI 回答时通常只给最常见的那一种。我读的时候，会把被压掉的读法重新找出来，摆在一起看，再记下自己还没想通的地方。</p>
 <p>所以这里不是讲经，也不是定论，只是一个读者的笔记。每一篇先由 AI 按我定的读法写成初稿，我读过之后再改、再问。页面顶上的标签会告诉你，这一篇读到了哪一步。</p>
 <p>我守的一条线是：<b>观点可以灵活，出处不能错。</b>你读的时候如果想到别的关联、新的问题、新的角度，或者发现了错误，欢迎写信告诉我。</p>
</div>
</section>
<hr>
<section id="tech" class="band"><div class="read">
 <h2>技术说明</h2>
 <p>这里的讲义都是按同一条流程做出来的：</p>
 <ol class="steps">
  <li><b>选底本</b><span>原文取自 CBETA 电子佛典。比如《圆觉经直解》用的是《卍新纂续藏经》第 10 册 No. 258，只把异体字改成通行简体、补漏掉的标记、给经文和解编号；有疑问的字不改，进存疑表。</span></li>
  <li><b>定读法</b><span>每部书先写一份导读标准：怎么分讲、打哪些标签、哪些做哪些不做。所用的提示词、模型、生成时间和消耗的 token，都附在每篇文章末尾；常用的几段收在<a href="prompts.html">提示词</a>页。</span></li>
  <li><b>AI 生成</b><span>用 Claude（Opus 5.5、Opus 5.6、Fable 5.2，最高推理档）按导读标准逐讲生成。</span></li>
  <li><b>核对原文</b><span>讲义里引的原文，生成时用脚本对底本逐字核对；凭记忆写的出处标“未核”。每篇分清三种来源：原文、讲义的读法、未核。</span></li>
  <li><b>我来读</b><span>读过、修正、提出问题，再更新这一篇的状态标签。读时冒出的问题和 AI 的解答整理成问题集，也放在文章末尾。</span></li>
 </ol>
 <p style="font-size:15px;color:var(--soft)">以上以《圆觉经直解》的导读标准为例，各部书的细节不尽相同。</p>
 <h3 class="sub">四种体例</h3>
 <div class="kinds">
  <div><small>禅宗语录</small><b>茶边细读</b><p>像在茶桌边听老师讲：原文像刻本一样排，白话另起，批注放在旁边。<a href="prompts.html#chabian">看提示词</a></p></div>
  <div><small>唯识经论</small><b>讲义</b><p>讨论班讲义的样子：名相、科判、表格都齐，安静、密、好查。</p></div>
  <div><small>注疏类</small><b>导读标准</b><p>宗通、直解、阐幽这类书，每部一份标准：通读卡看全局，精读讲义逐句读，累积表收名相。</p></div>
  <div><small>南师讲法专题</small><b>围炉夜话</b><p>从南师的讲记里检索全部出处，再串成一篇；南师原话、他引的古人原文、别人的话、我的推论，用颜色分开。</p></div>
 </div>
 <h3 class="sub">状态标签</h3>
 <div class="chips"><span class="f">AI 初稿</span><span>已整理</span><span>问题+解答</span></div>
 <dl class="stx"><dt>AI 初稿</dt><dd>AI 按导读标准写成，我还没逐句读过。</dd><dt>已整理</dt><dd>我读过、改过，可以当参考。</dd><dt>问题+解答</dt><dd>文末附上了我读时提的问题和 AI 的解答。</dd></dl>
</div></section>

<!--NEW-->
<!--LOG-->
<footer id="contact" class="band dk"><div class="in">
 <p>茶边读经（暂名）· 个人读书笔记，不是讲经说法。</p>
 <p>引文以 CBETA 为准。有疑问或发现错误，欢迎来信：<a href="&#109;&#97;&#105;&#108;&#116;&#111;&#58;&#49;&#53;&#56;&#48;&#53;&#55;&#57;&#54;&#55;&#56;&#50;&#64;&#49;&#54;&#51;&#46;&#99;&#111;&#109;">&#49;&#53;&#56;&#48;&#53;&#55;&#57;&#54;&#55;&#56;&#50;&#64;&#49;&#54;&#51;&#46;&#99;&#111;&#109;</a>。</p>
</div></footer>
</body>
</html>
'''
from updates import UPDATES  # 站上已有的页：讲义（a/）和全部可读页，按更新记录数（没生成的不算）
_ON = [it[0] for u in UPDATES for it in u["items"] if not os.path.isdir(os.path.join(OUT, "a")) or os.path.exists(os.path.join(OUT, it[0]))]
_NJ = sum(1 for h in _ON if h.startswith("a/"))
_BK = os.path.join(OUT, "r", "_books.json")
if os.path.exists(_BK):  # 正式网站：全部原文都有阅读页，数实际生成的页
    import json
    _NX = sum(len(b["pages"]) for b in json.load(open(_BK, encoding="utf-8")))
    PAGE = PAGE.replace("__KICK__", "个人读书笔记").replace("网站样稿。", "网站。")
    PAGE = PAGE.replace("__NX__", f"{_NX:,}").replace("__NXL__", "篇原文").replace("__NR__", f"{_NX + _NJ:,}")
else:  # 样站：只放了示范页
    PAGE = PAGE.replace("__KICK__", "样稿 · 站名暂定").replace("__NX__", "3100 余").replace("__NXL__", "份现代阅读稿")
    PAGE = PAGE.replace("__NR__", str(len(_ON)))
PAGE = PAGE.replace("__TILES__", TL).replace("__MAP__", MAP).replace("__NW__", f"{NWORK//10*10} 余").replace("__NJ__", str(_NJ))
open(f"{OUT}/site.css","w",encoding="utf-8").write(PAGE[PAGE.index("<style>")+7:PAGE.index("</style>")])
open(f"{OUT}/index.html","w",encoding="utf-8").write(PAGE)
print("ok")
