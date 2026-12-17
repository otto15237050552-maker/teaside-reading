# 把作者电脑上的讲义和现代阅读稿拷进仓库：python 工具/import.py <讲义根> <foss根> [--dry]
#   讲义根：“2612 claude出品”，拷到 讲义/（保留原来的子文件夹和文件名，build.py 靠这些路径配对）
#   foss根：“foss 现代格式”，只拷 .md/.txt 和图片（原文里引用的附图），拷到 原文/
# --dry：只列出会拷什么、跳过什么，不动文件。先跑一遍 --dry 看清单，没问题再正式跑。
# 拷的时候顺手把文字里的本机路径（C:\Users\某某\Desktop\…、file:///C:/Users/…）删到只剩 Desktop 以下那段，
# 仓库公开后不留本机用户名；链接靠文件名配对（build.py），删前缀不影响。现代阅读稿里指向本机文件的 md 链接只留文字。
import os, re, shutil, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
args = [a for a in sys.argv[1:] if not a.startswith('--')]
if len(args) != 2:
    sys.exit('用法：python 工具/import.py <讲义根> <foss根> [--dry]')
H, F = args
DRY = '--dry' in sys.argv

# 不进仓库的（上架清单 2026-12-17，并按作者电脑上 foss 的实际目录补过；路径里含这些字就跳过）
SKIP_JY = {
    '参同契阐幽': '参同契讲义，内容还在商榷',
    '南怀瑾': '讲南师的，近人著作', '南师': '讲南师的，近人著作', '般若正观': '讲南师的，近人著作',
}
SKIP_YW = {
    '南怀瑾': '近人著作', '南师': '近人著作', '萧天石': '近人著作', '刘立千': '近人著作', '休息论': '近人著作',
    '心性休息': '近人著作', '幻化网': '近人著作', '元音': '近人著作', '贡噶': '近人著作', '大手印': '近人著作',
    '现观庄严': '法尊译释，还在版权期', '法尊': '法尊译著，还在版权期',
    '_Markdown': '萧天石著作（道家 现代阅读 下五个 _Markdown 文件夹）',
    '闭关指导': '南怀瑾讲课记录', '讲座': '南怀瑾讲课记录', '20讲': '南怀瑾讲课记录',
    '繁体': '和简体重复',
    '佛法要领': '虚云老和尚的序还没定，先不放',
    '111提示词': '工作笔记，不是原文', '规划': '工作笔记，不是原文', '新建 文本文档': '工作笔记，不是原文',
    '整理记录': '工作笔记，不是原文', '导读标准': '工作笔记，不是原文',
    'teacher-route': '工作笔记，不是原文', 'volume-structure': '工作笔记，不是原文', '进度': '工作笔记，不是原文',
    '编制数据': '工作笔记，不是原文',
    '丹道': '丹道一门先不放', '阐幽': '丹道一门先不放', '中和集': '丹道一门先不放', '性命圭旨': '丹道一门先不放',
    '乐育堂': '丹道一门先不放', '修真': '丹道一门先不放', '丹经': '丹道一门先不放', '女丹': '丹道一门先不放',
    '女功': '丹道一门先不放', '入药镜': '丹道一门先不放', '灵源大道歌': '丹道一门先不放', '翠虚篇': '丹道一门先不放',
    '指玄': '丹道一门先不放', '规中指南': '丹道一门先不放',
}
TEXT = ('.html', '.htm', '.md', '.txt', '.css', '.js', '.json', '.svg')
IMG = ('.png', '.jpg', '.jpeg', '.gif', '.webp', '.svg')
# 指向本机盘符的图片（原文里偶有，如 D:/…/原书图像/T47p0537_01.gif）：图不在原文文件夹里，换成一句说明
DRIVE_IMG = re.compile(r'!\[([^\]]*)\]\(<?[A-Za-z]:[\\/].*?([^/\\()]+)\.(?:gif|png|jpe?g|webp)>?\)', re.I)
DRIVE = re.compile(r'(?<![A-Za-z])[A-Za-z]:(?:\\|/(?!/))')
LOCAL = re.compile(r'(?:file:/{2,3})?[A-Za-z]:[\\/]+Users[\\/]+[^\\/"\'<>\s]+[\\/]+(?:Desktop[\\/]+)?', re.I)
# 现代阅读稿里指向本机文件的 md 链接（[原论卷8 L114](<Documents/…/瑜伽师地论卷8.txt:114>)、[本卷目录](<00 本卷目录.md>)）只留文字；
# 网址、页内锚点、图片不动
MDLINK = re.compile(r'(?<!!)\[([^\]\n]+)\]\((?!https?:|#|mailto:)(?:<[^>\n]*>|[^)\s]*)(?:\s+"[^"\n]*")?\)')


