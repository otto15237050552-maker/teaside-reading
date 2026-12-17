# 原文、白话两份 md 逐段对齐，出左右对照页（用户 12-16 要求：大智度论原文和白话写成两栏，每段对齐，白话可以隐藏；序和卷一分开）。
# 对齐分两层：
#   1. 小标题：层级序列一样就逐个配对；不一样（白话多一层章名、原文多一节目录）按标题用字和正文长短配，允许一边落空。
#      白话稿末尾多出的“底本与译注”单独处理。
#   2. 段落：同一小标题下，两边的段落用动态规划配对，允许一对一、一对二、二对一……。
#      代价＝长度比偏离本节平均比 + 内容（共有的双字词）不像 + 问答标记对不上 + 合并的惩罚。
# 对不齐的地方宁可合成一大格，也不错位；check() 报告每节的配对，生成时打印可疑处。
import re, math

CJK = re.compile(r'[㐀-鿿]')


def blocks(md):
    """md → [(类, 级别, 文本)]；类：h 小标题 / q 引文 / l 列表 / p 段落"""
    out = []
    for b in re.split(r'\n\s*\n', md.strip()):
        b = b.strip('\n')
        if not b.strip():
            continue
        m = re.match(r'(#{1,6}) +(.*)$', b)
        if m and '\n' not in b:
            out.append(('h', len(m.group(1)), m.group(2).strip()))
        elif all(x.lstrip().startswith('>') for x in b.split('\n')):
            out.append(('q', 0, b))
        elif re.match(r'\s*(?:[-*+]|\d+\.) ', b):
            out.append(('l', 0, b))
        else:
            out.append(('p', 0, b))
    return out


def sections(bl):
    """→ [(小标题块或 None, [正文块…])]"""
    out = [(None, [])]
    for b in bl:
        if b[0] == 'h':
            out.append((b, []))
        else:
            out[-1][1].append(b)
    if not out[0][1]:
        out.pop(0)
    return out


def _n(t):
    return len(CJK.findall(t))


def _bi(t):
    s = ''.join(CJK.findall(t))
    return {s[i:i + 2] for i in range(len(s) - 1)}


def _qa(t):
    t = t.lstrip('> ')
    if re.match(r'\*\*(?:问|难)', t):
        return 'q'
    if re.match(r'\*\*答', t):
        return 'a'
    return ''


def _colon(t):
    return t.rstrip().rstrip('*').endswith(('：', ':'))


MOVES = {(1, 1): 0, (1, 2): 1.6, (2, 1): 1.6, (2, 2): 3.2, (1, 3): 3.4, (3, 1): 3.4, (2, 3): 4.6, (3, 2): 4.6,
         (1, 0): 6, (0, 1): 6}


