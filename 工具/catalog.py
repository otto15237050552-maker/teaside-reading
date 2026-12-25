# 目录数据：经按五时排，华严、法华另有子目录；论、宗门、旁通另列。
# I(题, 作者/译者, 卷数说明, 版本标签, 链接, 讲义链接, 备注, 版权书, 分卷)
def I(t, by="", n="", k=(), href=None, lect=None, note=None, copy=False, vols=None):
    return dict(t=t, by=by, n=n, k=list(k), href=href, lect=lect, note=note, copy=copy, vols=vols)

XD, BH, DL, JY, YW = "现代阅读", "白话", "导览", "讲义", "原文"

def CB(t):  # 暂时只有 CBETA 原文的，链到 CBETA Online
    return f"https://cbetaonline.dila.edu.tw/zh/{t}_001"

def seq(n, fmt="{}", start=1):
    return [fmt.format(i) for i in range(start, start + n)]

CN = "一二三四五六七八九十"
def sx(labels):  # 上下分卷
    return [f"{a}{b}" for a in labels for b in "上下"]

# ---------- 华严子目录 ----------
HY = [
 ("清凉澄观 · 疏钞", "华严宗四祖澄观为八十《华严》作疏，又自作钞解疏。", [
   I("大方广佛华严经疏", "唐 澄观 撰", "60 卷", [XD], vols=[(str(i), "r/hy-shu-001.html" if i == 1 else None) for i in range(1, 61)]),
   I("大方广佛华严经随疏演义钞", "唐 澄观 述", "90 卷", [XD], vols=[(str(i), "r/hy-chao-001.html" if i == 1 else None) for i in range(1, 91)]),
   I("华严经疏钞玄谈", "唐 澄观 撰", "9 卷", [XD], vols=[(str(i), None) for i in range(1, 10)]),
   I("华严经行愿品疏", "唐 澄观 述（贞元新译华严经疏）", "10 卷", [XD], vols=[(str(i), None) for i in range(1, 11)]),
   I("华严经行愿品疏钞", "唐 宗密 述", "6 卷", [XD], vols=[(str(i), None) for i in range(1, 7)]),
   I("新译华严经七处九会颂释章", "唐 澄观 述", "1 卷", [YW]),
   I("华严法界玄镜", "唐 澄观 述", "2 卷", [XD]),
   I("三圣圆融观门", "唐 澄观 述", "1 卷", [XD]),
   I("五蕴观", "唐 澄观 述", "1 篇", [YW]),
 ]),
 ("李通玄 · 新论", "李长者自成一家，以《新华严经论》会通全经。", [
   I("新华严经论", "唐 李通玄 撰", "40 卷", [XD], vols=[(str(i), "r/hy-xinlun-001.html" if i == 1 else None) for i in range(1, 41)]),
   I("略释新华严经修行次第决疑论", "唐 李通玄 撰", "4 卷", [XD]),
   I("大方广佛华严经中卷卷大意略叙", "唐 李通玄 造", "1 卷", [XD]),
   I("解迷显智成悲十明论", "唐 李通玄 撰", "1 卷", [XD]),
 ]),
 ("杜顺 · 智俨 · 法藏", "初祖至三祖的观门与章疏，华严教义的骨架在这里。", [
   I("注华严法界观门", "唐 杜顺 说，宗密 注", "1 卷", [XD], href="r/hy-fajieguan.html"),
   I("华严一乘十玄门", "唐 智俨 撰，承杜顺说", "1 卷", [XD]),
   I("华严五十要问答", "唐 智俨 集", "2 卷", [YW]),
   I("华严一乘教义分齐章", "唐 法藏 述", "4 卷", [XD]),
   I("华严经旨归", "唐 法藏 述", "1 卷", [XD]),
   I("华严经文义纲目", "唐 法藏 撰", "1 卷", [XD]),
   I("华严经金师子章注", "唐 法藏 撰章，宋 承迁 注", "1 卷", [XD], href="r/hy-jinshizi.html"),
   I("修华严奥旨妄尽还源观", "唐 法藏 述", "1 卷", [XD], href="r/hy-wangjin.html"),
   I("华严经普贤观行法门", "序称法藏所制", "1 卷", [XD]),
   I("大方广佛华严经愿行观门骨目", "唐 湛然 撰", "2 卷", [XD]),
 ]),
 ("法藏 · 旁通诸经", "法藏为《起信》《楞伽》《密严》作的疏，读华严宗的心识论要用到。", [
   I("大乘起信论义记", "唐 法藏 撰", "3 卷", [YW]),
   I("大乘起信论别记", "唐 法藏 撰", "1 卷", [YW]),
   I("入楞伽心玄义", "唐 法藏 撰", "1 卷", [XD]),
   I("大乘密严经疏", "唐 法藏 撰", "存 3 卷", [YW]),
 ]),
]
HY_NOTE = "还缺经本：八十《华严》（实叉难陀译）和四十《华严》都不在文件夹里，疏钞是随经文展开的，经本要补。"

