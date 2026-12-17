"""讲义 ↔ foss 原文 配对表。
用法：python3 pairs.py <讲义根> <foss根> [--list]
输出 JSON：{讲义相对路径: [{"f": 原文相对路径, "sec": 可选，章节选择}]}
--list 只打印去重后的原文相对路径，一行一个（用来挑要取的文件）。
只用标准库，本机和云端都能跑。
"""
import html
import json
import os
import re
import sys

CN = {'一': 1, '二': 2, '三': 3, '四': 4, '五': 5, '六': 6, '七': 7, '八': 8, '九': 9, '十': 10}

# 不配原文：讲南师的几份，以及整部书层面的页
NO_APX = ('南怀瑾', '南师', '通读卡', '导读标准', '导读目录', '累积表', '累积总表', '阅读底本', '说法稿', '象数工具箱')

CHAN = [  # (讲义名里的关键词, [原文文件])
    ('临济录', ['镇州临济慧照禅师语录']),
    ('二祖慧可', ['略说修道明心要法', '答向居士书']),
    ('云门文偃', ['云门匡真禅师广录']),
    ('传心法要', ['黄檗山断际禅师传心法要']),
    ('宛陵录', ['黄檗断际禅师宛陵录']),
    ('入道安心', ['入道安心要方便法门']),
    ('少室六门', ['少室六门']),
    ('最上乘论', ['最上乘论']),
    ('曹山本寂', ['抚州曹山本寂禅师语录卷上', '抚州曹山本寂禅师语录卷下']),
    ('洞山良价', ['瑞州洞山良价禅师语录']),
    ('百丈怀海', ['洪州百丈山大智禅师语录', '百丈广录卷三']),
    ('顿悟要门', ['顿悟入道要门论卷上', '诸方门人参问语录卷下']),
    ('马祖语录', ['马祖道一禅师广录']),
]
CHAN_DIR = '禅宗祖师 现代格式/祖师语录 现代阅读'


def cn2int(s):
    """一…九十九"""
    if '十' not in s:
        return CN[s]
    a, _, b = s.partition('十')
    return (CN[a] if a else 1) * 10 + (CN[b] if b else 0)


def text_of(path, n=30000):
    t = open(path, encoding='utf-8', errors='replace').read()
    t = re.sub(r'<style.*?</style>|<script.*?</script>', '', t, flags=re.S)
    t = html.unescape(re.sub(r'<[^>]+>', ' ', t))
    return re.sub(r'\s+', ' ', t)[:n]


def ls(F, d):
    p = os.path.join(F, d)
    return sorted(os.listdir(p)) if os.path.isdir(p) else []


def numbered(F, d, lo, hi, skip='现代白话'):
    out = []
    for n in ls(F, d):
        m = re.match(r'(\d+)', n)
        if m and lo <= int(m.group(1)) <= hi and n.endswith('.md') and skip not in n:
            out.append({'f': f'{d}/{n}'})
    return out


def lengyan(F, H, rel):
    # 头部：「第1–3讲：009–011、019、021 ·」
    t = text_of(os.path.join(H, rel), 3000)
    m = re.search(r'第1[–-]\d+讲：([0-9、–\-\s]+?)\s*·', t)
    if not m:
        return []
    want = []
    for tok in re.split(r'[、\s]+', m.group(1).strip()):
        r = re.fullmatch(r'(\d{3})[–](\d{3})', tok)
        if r:
            want += [f'{i:03d}' for i in range(int(r.group(1)), int(r.group(2)) + 1)]
        elif tok:
            want.append(tok)
    base = '楞严经宗通 现代阅读'
    files = [(d, n) for d in ls(F, base) if re.match(r'\d\d ', d) for n in ls(F, f'{base}/{d}')]
    out = []
    for w in want:
        hit = [f'{base}/{d}/{n}' for d, n in files if n.startswith(w + ' ')]
        out += [{'f': h, 'drop_nanshi': True} for h in hit[:1]]
    return out