def align_par(A, B):
    """段落层面直接配（旧法，句子层面配不出来时用）：A、B：正文块列表 → [(A 的块序号列表, B 的块序号列表)]"""
    if not A or not B:
        return [(list(range(len(A))), list(range(len(B))))] if (A or B) else []
    la = [_n(x[2]) + 2 for x in A]
    lb = [_n(x[2]) + 2 for x in B]
    r = sum(lb) / sum(la)
    ba = [_bi(x[2]) for x in A]
    bb = [_bi(x[2]) for x in B]
    m, n = len(A), len(B)
    INF = float('inf')
    D = [[INF] * (n + 1) for _ in range(m + 1)]
    P = [[None] * (n + 1) for _ in range(m + 1)]
    D[0][0] = 0
    for i in range(m + 1):
        for j in range(n + 1):
            if D[i][j] == INF:
                continue
            for (di, dj), pen in MOVES.items():
                I, J = i + di, j + dj
                if I > m or J > n:
                    continue
                if di and dj:
                    a, b = sum(la[i:I]), sum(lb[j:J])
                    d = math.log(b / (r * a))
                    c = (d / 0.38) ** 2
                    sa = set().union(*ba[i:I]); sb = set().union(*bb[j:J])
                    if sa and sb:  # 共有双字词的比例，对的配对多在 0.15 以上
                        sim = len(sa & sb) / math.sqrt(len(sa) * len(sb))
                        w = min(1.0, min(len(sa), len(sb)) / 40)  # 短段共有词少，看得轻一些
                        c += 4 * w * max(0.0, 0.2 - sim) / 0.2
                    # 以冒号结尾的段（“如所说：”“佛告阿难：”）引出下一块，不该落在组尾，除非对面也是
                    ca, cb = _colon(A[I - 1][2]), _colon(B[J - 1][2])
                    if ca != cb:
                        c += 3
                    elif ca and (I - i > 1 or J - j > 1):  # 两边都以冒号收尾的组，引语最好自成一行、紧挨下文
                        c += 1
                    qa, qb = _qa(A[i][2]), _qa(B[j][2])
                    if qa != qb:
                        c += 4
                    # 组里后面的块又以问/答开头的，多半是该分开的地方
                    c += 2 * sum(1 for k in range(i + 1, I) if _qa(A[k][2])) + 2 * sum(1 for k in range(j + 1, J) if _qa(B[k][2]))
                    # 引文对引文
                    if di == dj == 1 and (A[i][0] == 'q') != (B[j][0] == 'q'):
                        c += 1.2
                else:
                    c = 0
                c += pen
                if D[i][j] + c < D[I][J]:
                    D[I][J] = D[i][j] + c
                    P[I][J] = (i, j)
    out, i, j = [], m, n
    while (i, j) != (0, 0):
        pi, pj = P[i][j]
        out.append((list(range(pi, i)), list(range(pj, j))))
        i, j = pi, pj
    out.reverse()
    # 一边空着的格并到前一格（没有前一格就并到后一格），免得出现半边空白
    res = []
    for g in out:
        if (not g[0] or not g[1]) and res:
            res[-1] = (res[-1][0] + g[0], res[-1][1] + g[1])
        elif (not g[0] or not g[1]) and not res:
            res.append(g)
        elif res and (not res[-1][0] or not res[-1][1]):
            res[-1] = (res[-1][0] + g[0], res[-1][1] + g[1])
        else:
            res.append(g)
    return res



# ---------- 句子层面配对，再按句子的配对把段落连成一格 ----------
# 白话常在原文段落中间另起一段，段落层面怎么配都会错开一两句；先配句子，凡是有句子配到一起的两段就放进同一格，
# 配错时只会把格并大，不会把译文放到隔壁格里去。
SENT = re.compile(r'(?<=[。！？])(?![”’」』）)\]*])|(?<=[。！？][”’」』])(?![”’」』）)])|\n\s*\n')
SMOVES = {(1, 1): 0, (1, 2): .8, (2, 1): .8, (2, 2): 1.6, (1, 3): 1.8, (3, 1): 1.8, (2, 3): 2.6, (3, 2): 2.6,
          (1, 0): 2.5, (0, 1): 2.5}


def _units(bl):
    """段落 → [(段号, 类, 文本)]：散文、引文按句号、问号、叹号断句；列表每项一句"""
    out = []
    for k, b in enumerate(bl):
        if b[0] == 'q':  # 引文里的问答（“师云……问……”）也逐句拆开，偈颂按句号断
            t = '\n'.join(x.strip().lstrip('>').strip() for x in b[2].split('\n'))
            for x in SENT.split(t):
                if x.strip():
                    out.append((k, 'q', x))
        elif b[0] == 'l':
            for x in re.split(r'\n(?=\s*(?:[-*+]|\d+\.) )', b[2]):
                if x.strip():
                    out.append((k, 'l', x))
        else:
            for x in SENT.split(b[2]):
                if x.strip():
                    out.append((k, 'p', x))
    return out