# ---------- 法华子目录 ----------
def fh_vols(prefix, labels, sample=None):
    return [(l, sample[1] if sample and sample[0] == l else None) for l in labels]

XY = ["一上", "一下", "二", "三上", "三下", "四上", "四下", "五"] + sx(CN[5:])
WJ = sx(CN)
WJJ = [f"{CN[i]}{c}" for i in range(10) for c in ("ABCD" if i == 7 else "ABC")]
FUX = [f"{CN[i]}之{CN[j]}" for i, m in enumerate([5, 5, 4, 4, 6, 4, 4, 3, 3, 2]) for j in range(m)]
FH = [
 ("法华三大部 · 玄义与文句", "智者大师讲《法华》的两部：玄义讲题目五重，文句逐句消文。湛然的释签、文句记对读。", [
   I("妙法莲华经玄义", "隋 智顗 说，灌顶 记", "10 卷 · 分 18 册", [XD], vols=fh_vols("", XY, ("一上", "r/fh-xuanyi-1a.html"))),
   I("法华玄义释签", "唐 湛然 述", "10 卷", [XD], vols=fh_vols("", list(CN))),
   I("妙法莲华经文句", "隋 智顗 说，灌顶 记", "10 卷 · 分 20 册", [XD], vols=fh_vols("", WJ)),
   I("法华文句记", "唐 湛然 述", "10 卷 · 分 31 册", [XD], vols=fh_vols("", WJJ)),
   I("法华经大意", "唐 湛然 述", "1 卷", [XD]),
 ]),
 ("法华三大部 · 摩诃止观", "圆顿止观是天台的行门。湛然的辅行、搜要记是读止观的拐杖。", [
   I("摩诃止观", "隋 智顗 说，灌顶 记", "10 卷 · 分 20 册", [XD], vols=fh_vols("", sx(CN), ("一上", "r/fh-zhiguan-1a.html"))),
   I("止观辅行传弘决", "唐 湛然 述", "10 卷 · 分 40 册", [XD], vols=fh_vols("", FUX)),
   I("止观辅行搜要记", "唐 湛然 述", "10 卷", [XD], vols=fh_vols("", list(CN))),
   I("止观大意", "唐 湛然 述", "1 卷", [XD], href="r/fh-zhiguandayi.html"),
   I("止观科节", "卍续藏 No. 917", "1 卷", [YW], note="原放在华严文件夹，按内容移到这里"),
 ]),
 ("渐次与不定 · 禅门诸书", "四种止观里的渐次、不定两种，加上入门的小止观。", [
   I("释禅波罗蜜次第法门", "隋 智顗 说，法慎 记，灌顶 再治", "10 卷 · 分 20 册", [XD], vols=fh_vols("", sx(CN))),
   I("六妙法门", "隋 智顗 说", "1 卷", [XD], href="r/fh-liumiao.html"),
   I("修习止观坐禅法要（小止观）", "隋 智顗 述", "1 卷", [XD], href="r/fh-xiaozhiguan.html"),
   I("始终心要", "唐 湛然 述", "1 篇", [XD]),
   I("止观坐禅法要记", "宋 陈瓘 撰", "1 篇", [XD]),
   I("天台止观统例", "唐 梁肃 述", "1 篇", [XD]),
   I("天台智者大师禅门口诀", "隋 智顗 说", "1 卷", [XD], note="原在指月录文件夹"),
 ]),
 ("教观纲宗", "化法四教、名相次第，读三大部之前先搭的框架。", [
   I("四教义", "隋 智顗 撰", "12 卷", [XD], vols=[(str(i), "r/fh-sijiaoyi-01.html" if i == 1 else None) for i in range(1, 13)]),
   I("四念处", "隋 智顗 说，灌顶 记", "4 卷", [XD], vols=[(c, None) for c in CN[:4]]),
   I("法界次第初门", "隋 智顗 撰", "3 卷 · 分 6 册", [XD], vols=[(c, None) for c in ["序","上之上","上之下","中之上","中之下","下之上","下之下"]]),
 ]),
]
FH_NOTE = "还缺经本：鸠摩罗什译《妙法莲华经》七卷不在文件夹里。读法：先搭框架（四教义、法界次第），再读止观和行门，然后攻三大部，最后看湛然；三大部都把智者原文和湛然释文对读。"

