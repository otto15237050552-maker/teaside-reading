# 全部现代阅读稿 → 阅读页的书目表。md2html.py 按它给 原文/ 里每一卷出一页（有白话的出左右对照页，有导览的另出导览页），
# 同一部书的各卷之间有上一卷、下一卷；gen_data.py 再按它把目录里的分卷方块、卡片和禅宗谱系里的原典点亮。
# 每部书：id（页面地址前缀，r/<id>-<编号>.html）、t（书名）、src（原文/ 下的文件夹，或单个文件的列表）、
#   era（五时或门类）、par（上级页面）、cb（CBETA 编号，可空）、w（编号位数，跟样站已有的地址对齐）、
#   cat（网站目录 catalog.py 里对应的书名；不填就是 t）、juan（按卷分方块：从文件名取卷号的正则）、
#   bh（白话文件名的正则，有就和原文配成对照页）、dl（导览文件夹和取卷号的正则）、only/skip（文件名过滤）、lab（单篇的卷次名）。
import os, re

HY, AH, FD, BR, FH = ("../hy.html", "华严目录"), ("../ahan.html", "阿含时"), ("../fangdeng.html", "方等时"), ("../bore.html", "般若时"), ("../fh.html", "法华目录")
ZG, WS, ZM, MI = ("../lun.html#zhongguan", "中观"), ("../lun.html#weishi", "唯识"), ("../zong.html", "禅宗谱系"), ("../pang.html#mi", "密乘")
NB = ("../fh.html#niepan", "法华涅槃时")
H, X = "华严 现代格式/", "新下载原文_2612/简体/"
ZY = "禅宗祖师 现代格式/祖师语录 现代阅读/"


def B(id, t, src, era, par, cb=None, w=2, **k):
    return dict(id=id, t=t, src=src if isinstance(src, list) else src, era=era, par=par, cb=cb, w=w, **k)