def pair(H, F, rel):
    name = os.path.basename(rel)
    if any(k in name for k in NO_APX):
        return []
    if '中论' in rel:
        m = re.search(r'卷([一二三四])', name)
        lo, hi = {1: (0, 5), 2: (6, 13), 3: (14, 21), 4: (22, 27)}[CN[m.group(1)]]
        return numbered(F, '中论 现代阅读', lo, hi)
    if '解深密经' in rel:
        m = re.search(r'卷([一二三四五])', name)
        lo, hi = {1: (1, 5), 2: (6, 14), 3: (15, 27), 4: (28, 38), 5: (39, 46)}[CN[m.group(1)]]
        return numbered(F, '解深密经 现代阅读', lo, hi)
    if '成唯识论证义' in name:
        d = '成唯识论证义 现代阅读/01-卷一'
        return [{'f': f'{d}/{n}'} for n in ls(F, d) if n.endswith('.md')]
    if '瑜伽师地论' in name:
        m = re.search(r'卷(0\d\d)', name)
        if m:
            v = int(m.group(1))
        else:
            v = cn2int(re.search(r'卷([一二三四五六七八九十]+)', name).group(1))
        return [{'f': f'瑜伽师地论 现代格式/瑜伽师地论卷{v:03d} 现代阅读版.md'}]
    if '金刚经宗通' in rel and '精读' in name:
        t = text_of(os.path.join(H, rel), 3000)
        m = re.search(r'第\s*(\d+)(?:\s*[–-]\s*(\d+))?\s*篇', t)
        if not m:
            return []
        return numbered(F, '金刚经宗通 现代阅读', int(m.group(1)), int(m.group(2) or m.group(1)))
    if '楞严经宗通' in rel and '精读讲义' in name:
        return lengyan(F, H, rel)
    if '参同契阐幽' in rel and '精读' in name:
        m = re.search(r'第\d+讲_(.+)\.html', name)
        return [{'f': '道家 现代阅读/参同契阐幽 现代阅读.md', 'sec': m.group(1)}]
    if name.startswith('僧肇'):
        if '宝藏论' in name:
            return [{'f': '僧肇 现代阅读/宝藏论 原文整理.md'}]
        if '肇论' in name:
            d = '僧肇 现代阅读/肇论 现代阅读版'
            return [{'f': f'{d}/{n}'} for n in ls(F, d) if n.endswith('.md')]
        if '金刚经注' in name:
            return [{'f': '僧肇 现代阅读/金刚经注 僧肇 现代标点整理.md'}]
    if '永嘉集' in name:
        return numbered(F, '永嘉集 现代阅读', 2, 13)
    if '佛法要领' in name:
        return [{'f': '禅宗祖师 现代格式/刘洙源_佛法要领_现代阅读版_笔记标注.md'}]
    if '功勋五位' in name:
        return [{'f': f'{CHAN_DIR}/瑞州洞山良价禅师语录 现代阅读.md', 'sec': '五位颂与宝镜三昧'}]
    for key, srcs in CHAN:
        if key in name:
            return [{'f': f'{CHAN_DIR}/{s} 现代阅读.md'} for s in srcs]
    return []


def main():
    H, F = sys.argv[1], sys.argv[2]
    rels = []
    for root, _, fs in os.walk(H):
        for n in fs:
            if n.endswith('.html'):
                rels.append(os.path.relpath(os.path.join(root, n), H))
    res = {r: pair(H, F, r) for r in sorted(rels)}
    if '--list' in sys.argv:
        seen = []
        for v in res.values():
            for it in v:
                if it['f'] not in seen:
                    seen.append(it['f'])
        for f in seen:
            print(f + ('' if os.path.exists(os.path.join(F, f)) else '\tMISSING'))
    else:
        print(json.dumps(res, ensure_ascii=False, indent=1))


if __name__ == '__main__':
    main()