def align(A, B):
    """A、B：正文块列表 → [(A 的块序号列表, B 的块序号列表)]，每一项是一格"""
    if not A or not B:
        return [(list(range(len(A))), list(range(len(B))))] if (A or B) else []
    UA, UB = _units(A), _units(B)
    m, n = len(UA), len(UB)
    if m * n > 250000:
        return align_par(A, B)
    la = [_n(u[2]) + 2 for u in UA]
    lb = [_n(u[2]) + 2 for u in UB]
    r = sum(lb) / sum(la)
    ba = [_bi(u[2]) for u in UA]
    bb = [_bi(u[2]) for u in UB]
    D = [[math.inf] * (n + 1) for _ in range(m + 1)]
    P = [[None] * (n + 1) for _ in range(m + 1)]
    D[0][0] = 0
    for i in range(m + 1):
        for j in range(n + 1):
            if D[i][j] == math.inf:
                continue
            for (di, dj), pen in SMOVES.items():
                I, J = i + di, j + dj
                if I > m or J > n:
                    continue
                c = pen
                if di and dj:
                    d = math.log(sum(lb[j:J]) / (r * sum(la[i:I])))
                    c += min(6.0, (d / 0.5) ** 2)
                    sa = set().union(*ba[i:I]); sb = set().union(*bb[j:J])
                    if sa and sb:
                        sim = len(sa & sb) / math.sqrt(len(sa) * len(sb))
                        w = min(1.0, min(len(sa), len(sb)) / 20)
                        c += 3 * w * max(0.0, 0.18 - sim) / 0.18
                    if _qa(UA[i][2]) != _qa(UB[j][2]):
                        c += 3
                    c += 2 * sum(1 for k in range(i + 1, I) if _qa(UA[k][2])) + 2 * sum(1 for k in range(j + 1, J) if _qa(UB[k][2]))
                    if (UA[i][1] == 'q') != (UB[j][1] == 'q') and di == dj == 1:
                        c += .4
                    # “问曰：”这类引语该跟它引出的话在一起；对面的译文常把引语和所引的话写成一句
                    if _colon(UA[I - 1][2]) != _colon(UB[J - 1][2]):
                        c += 1.5
                    # 段落收尾要对得上：一边在这里结束一段、另一边没有，扣一点
                    ea = I == m or UA[I][0] != UA[I - 1][0]
                    eb = J == n or UB[J][0] != UB[J - 1][0]
                    if ea != eb:
                        c += 1.0
                    # 组内跨了段：两边都跨，说明该在段界处分开；只一边跨，是白话另分了段，可以但少用
                    xa = UA[I - 1][0] - UA[i][0]
                    xb = UB[J - 1][0] - UB[j][0]
                    if xa and xb:
                        c += 2.5
                    elif xa or xb:
                        c += .8
                if D[i][j] + c < D[I][J]:
                    D[I][J], P[I][J] = D[i][j] + c, (i, j)
    groups, i, j = [], m, n
    while (i, j) != (0, 0):
        pi, pj = P[i][j]
        groups.append(({UA[k][0] for k in range(pi, i)}, {UB[k][0] for k in range(pj, j)}))
        i, j = pi, pj
    groups.reverse()
    # 句子配对 → 格：两边段落都超过当前格的最大段号才另起一格；只有一边的句子（增译、漏译）先挂着，并入下一格
    rows, pend = [], (set(), set())
    for ga, gb in groups:
        if not ga or not gb:
            if rows and (ga <= rows[-1][0] and gb <= rows[-1][1]):
                continue
            pend = (pend[0] | ga, pend[1] | gb)
            continue
        if rows and (min(ga) <= max(rows[-1][0]) or min(gb) <= max(rows[-1][1])):
            rows[-1] = (rows[-1][0] | ga | pend[0], rows[-1][1] | gb | pend[1])
        else:
            rows.append((ga | pend[0], gb | pend[1]))
        pend = (set(), set())
    if pend[0] or pend[1]:
        if rows:
            rows[-1] = (rows[-1][0] | pend[0], rows[-1][1] | pend[1])
        else:
            rows.append(pend)
    # 段号补齐成连续区间（挂起的段落可能夹在中间）
    out, a0, b0 = [], 0, 0
    for k, (ra, rb) in enumerate(rows):
        a1 = max(ra) + 1 if ra else a0
        b1 = max(rb) + 1 if rb else b0
        if k == len(rows) - 1:
            a1, b1 = len(A), len(B)
        out.append((list(range(a0, a1)), list(range(b0, b1))))
        a0, b0 = a1, b1
    return [g for g in out if g[0] or g[1]]

def _hcost(ha, A, hb, B, r):
    """两个小标题配不配：标题共有的字 + 两节正文长短"""
    ca, cb = set(CJK.findall(ha[2])), set(CJK.findall(hb[2]))
    dice = 2 * len(ca & cb) / (len(ca) + len(cb)) if ca and cb else 0
    c = 2 * (1 - dice)
    la, lb = sum(_n(x[2]) for x in A), sum(_n(x[2]) for x in B)
    if la and lb:
        c += min(1.5, abs(math.log(lb / (r * la))) / 0.7)
    elif la or lb:
        c += 1.5
    return c