BOOKS = [
 # ---- 华严时 ----
 B("hy-shu", "大方广佛华严经疏", H + "大方广佛华严经疏 现代格式", "华严时", HY, "T1735", 3),
 B("hy-chao", "大方广佛华严经随疏演义钞", H + "大方广佛华严经随疏演义钞 现代格式", "华严时", HY, "T1736", 3),
 B("hy-xuantan", "华严经疏钞玄谈", H + "华严经疏钞玄谈 现代阅读", "华严时", HY),
 B("hy-xyps", "华严经行愿品疏", H + "华严经行愿品疏 现代阅读", "华严时", HY),
 B("hy-xypsc", "华严经行愿品疏钞", H + "华严经行愿品疏钞 现代阅读", "华严时", HY),
 B("hy-xinlun", "新华严经论", "新华严经论 现代格式", "华严时", HY, "T1739", 3),
 B("hy-songshi", "新译华严经七处九会颂释章", [H + "新译华严经七处九会颂释章.txt"], "华严时", HY, "T1870"),
 B("hy-xuanjing", "华严法界玄镜", [H + "法界玄镜 现代阅读.md"], "华严时", HY, "T1883"),
 B("hy-sansheng", "三圣圆融观门", [H + "三圣圆融观门 现代阅读.md"], "华严时", HY, "T1882"),
 B("hy-wuyun", "五蕴观", [H + "五蕴观.txt"], "华严时", HY),
 B("hy-jueyi", "略释新华严经修行次第决疑论", [H + "略释新华严经修行次第决疑论 现代阅读.md"], "华严时", HY, "T1741"),
 B("hy-lvexu", "大方广佛华严经中卷卷大意略叙", [H + "大方广佛华严经中卷卷大意略叙 现代阅读.md"], "华严时", HY, "T1740"),
 B("hy-shiming", "解迷显智成悲十明论", [H + "解迷显智成悲十明论 现代阅读.md"], "华严时", HY, "T1888"),
 B("hy-fajieguan", "注华严法界观门", [H + "华严法界观门 现代阅读.md"], "华严时", HY, "T1884"),
 B("hy-shixuan", "华严一乘十玄门", [H + "华严一乘十玄门 现代阅读.md"], "华严时", HY, "T1868"),
 B("hy-wushiyao", "华严五十要问答", [H + "华严五十要问答.txt"], "华严时", HY, "T1869"),
 B("hy-fenqi", "华严一乘教义分齐章", [H + "华严一乘教义分齐章 现代阅读.md"], "华严时", HY, "T1866"),
 B("hy-zhigui", "华严经旨归", [H + "华严经旨归 现代阅读.md"], "华严时", HY, "T1871"),
 B("hy-gangmu", "华严经文义纲目", [H + "华严经文义纲目 现代阅读.md"], "华严时", HY, "T1734"),
 B("hy-jinshizi", "华严经金师子章注", [H + "金师子章 现代阅读.md"], "华严时", HY, "T1881"),
 B("hy-wangjin", "修华严奥旨妄尽还源观", [H + "妄尽还源观 现代阅读.md"], "华严时", HY, "T1876"),
 B("hy-puxian", "华严经普贤观行法门", [H + "华严经普贤观行法门 现代阅读.md"], "华严时", HY),
 B("hy-gumu", "大方广佛华严经愿行观门骨目", [H + "大方广佛华严经愿行观门骨目 现代阅读.md"], "华严时", HY),
 B("hy-yiji", "大乘起信论义记", [H + "大乘起信论义记.txt"], "华严时", HY, "T1846"),
 B("hy-bieji", "大乘起信论别记", [H + "大乘起信论别记.txt"], "华严时", HY, "T1847"),
 B("hy-xuanyi", "入楞伽心玄义", [H + "入楞伽心玄义 现代阅读.md"], "华严时", HY, "T1790"),
 B("hy-miyan", "大乘密严经疏", [H + "大乘密严经疏.txt"], "华严时", HY),
 # ---- 阿含时 ----
 B("ah-chang", "长阿含经", "阿含 现代阅读/长阿含经 现代阅读", "阿含时", AH, "T0001"),
 B("ah-zhong", "中阿含经", "阿含 现代阅读/中阿含经 现代阅读", "阿含时", AH, "T0026"),
 B("ah-damo", "达摩多罗禅经", "功夫", "阿含时", AH, "T0618", only=r"达摩多罗禅经"),
 B("ah-chanmi", "禅秘要法经", "功夫", "阿含时", AH, "T0613", only=r"禅秘要法经"),
 B("ah-chanfa", "禅法要解", "功夫", "阿含时", AH, "T0616", only=r"禅法要解"),
 B("ah-zuochan", "坐禅三昧经", [X + "08_坐禅三昧经_鸠摩罗什译_T0614.txt"], "阿含时", AH, "T0614"),
 B("ah-xiuxing", "修行道地经", [X + "09_修行道地经_僧伽罗刹造_竺法护译_T0606.txt"], "阿含时", AH, "T0606"),
 B("ah-shelifu", "舍利弗阿毗昙论", "阿含 现代阅读/舍利弗阿毗昙论 现代阅读", "阿含时", AH, "T1548"),
 B("ah-fayun", "阿毗达磨法蕴足论", "阿含 现代阅读/阿毗达磨法蕴足论 现代阅读", "阿含时", AH, "T1537"),
 B("ah-posha", "阿毗达磨大毗婆沙论", "阿含 现代阅读/阿毗达磨大毗婆沙论 现代阅读", "阿含时", AH, "T1545", 3),
 B("ah-jushe", "阿毗达磨俱舍论", "阿含 现代阅读/阿毗达磨俱舍论 现代阅读", "阿含时", AH, "T1558"),
 # ---- 方等时 ----
 B("fd-baoji", "大宝积经", "大宝积经 现代格式", "方等时", FD, "T0310", 3),
 B("fd-daji", "大方等大集经", "大方等大集经 现代格式", "方等时", FD, "T0397"),
 B("fd-jsm", "解深密经", "解深密经 现代阅读", "方等时", FD, "T0676"),
 B("fd-siyi", "思益梵天所问经", "思益梵天所问经 现代阅读", "方等时", FD, "T0586"),
 B("fd-guanfo", "佛说观佛三昧海经", "佛说观佛三昧海经 现代阅读", "方等时", FD, "T0643"),
 B("fd-xindi", "大乘本生心地观经", "大乘本生心地观经 现代格式", "方等时", FD, "T0159"),
 B("fd-jingtu", "净土三经", [X + "03_佛说无量寿经_康僧铠译_T0360.txt", X + "04_佛说观无量寿佛经_畺良耶舍译_T0365.txt",
                         X + "05_佛说阿弥陀经_鸠摩罗什译_T0366.txt"], "方等时", FD,
   lab=["佛说无量寿经", "佛说观无量寿佛经", "佛说阿弥陀经"]),
 B("fd-lengqie", "楞伽经宗通", "楞伽经宗通 现代阅读", "方等时", FD, None, 3, juan=r"卷([一二三四五六七八九十]+)"),
 B("fd-lengyan", "楞严经宗通", "楞严经宗通 现代阅读", "方等时", FD, None, 3, juan=r"^(\d\d) ",
   skip=r"本卷目录|分课目录|总目录|导读讲义"),
 # ---- 般若时 ----
 B("br-jgzt", "金刚经宗通", "金刚经宗通 现代阅读", "般若时", BR, None, 2, juan=r"^\d+-(宗通缘起|卷[一二三四五六七])", skip=r"导读讲义"),
 B("br-jingangzhu", "金刚经注", ["僧肇 现代阅读/金刚经注 僧肇 现代标点整理.md"], "般若时", BR),
 # ---- 法华涅槃时 ----
 B("fh-xuanyi", "妙法莲华经玄义", "法华 现代格式/妙法莲华经玄义 现代格式", "法华涅槃时", FH, "T1716", 1),
 B("fh-shiqian", "法华玄义释签", "法华 现代格式/妙法莲华经玄义释签 现代格式", "法华涅槃时", FH, "T1717"),
 B("fh-wenju", "妙法莲华经文句", "法华 现代格式/妙法莲华经文句 现代格式", "法华涅槃时", FH, "T1718", 1),
 B("fh-wenjuji", "法华文句记", "法华 现代格式/妙法莲华经文句记 现代格式", "法华涅槃时", FH, "T1719", 1),
 B("fh-dayi", "法华经大意", ["法华 现代格式/法华经大意 现代阅读版.md"], "法华涅槃时", FH),
 B("fh-zhiguan", "摩诃止观", "法华 现代格式/摩诃止观 现代格式", "法华涅槃时", FH, "T1911", 1),
 B("fh-fuxing", "止观辅行传弘决", "法华 现代格式/止观辅行传弘决 现代格式", "法华涅槃时", FH, "T1912", 1),
 B("fh-souyao", "止观辅行搜要记", "法华 现代格式/止观辅行搜要记 现代格式", "法华涅槃时", FH),
 B("fh-zhiguandayi", "止观大意", ["法华 现代格式/止观大意 现代阅读版.md"], "法华涅槃时", FH, "T1914"),
 B("fh-kejie", "止观科节", [H + "止观科节.txt"], "法华涅槃时", FH),
 B("fh-chanmen", "释禅波罗蜜次第法门", "法华 现代格式/释禅波罗蜜次第法门 现代格式", "法华涅槃时", FH, "T1916", 1),
 B("fh-liumiao", "六妙法门", ["法华 现代格式/六妙法门 现代阅读版.md"], "法华涅槃时", FH, "T1917"),
 B("fh-xiaozhiguan", "修习止观坐禅法要", ["法华 现代格式/小止观 现代格式/01 小止观 现代阅读版.md"], "法华涅槃时", FH, "T1915",
   cat="修习止观坐禅法要（小止观）"),
 B("fh-shizhong", "始终心要", ["法华 现代格式/小止观 现代格式/02 始终心要 现代阅读版.md"], "法华涅槃时", FH, "T1938"),
 B("fh-fayaoji", "止观坐禅法要记", ["法华 现代格式/小止观 现代格式/03 止观坐禅法要记 现代阅读版.md"], "法华涅槃时", FH),
 B("fh-tongli", "天台止观统例", ["法华 现代格式/小止观 现代格式/04 天台止观统例 现代阅读版.md"], "法华涅槃时", FH),
 B("fh-koujue", "天台智者大师禅门口诀", ["禅宗祖师 现代格式/指月录公案/天台智者大师禅门口诀 现代阅读版.md"], "法华涅槃时", FH, "T1919"),
 B("fh-sijiaoyi", "四教义", "法华 现代格式/四教义 现代格式", "法华涅槃时", FH, "T1929"),
 B("fh-sinianchu", "四念处", "法华 现代格式/四念处 现代格式", "法华涅槃时", FH, "T1918"),
 B("fh-cimen", "法界次第初门", "华严 现代格式/法界次第初门 现代阅读", "法华涅槃时", FH, "T1925"),  # 法华文件夹另有一份旧版，这份带小标题和脚注
 B("nb-niepan", "大般涅槃经", "大般涅槃经 现代格式", "法华涅槃时", NB, "T0374"),
 # ---- 论 ----
 B("lun-zhonglun", "中论", "中论 现代阅读", "论 · 中观", ZG, "T1564", bh=r"\s+现代白话$"),
 B("br-zhidu", "大智度论", "大智度论 现代格式", "论 · 中观", ZG, "T1509", 3, bh=r" 现代白话译文$",
   dl=("大智度论 现代格式/新建文件夹", r"卷(\d+)")),
 B("lun-zhaolun", "肇论", "僧肇 现代阅读/肇论 现代阅读版", "论 · 中观", ZG, "T1858"),
 B("lun-baozang", "宝藏论", ["僧肇 现代阅读/宝藏论 原文整理.md"], "论 · 中观", ZG, "T1857"),
 B("lun-yuqie", "瑜伽师地论", "瑜伽师地论 现代格式", "论 · 唯识", WS, "T1579", 3, bh=r" 现代白话译文$", skip=r"瑜伽师地论释",
   dl=("瑜伽师地论 现代格式/thought-guides", r"^卷(\d+)-思想脉络导览$"),
   gl=[("瑜伽师地论 现代格式/condensed_overviews/瑜伽师地论全书浓缩概览.md", "lun-yuqie-gailan", "全书浓缩概览")]),
 B("lun-yuqieshi", "瑜伽师地论释", ["瑜伽师地论 现代格式/瑜伽师地论释_现代阅读版.md"], "论 · 唯识", WS, "T1580"),
 B("lun-weishi", "成唯识论证义", "成唯识论证义 现代阅读", "论 · 唯识", WS, None, 3, juan=r"^(\d\d)-卷"),
 B("lun-wuyun", "大乘五蕴论 · 大乘广五蕴论", [X + "06_大乘五蕴论_世亲造_玄奘译_T1612.txt", X + "07_大乘广五蕴论_安慧造_地婆诃罗译_T1613.txt"],
   "论 · 唯识", WS, lab=["大乘五蕴论", "大乘广五蕴论"]),
 # ---- 宗门总论 ----
 B("zm-zongjing", "宗镜录", "宗镜录 现代格式", "宗门", ZM, "T2016", 3, bh=r" 现代白话译文$",
   dl=("宗镜录 现代格式/新建文件夹", r"卷(\d+)")),
 B("zm-duanlian", "禅门锻炼说", "禅海蠡测推荐典籍 现代阅读/禅门锻炼说 现代阅读", "宗门", ZM),
 B("zm-wanfa", "万法归心录", "禅海蠡测推荐典籍 现代阅读/万法归心录 现代阅读", "宗门", ZM),
 B("zm-hanshan", "憨山老人自序年谱实录 · 年谱疏注", [X + "01_憨山老人自序年谱实录_福善通炯日录_出自憨山老人梦游集卷53-55_X1456.txt",
                                                X + "02_憨山大师年谱疏注_福善记录_福征述疏_B0085.txt"], "宗门", ZM,
   lab=["憨山老人自序年谱实录", "憨山大师年谱疏注"]),
 # ---- 旁通 · 密乘 ----
 B("pang-xianmi", "显密圆通成佛心要集", "显密圆通成佛心要集 现代格式", "密乘", MI, "T1955"),
 B("pang-yaodao", "大乘要道密集", "密宗 现代阅读/大乘要道密集_现代阅读版", "密乘", MI),
]