def count(groups):
    works = sum(len(g[2]) for g in groups)
    return works

# ---------- 五时 ----------
WUSHI = [
 dict(id="huayan", nm="华严时", span="三七日", yrs=0.06, c="#b08a3e", page="hy.html",
      d="佛初成道，为大菩萨直说圆满法门。如日初出，先照高山。",
      go=("hy.html", "进入华严目录", f"{count(HY)} 部 · 澄观疏钞、李通玄新论、诸祖章疏"),
      groups=[]),
 dict(id="ahan", nm="阿含时", span="十二年", yrs=12, c="#66733f", page="ahan.html",
      d="鹿野苑起说四阿含，为声闻根机讲苦集灭道。",
      groups=[
        ("经", [I("长阿含经", "后秦 佛陀耶舍、竺佛念 译", "22 卷", [XD], href="r/ah-chang-01.html"),
               I("中阿含经", "东晋 瞿昙僧伽提婆 译", "60 卷", [XD]),
               I("杂阿含经", "刘宋 求那跋陀罗 译", "50 卷", [YW], href=CB("T0099"), note="整理稿待补"),
               I("增壹阿含经", "东晋 瞿昙僧伽提婆 译", "51 卷", [YW], href=CB("T0125"), note="整理稿待补")]),
        ("禅经", [I("达摩多罗禅经", "东晋 佛陀跋陀罗 译", "2 卷", [XD]),
                 I("禅秘要法经", "后秦 鸠摩罗什等 译", "3 卷", [XD]),
                 I("禅法要解", "后秦 鸠摩罗什等 译", "2 卷", [XD]),
                 I("坐禅三昧经", "后秦 鸠摩罗什 译", "2 卷", [YW]),
                 I("修行道地经", "僧伽罗刹 造，西晋 竺法护 译", "7 卷", [YW])]),
        ("阿毗达磨", [I("舍利弗阿毗昙论", "后秦 昙摩耶舍、昙摩崛多等 译", "30 卷", [XD]),
                    I("阿毗达磨法蕴足论", "大目乾连 造，唐 玄奘 译", "12 卷", [XD]),
                    I("阿毗达磨大毗婆沙论", "五百大阿罗汉等 造，唐 玄奘 译", "200 卷", [XD]),
                    I("阿毗达磨俱舍论", "世亲 造，唐 玄奘 译", "30 卷", [XD])]),
      ]),
 dict(id="fangdeng", nm="方等时", span="八年", yrs=8, c="#2a6d6f", page="fangdeng.html",
      d="弹偏斥小，叹大褒圆，说诸部大乘经。",
      groups=[
        ("经", [I("大宝积经", "唐 菩提流志 译并合", "120 卷", [XD]),
               I("大方等大集经", "北凉 昙无谶等 译", "60 卷", [XD]),
               I("解深密经", "唐 玄奘 译", "46 篇 · 讲义 5 卷", [XD, JY], lect="a/jieshenmi.html"),
               I("思益梵天所问经", "后秦 鸠摩罗什 译", "4 卷", [XD], href="r/fd-siyi-01.html"),
               I("佛说观佛三昧海经", "东晋 佛陀跋陀罗 译", "10 卷", [XD]),
               I("大乘本生心地观经", "唐 般若 译", "8 卷", [XD]),
               I("净土三经", "无量寿经（康僧铠译）、观无量寿佛经（畺良耶舍译）、阿弥陀经（鸠摩罗什译）", "", [YW])]),
        ("宗通 · 直解", [I("楞伽经宗通", "明 曾凤仪", "8 卷 · 100 课", [XD], href="r/fd-lengqie-001.html"),
                       I("楞严经宗通", "明 曾凤仪", "10 卷 · 241 课 · 精读 17 段", [XD, JY], lect="a/lengyan.html"),
                       I("南师讲楞严", "读书笔记", "全本", [JY], lect="a/nanshi-lengyan.html"),
                       I("圆觉经直解", "明 憨山德清", "精读 16 讲 · 阅读底本", [JY], lect="a/yuanjue.html")]),
      ]),
 dict(id="bore", nm="般若时", span="二十二年", yrs=22, c="#6f7474", page="bore.html",
      d="说诸部般若，荡相遣执，融通前面所说的法相。",
      groups=[
        ("经", [I("金刚经宗通", "明 曾凤仪", "7 卷 · 60 篇 · 精读 25 讲", [XD, JY], lect="a/jingang.html"),
               I("金刚经注", "后秦 僧肇", "1 卷", [XD, JY], lect="a/jingangzhu.html"),
               I("般若正观", "南师讲《心经》读书笔记", "全本", [JY], lect="a/xinjing.html")]),
      ]),
 dict(id="fahua", nm="法华涅槃时", span="八年", yrs=8, c="#9a3f2e", page="fh.html",
      d="开权显实，会三归一；临灭度一日一夜说《涅槃》。",
      go=("fh.html", "进入法华目录", f"{count(FH)} 部 · 天台三大部与湛然诸释"),
      groups=[
        ("涅槃", [I("大般涅槃经", "北凉 昙无谶 译", "40 卷", [XD], href="r/nb-niepan-01.html")]),
      ]),
]