def _hmatch(SA, SB):
    """小标题层级对不上时（如白话多一层章名、原文多一节目录），按标题用字和正文长短配对，允许一边落空"""
    ta = sum(_n(x[2]) for _, bs in SA for x in bs) or 1
    tb = sum(_n(x[2]) for _, bs in SB for x in bs) or 1
    r, GAP = tb / ta, 1.2
    m, n = len(SA), len(SB)
    D = [[math.inf] * (n + 1) for _ in range(m + 1)]
    P = [[None] * (n + 1) for _ in range(m + 1)]
    D[0][0] = 0
    for i in range(m + 1):
        for j in range(n + 1):
            if D[i][j] == math.inf:
                continue
            for di, dj in ((1, 1), (1, 0), (0, 1)):
                I, J = i + di, j + dj
                if I > m or J > n:
                    continue
                c = _hcost(SA[i][0], SA[i][1], SB[j][0], SB[j][1], r) if di and dj else GAP
                if D[i][j] + c < D[I][J]:
                    D[I][J], P[I][J] = D[i][j] + c, (i, j)
    out, i, j = [], m, n
    while (i, j) != (0, 0):
        pi, pj = P[i][j]
        out.append((pi if i > pi else None, pj if j > pj else None))
        i, j = pi, pj
    return out[::-1]


def pair(md_a, md_b):
    """→ (行列表, 原文开头的说明块, 白话多出来的尾节)。
    行：('h', 原文小标题块或 None, 白话小标题块或 None) | ('g', [原文块], [白话块])"""
    SA, SB = sections(blocks(md_a)), sections(blocks(md_b))
    pa = SA.pop(0)[1] if SA and SA[0][0] is None else []
    pb = SB.pop(0)[1] if SB and SB[0][0] is None else []
    extra = []
    # 白话稿末尾的“底本与译注”之类，原文没有
    while SB and re.search(r'底本|译注|说明', SB[-1][0][2]) and not (SA and re.search(r'底本|译注|说明', SA[-1][0][2])):
        extra.insert(0, SB.pop())
    # 原文开头单独一行的章名（如“> 标宗章第一”），白话稿里是小标题：当作原文的小标题
    hb = {h[2]: h[1] for h, _ in SB}
    keep = []
    for k, b in enumerate(pa):
        t = re.sub(r'^>\s*', '', b[2].strip()).strip()
        if b[0] == 'q' and t in hb:
            SA.insert(0, (('h', hb[t], t), []))
        else:
            keep.append(b)
    pa = keep
    out, pre = [], []
    if pa and pb:  # 两边开头都有（作者、卷次），照段落对齐
        out += [('g', [pa[k] for k in ga], [pb[k] for k in gb]) for ga, gb in align(pa, pb)]
    elif pa:  # 只有原文有的编排说明、经号，放页头
        pre = pa
    elif pb:
        out.append(('g', [], pb))
    if [h[1] for h, _ in SA] == [h[1] for h, _ in SB]:
        M = [(k, k) for k in range(len(SA))]
    else:
        M = _hmatch(SA, SB)
    for i, j in M:
        ha, A = SA[i] if i is not None else (None, [])
        hb_, B = SB[j] if j is not None else (None, [])
        out.append(('h', ha, hb_))
        for ga, gb in align(A, B):
            out.append(('g', [A[k] for k in ga], [B[k] for k in gb]))
    return out, pre, extra


def check(rows):
    """可疑的配对：长度比离群、问答对不上"""
    gs = [r for r in rows if r[0] == 'g' and r[1] and r[2]]
    tot = sum(_n(''.join(x[2] for x in r[2])) for r in gs) / max(1, sum(_n(''.join(x[2] for x in r[1])) for r in gs))
    bad = []
    for r in gs:
        a = _n(''.join(x[2] for x in r[1])) + 2
        b = _n(''.join(x[2] for x in r[2])) + 2
        k = b / a / tot
        if a < 14 or b < 14:  # 引语、问答标记这类短行不看
            continue
        if k < .5 or k > 2 or _qa(r[1][0][2]) != _qa(r[2][0][2]):
            bad.append((round(k, 2), r[1][0][2][:30], r[2][0][2][:30]))
    return bad
