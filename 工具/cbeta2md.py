# CBETA P5 XML → 简体“现代阅读（初排）”md，每卷一个文件
# 用法：python3 -I cbeta2md.py T02n0099.xml 杂阿含经 输出目录
# 只做机械转换：繁转简、按经分段、保留 CBETA 新式标点；不加小标题、不加白话。
import sys, os, re
import xml.etree.ElementTree as ET
import opencc

SRC, NAME, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
cc = opencc.OpenCC("t2s")
NS = {"tei": "http://www.tei-c.org/ns/1.0", "cb": "http://www.cbeta.org/ns/1.0"}
T = "{%s}" % NS["tei"]; C = "{%s}" % NS["cb"]
root = ET.parse(SRC).getroot()

# 缺字：charDecl 里取 unicode 或通用字
GAIJI = {}
for ch in root.iter(T + "char"):
    cid = ch.get("{http://www.w3.org/XML/1998/namespace}id")
    val = None
    for m in ch.iter(T + "mapping"):
        if m.get("type") in ("unicode", "normal_unicode") and m.text:
            code = m.text.strip().replace("U+", "")
            try: val = chr(int(code, 16)); break
            except ValueError: pass
    if not val:
        for v in ch.iter(T + "charProp"):
            nm = v.find(T + "localName"); vv = v.find(T + "value")
            if nm is not None and nm.text in ("normalized form", "composition") and vv is not None and vv.text:
                val = vv.text; break
    GAIJI[cid] = val or "□"

SKIP = {T + "note", T + "rdg", C + "mulu", T + "anchor", C + "docNumber", T + "back", C + "juan", T + "lb", T + "pb", T + "milestone", C + "sg"}

def text(el):
    out = []
    def walk(e):
        if e.tag in SKIP:
            if e.tail: out.append(e.tail)
            return
        if e.tag == T + "g":
            out.append(GAIJI.get((e.get("ref") or "#")[1:], "□"))
            if e.tail: out.append(e.tail)
            return
        if e.text: out.append(e.text)
        for c in e: walk(c)
        if e.tail: out.append(e.tail)
    if el.text: out.append(el.text)
    for c in el: walk(c)
    return re.sub(r"\s+", "", "".join(out))

juans = {}            # n -> list of md lines
cur = None
def emit(line):
    if cur is not None: juans[cur].append(line)

def walk_block(e, depth):
    global cur
    tag = e.tag
    if tag == T + "milestone" and e.get("unit") == "juan":
        cur = int(e.get("n")); juans.setdefault(cur, []); return
    if tag == C + "juan":
        if e.get("fun") == "open":
            jh = e.find(C + "jhead")
            if jh is not None: emit("> " + cc.convert(text(jh)) + "  ")
        return
    if tag == T + "byline":
        emit("> " + cc.convert(text(e)) + "  "); return
    if tag == T + "head":
        t = text(e)
        if t: emit(""); emit("#" * min(2 + depth, 4) + " " + cc.convert(t)); emit("")
        return
    if tag == T + "p":
        t = text(e)
        if t: emit(cc.convert(t)); emit("")
        return
    if tag == T + "lg":
        lines = [cc.convert(text(l)) for l in e.iter(T + "l")]
        lines = [l for l in lines if l]
        if lines:
            for l in lines: emit("> " + l + "  ")
            emit("")
        return
    if tag in (T + "note", T + "back"): return
    if tag == C + "div":
        walk_div_inner(e, depth); return
    for c in e: walk_block(c, depth)

# 标题层级：最外一层有标题的 div（品或经）用二级，里面一层用三级
def walk_div(e, depth):
    for c in e:
        if c.tag == C + "div":
            walk_div_inner(c, depth)
        else:
            walk_block(c, depth)

def walk_div_inner(d, depth):
    h = d.find(T + "head")
    inner = depth + (1 if h is not None else 0)
    for c in d:
        if c.tag == T + "head":
            walk_block(c, depth)
        elif c.tag == C + "div":
            walk_div_inner(c, inner)
        else:
            walk_block(c, inner)

body = root.find(T + "text").find(T + "body")
walk_div(body, 0)

os.makedirs(OUT, exist_ok=True)
n_out = 0
for n, lines in sorted(juans.items()):
    md = [f"# {NAME}{n:02d} 现代阅读", ""]
    # 头部引用块紧接标题，正文去掉多余空行
    body_lines = []
    for l in lines:
        if l == "" and body_lines and body_lines[-1] == "": continue
        body_lines.append(l)
    md += body_lines
    s = "\n".join(md).strip() + "\n"
    s = re.sub(r"(>[^\n]*  \n)(?=[^>\n])", r"\1\n", s)
    open(os.path.join(OUT, f"{NAME}{n:02d} 现代阅读.md"), "w", encoding="utf-8").write(s)
    n_out += 1
print(NAME, n_out, "卷")