# 禅宗谱系里的原典（gen_data.py 里 Y("…") 的书名）→ 祖师语录文件
def Z(y, id, files, cb=None, t=None, lab=None):
    return B(id, t or y, [ZY + f + " 现代阅读.md" for f in files], "宗门", ZM, cb, zen=y, lab=lab)

BOOKS += [
 Z("少室六门", "zm-shaoshi", ["少室六门"], "T2009"),
 Z("二入四行观", "zm-sixing", ["菩提达磨大师略辨大乘入道四行观"], t="菩提达磨大师略辨大乘入道四行观"),
 Z("达摩禅师观门", "zm-guanmen", ["南天竺国菩提达摩禅师观门"], "T2832", t="南天竺国菩提达摩禅师观门"),
 Z("无心论", "zm-wuxin", ["无心论"], "T2831"),
 Z("略说修道明心要法", "zm-xiudao", ["略说修道明心要法"]),
 Z("答向居士书", "zm-xiangjushi", ["答向居士书"]),
 Z("信心铭", "zm-xinxinming", ["信心铭"], "T2010"),
 Z("入道安心要方便法门", "zm-anxin", ["入道安心要方便法门"]),
 Z("最上乘论", "zm-zuishang", ["最上乘论"], "T2011"),
 Z("六祖坛经", "zm-tanjing", ["六祖大师法宝坛经"], "T2008", t="六祖大师法宝坛经"),
 Z("金刚经口诀", "zm-koujue", ["金刚经口诀"]),
 Z("金刚经解义", "zm-jieyi", ["金刚经解义卷上", "金刚经解义卷下"], lab=["卷上", "卷下"]),
 Z("马祖语录", "zm-mazu", ["马祖道一禅师广录"], t="马祖道一禅师语录"),
 Z("百丈语录", "zm-baizhang", ["洪州百丈山大智禅师语录"], t="洪州百丈山大智禅师语录"),
 Z("百丈广录卷三", "zm-baizhang3", ["百丈广录卷三"]),
 Z("传心法要", "zm-chuanxin", ["黄檗山断际禅师传心法要"], "T2012A", t="黄檗山断际禅师传心法要"),
 Z("宛陵录", "zm-wanling", ["黄檗断际禅师宛陵录"], "T2012B", t="黄檗断际禅师宛陵录"),
 Z("临济录", "zm-linji", ["镇州临济慧照禅师语录"], "T1985", t="镇州临济慧照禅师语录"),
 Z("沩山语录", "zm-guishan", ["潭州沩山灵祐禅师语录"], "T1989", t="潭州沩山灵祐禅师语录"),
 Z("仰山语录", "zm-yangshan", ["袁州仰山慧寂禅师语录"], "T1990", t="袁州仰山慧寂禅师语录"),
 Z("赵州语录", "zm-zhaozhou", ["赵州和尚语录"], t="赵州和尚语录"),
 Z("顿悟入道要门论", "zm-dunwu", ["顿悟入道要门论卷上"], lab=["卷上"]),
 Z("诸方门人参问语录", "zm-zhufang", ["诸方门人参问语录卷下"], lab=["卷下"]),
 Z("洞山语录", "zm-dongshan", ["瑞州洞山良价禅师语录"], "T1986A", t="瑞州洞山良价禅师语录"),
 Z("曹山语录（上下）", "zm-caoshan", ["抚州曹山本寂禅师语录卷上", "抚州曹山本寂禅师语录卷下"], "T1987A",
   t="抚州曹山本寂禅师语录", lab=["卷上", "卷下"]),
 Z("云门广录", "zm-yunmen", ["云门匡真禅师广录"], "T1988", t="云门匡真禅师广录"),
 Z("文益语录", "zm-wenyi", ["金陵清凉院文益禅师语录"], "T1991", t="金陵清凉院文益禅师语录"),
]