def why(rel, table):
    for k, v in table.items():
        if k in rel:
            return f'{v}（含“{k}”）'
    return None


def walk(src, dst, table, exts=None):
    took, skipped, cleaned = [], {}, 0
    for r, ds, fs in os.walk(src):
        ds.sort()
        for f in sorted(fs):
            p = os.path.join(r, f)
            rel = os.path.relpath(p, src)
            if exts and not f.lower().endswith(exts):
                skipped.setdefault('不是 md/txt/图片', []).append(rel)
                continue
            w = why(rel, table)
            if w:
                skipped.setdefault(w, []).append(rel)
                continue
            took.append(rel)
            if DRY:
                continue
            q = os.path.join(dst, rel)
            os.makedirs(os.path.dirname(q), exist_ok=True)
            if f.lower().endswith(TEXT):
                s = open(p, encoding='utf-8', errors='surrogateescape').read()
                t = DRIVE_IMG.sub(lambda m: f'（原书附图 {m.group(2)}，未收，见 CBETA 原书）', s)
                t = LOCAL.sub('', t)
                if f.lower().endswith('.md') and exts:
                    t = MDLINK.sub(r'\1', t)
                cleaned += t != s
                open(q, 'w', encoding='utf-8', errors='surrogateescape', newline='').write(t)
            else:
                shutil.copy2(p, q)
    return took, skipped, cleaned


def report(name, src, took, skipped, cleaned):
    print(f'\n== {name}：{src}')
    print(f'进仓库 {len(took)} 个文件' + ('' if DRY else f'，其中 {cleaned} 个删了本机路径'))
    top = {}
    for rel in took:
        k = rel.split(os.sep)[0]
        top[k] = top.get(k, 0) + 1
    for k, n in sorted(top.items()):
        print(f'   {n:5d}  {k}')
    for w, rels in skipped.items():
        print(f'跳过 {len(rels)} 个：{w}')
        for rel in rels[:8]:
            print(f'        {rel}')
        if len(rels) > 8:
            print(f'        …… 另 {len(rels) - 8} 个')


for name, src, dst, table, exts in [('讲义', H, os.path.join(ROOT, '讲义'), SKIP_JY, None),
                                    ('原文', F, os.path.join(ROOT, '原文'), SKIP_YW, ('.md', '.txt') + IMG)]:
    report(name, src, *walk(src, dst, table, exts))

if not DRY:  # 查一遍还有没有本机路径漏网
    left = []
    for d in ('讲义', '原文'):
        for r, _, fs in os.walk(os.path.join(ROOT, d)):
            for f in fs:
                if f.lower().endswith(TEXT):
                    s = open(os.path.join(r, f), encoding='utf-8', errors='surrogateescape').read()
                    if re.search(r'Users[\\/]', s) or DRIVE.search(s):
                        left.append(os.path.relpath(os.path.join(r, f), ROOT))
    print(f'\n还含本机路径（Users\\ 或盘符路径）的文件：{len(left)} 个', *left[:30], sep='\n  ')