# ---------- 论 · 宗门 · 旁通（线路） ----------
LUN = [
 dict(id="zhongguan", nm="中观", c="#a8692f", d="龙树与僧肇", items=[
   I("中论", "龙树 造，青目 释，后秦 鸠摩罗什 译", "27 品 · 讲义 4 卷", [XD, BH, JY], href="r/lun-zhonglun-01.html", lect="a/zhonglun.html"),
   I("大智度论", "龙树 造，后秦 鸠摩罗什 译", "100 卷 · 导览 52 卷 · 讲义 51 卷", [XD, BH, DL, JY], lect="a/dazhidu.html",  # 用户 12-16 定从般若时移到这里
     vols=[("序", "r/br-zhidu-xu.html")] + [(str(i), "r/br-zhidu-001.html" if i == 1 else None) for i in range(1, 101)]),
   I("肇论", "后秦 僧肇", "8 篇", [XD, JY], lect="a/zhaolun.html"),
   I("宝藏论", "题 僧肇", "1 卷", [XD, JY], lect="a/baozang.html")]),
 dict(id="weishi", nm="唯识", c="#4a5f73", d="瑜伽行派的论典", items=[
   I("瑜伽师地论", "弥勒 说，唐 玄奘 译", "100 卷 · 思想导览 18 题 · 讲义 8 卷", [XD, BH, DL, JY], lect="a/yuqie.html"),
   I("瑜伽师地论释", "最胜子等 造，唐 玄奘 译", "1 卷", [XD]),
   I("现观庄严论", "弥勒 造颂，法尊 译释", "略释 · 颂文 · 七十义略解", [YW]),
   I("成唯识论证义", "明 王肯堂", "10 卷 · 218 段 · 卷一讲义", [XD, JY], lect="a/weishi-1.html"),
   I("大乘五蕴论 · 大乘广五蕴论", "世亲 造，玄奘 译 · 安慧 造，地婆诃罗 译", "", [YW])]),
]
ZONG = [  # 宗门总论，挂在禅宗谱系后面
   I("宗镜录", "宋 永明延寿 集", "100 卷 · 导览 93 卷 · 讲义 100 卷", [XD, BH, DL, JY], href="r/zm-zongjing-001.html", lect="a/zongjing.html"),
   # 五册讲义；各位祖师在谱系里点名字直接进讲他的那一讲（zhiyue_ren.py）
   I("指月录", "明 瞿汝稷 集", "讲义 卷一至卷五", [JY, YW], href="a/zhiyue.html"),
   I("禅门锻炼说", "清 晦山戒显", "13 篇", [XD]),
   I("万法归心录", "清 超溟", "上中下卷", [XD]),
   I("憨山老人自序年谱实录 · 年谱疏注", "福善 日录，通炯 编 · 福征 述疏", "", [YW]),
]
PANG = [
 dict(id="mi", nm="密乘", c="#6e3a34", d="汉地显密与藏传诸法", items=[
   I("显密圆通成佛心要集", "辽 道殿 集", "2 卷 + 供佛利生仪", [XD]),
   I("大乘要道密集", "元代汉译藏传密法集", "4 册", [XD])]),
 dict(id="dandao", nm="丹道", c="#8a6744", d="《参同契》《悟真篇》与南师推荐的丹经", items=[
   I("参同契阐幽", "东汉 魏伯阳 著，清 朱元育 阐幽", "全文", [XD], note="原稿卷首题“张伯端著”，应为魏伯阳"),
   I("悟真篇阐幽", "宋 张伯端 著，清 朱元育 阐幽", "全文", [XD]),
   I("中和集", "元 李道纯", "6 卷", [XD]),
   I("性命圭旨", "明 · 题尹真人高弟 撰", "元亨利贞四集", [XD]),
   I("乐育堂语录", "清 黄元吉", "18 篇", [XD]),
   I("修真辨难 · 修真后辩", "清 刘一明", "", [XD]),
   I("丹经小品八种", "入药镜、灵源大道歌、翠虚篇、指玄集、规中指南、女丹诗、女功内丹", "", [XD])]),
]


# ---------- 首页目录地图只留四门（用户 12-15 定）：经、论、宗门、旁通，各自成页 ----------
def readable(it):
    """站内可读的数目：书名能点开算 1，分卷方块每个亮的算 1，有讲义算 1。站外（CBETA）不算。"""
    n = 1 if it["href"] and not it["href"].startswith("http") else 0
    n += sum(1 for _, v in (it["vols"] or []) if v)
    return n + (1 if it["lect"] else 0)

def stats(items):
    items = list(items)
    return len(items), sum(1 for i in items if readable(i))

def wushi_items(w):
    if w["id"] == "huayan":
        return [i for g in HY for i in g[2]]
    if w["id"] == "fahua":
        return [i for g in FH for i in g[2]] + [i for _, its in w["groups"] for i in its]
    return [i for _, its in w["groups"] for i in its]