# 指月录公案：一位祖师一篇，挂在谱系里这位祖师名下（gen_data.py 里的 G 标记）
ZHIYUE = {"临济义玄": "linji", "丹霞天然": "danxia", "云居道膺": "yunju", "云门文偃": "yunmen", "仰山慧寂": "yangshan",
          "南岳怀让": "nanyue", "南阳慧忠": "huizhong", "向居士": "xiangjushi", "大梅法常": "damei", "大珠慧海": "dazhu",
          "天王道悟": "tianwang", "天皇道悟": "tianhuang", "夹山善会": "jiashan", "庞蕴": "pangyun", "德山宣鉴": "deshan",
          "投子大同": "touzi", "曹山本寂": "caoshan", "杨岐方会": "yangqi", "永嘉玄觉": "yongjia", "沩山灵祐": "guishan",
          "牛头法融": "niutou", "疏山匡仁": "shushan", "百丈怀海": "baizhang", "石头希迁": "shitou", "石巩慧藏": "shigong",
          "药山惟俨": "yaoshan", "西堂智藏": "xitang", "雪峰义存": "xuefeng", "青原行思": "qingyuan", "香严智闲": "xiangyan",
          "马祖道一": "mazu", "黄龙慧南": "huanglong"}
ZHIYUE_ALIAS = {"庞蕴居士": "庞蕴"}  # 谱系里的名字 → 文件名
for k, v in ZHIYUE.items():
    BOOKS.append(B(f"zm-zy-{v}", f"指月录 · {k}", [f"禅宗祖师 现代格式/指月录公案/{k} 现代阅读.md"], "宗门", ZM, zy=k, lab=["公案"]))

# ---------- 编号与卷次 ----------
CNUM = {c: i for i, c in enumerate("〇一二三四五六七八九", 0)}


def cn2int(s):
    if not s:
        return 0
    if s.isdigit():
        return int(s)
    n, cur = 0, 0
    for ch in s:
        if ch == "百":
            n += (cur or 1) * 100; cur = 0
        elif ch == "十":
            n += (cur or 1) * 10; cur = 0
        else:
            cur = CNUM.get(ch, 0)
    return n + cur


def int2cn(n):
    if n <= 10:
        return "〇一二三四五六七八九十"[n]
    if n < 20:
        return "十" + "一二三四五六七八九"[n - 11]
    if n < 100:
        return "一二三四五六七八九"[n // 10 - 1] + "十" + ("" if n % 10 == 0 else int2cn(n % 10))
    r = n % 100
    return int2cn(n // 100) + "百" + ("" if r == 0 else ("零" + int2cn(r) if r < 10 else ("一" + int2cn(r) if r < 20 else int2cn(r))))


PART = {"上": 1, "中": 2, "下": 3, "A": 1, "B": 2, "C": 3, "D": 4, "E": 5, "F": 6}
SUFFIX = re.compile(r"[\s_·（(]*(现代阅读版|现代阅读|现代格式|现代标点整理|原文整理|分段译读)[)）]?")
END = 9999  # 后序、附录排最后


def stem(f):
    return re.sub(r"\.(md|txt)$", "", os.path.basename(f))


def key(f, book):
    """文件名 → (卷, 之几, 第几册)。序排最前，后序、附录排最后。"""
    s = SUFFIX.sub(" ", stem(f)).replace(book, "", 1)
    if re.search(r"后序|^\s*附录", s):
        return (END, 0, 0)
    m = re.search(r"卷第([一二三四五六七八九十百]+)(?:之([一二三四五六七八九十]+))?(?:（([上中下])）)?", s)
    if m:
        return (cn2int(m.group(1)), cn2int(m.group(2)), PART.get(m.group(3), 0))
    m = re.search(r"第([一二三四五六七八九十]+)册", s)
    if m:
        return (cn2int(m.group(1)), 0, 0)
    ds = re.findall(r"\d+", s)
    if ds:
        m = re.search(r"\d+\s*([A-F])\b", s)
        return (int(ds[0]), int(ds[1]) if len(ds) > 1 and not m else 0, PART[m.group(1)] if m else 0)
    m = re.search(r"卷([上中下])", s)
    if m:
        return (PART[m.group(1)], 0, 0)
    if "序" in s:
        return (-1, 0, 0)
    return (0, 0, 0)


def token(k, w):
    a, b, c = k
    t = "xu" if a < 0 else "fu" if a == END else f"{a:0{w}d}"
    return t + (f"-{b}" if b else "") + ("abcdef"[c - 1] if c else "")


def part(r, n):
    """同一卷分几册时第 r 册（从 0 数）的叫法。"""
    return "上下"[r] if n == 2 else "上中下"[r] if n == 3 else f"之{r + 1}" if n > 3 else ""


def short(k, r, n, lab):
    m = re.fullmatch(r"卷?([上中下])", lab)
    if m:
        return m.group(1)
    a, b, c = k
    if a < 0 or (a == 0 and "序" in lab):
        return "序"
    if a == END:
        return "附"
    return f"{a}" + (f"之{b}" if b else "") + (part(r, n) if c else "")


def h1(path):
    with open(path, encoding="utf-8", errors="replace") as fh:
        for i, line in enumerate(fh):
            if line.startswith("# "):
                return line[2:].strip()
            if i > 40:
                break
    return ""


def label(path, book):
    """卷次名：取文件第一个一级标题，去掉书名、“现代阅读”之类的后缀和行首编号。取不到就是空串。"""
    t = SUFFIX.sub("", h1(path))
    for b in (book, book.split(" · ")[0], "《" + book + "》"):
        if t.startswith(b):
            t = t[len(b):]
    t = re.sub(r"^[\s·:：　\-_]+|[\s·:：　]+$", "", t)
    if t.startswith("来源") or re.fullmatch(r"\d+\s*[A-F]?", t):
        return ""
    m = re.search(r"卷第[一二三四五六七八九十百〇]+", t)
    if m and m.start() and not re.search(r"[\s·　：:]", t[:m.start()]):
        t = t[m.start():]  # 贞元新译华严经疏卷第二 → 卷第二
    t2 = re.sub(r"^(?:第?\d+[篇课]?|[^\s　]{1,6}\s+\d+(?:-\d+)?)[\s　_、.\-]+", "", t)  # 01 说法的场景 / 楞严经 01　宗通缘起 / 第1篇　…
    return t2 or t


def kname(k):
    a, b, c = k
    if a < 0:
        return "序"
    if a == 0 or a == END:
        return ""
    return f"卷第{int2cn(a)}" + (f"之{int2cn(b)}" if b else "")


def juan_name(j):
    """分卷方块上的字：00/宗通缘起 → 缘起，01 → 1，卷三 → 三。"""
    if j.isdigit():
        return "缘起" if int(j) == 0 else str(int(j))
    return "缘起" if "缘起" in j else j.replace("卷", "")


def scan(root):
    """→ [dict(book, pages=[dict(slug, src, label, short, juan, bh, dl)])]，路径都相对 root（原文/）。"""
    out = []
    for bk in BOOKS:
        src = bk["src"]
        if isinstance(src, list):
            files = [f for f in src if os.path.exists(os.path.join(root, f))]
        else:
            d = os.path.join(root, src)
            if not os.path.isdir(d):
                continue
            files = []
            for r, ds, fs in os.walk(d):
                if bk.get("dl") and os.path.normpath(r).startswith(os.path.normpath(os.path.join(root, bk["dl"][0]))):
                    continue
                for f in fs:
                    rel = os.path.relpath(os.path.join(r, f), root)
                    if not f.endswith((".md", ".txt")) or f == "README.md":
                        continue
                    if bk.get("only") and not re.search(bk["only"], f):
                        continue
                    if bk.get("skip") and re.search(bk["skip"], rel):
                        continue
                    if bk.get("bh") and re.search(bk["bh"], stem(f)):
                        continue
                    if os.path.relpath(r, root) != src and not bk.get("juan") and not bk.get("deep"):
                        continue  # 只要这一层的文件（子文件夹是导览、讲义副本之类）
                    files.append(rel)
        if not files:
            continue
        bh = {}
        if bk.get("bh"):
            for f in os.listdir(os.path.join(root, src)):
                if re.search(bk["bh"], stem(f)):
                    bh[key(f, bk["t"])[:1]] = os.path.join(src, f)
        dl = {}
        if bk.get("dl"):
            dd, rx = bk["dl"]
            for r, _, fs in os.walk(os.path.join(root, dd)):
                for f in fs:
                    m = re.search(rx, stem(f))
                    if m and f.endswith(".md"):
                        dl[int(m.group(1))] = os.path.relpath(os.path.join(r, f), root)
        if isinstance(src, list):
            ks = [(i + 1, 0, 0) for i in range(len(files))] if len(files) > 1 else [(0, 0, 0)]
        else:
            ks = [key(f, bk["t"]) for f in files]
            if {k[0] for k in ks} == {1, 3}:  # 只有卷上、卷下
                ks = [(2, 0, 0) if k[0] == 3 else k for k in ks]
        pages = sorted(zip(ks, files))
        n1 = len(pages) == 1
        parts = {}
        for k, _ in pages:
            if k[2]:
                parts.setdefault(k[:2], []).append(k[2])
        labs = []
        for i, (k, f) in enumerate(pages):
            if bk.get("lab") and i < len(bk["lab"]):
                labs.append(bk["lab"][i])
            elif n1:
                labs.append("全文")
            else:
                labs.append(label(os.path.join(root, f), bk["t"]) or kname(k) or "全文")
        # 只剩书名的（演义钞第一卷标题没有“卷第一”）换成卷次；同名的（一卷分两册，标题一样）补上上、下
        heads = {l[:l.index("卷第")] for l in (SUFFIX.sub("", h1(os.path.join(root, f))) for _, f in pages) if "卷第" in l and l.index("卷第")}
        for i, (k, f) in enumerate(pages):
            if labs[i] in heads:
                labs[i] = kname(k) or labs[i]
        for i, (k, f) in enumerate(pages):
            if k[2] and labs.count(labs[i]) > 1:
                ps_ = sorted(parts[k[:2]])
                p_ = part(ps_.index(k[2]), len(ps_))
                labs[i] += f"（{p_}）" if len(ps_) <= 3 else p_
        seen, ps = set(), []
        for i, (k, f) in enumerate(pages):
            tok = "" if n1 else token(k, bk["w"])
            if tok in seen:
                tok = f"{tok}-{i}"
            seen.add(tok)
            slug = bk["id"] + (f"-{tok}" if tok else "")
            juan = None
            if bk.get("juan"):
                jm = re.search(bk["juan"], os.path.relpath(f, src).replace(os.sep, "/"))
                juan = juan_name(jm.group(1)) if jm else ""
            ps_ = sorted(parts.get(k[:2], []))
            sh = "全" if n1 else short(k, ps_.index(k[2]) if k[2] else 0, len(ps_), labs[i])
            ps.append(dict(slug=slug, src=f, label=labs[i], short=sh, juan=juan, bh=bh.get(k[:1]), dl=dl.get(k[0])))
        gl = [dict(slug=g[1], src=g[0], label=g[2]) for g in bk.get("gl", []) if os.path.exists(os.path.join(root, g[0]))]
        out.append(dict(book=bk, pages=ps, guides=gl))
    return out
