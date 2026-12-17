# 样站（Claude artifact）一个版本最多 512 个文件。img/ 下的马赛克小图（每张几 KB）直接写进用到它的页面，
# 省下 20 个文件。构建最后一步跑：python3 inline_img.py <out>；发布时不传 <out>/img（mosaic.py 生成，留着下次构建用）。
import base64, os, re, sys

O = sys.argv[1]
D = os.path.join(O, 'img')
cache = {}


def uri(name):
    if name not in cache:
        b = open(os.path.join(D, name), 'rb').read()
        cache[name] = 'data:image/png;base64,' + base64.b64encode(b).decode()
    return cache[name]


n = 0
for f in sorted(os.listdir(O)):
    if not f.endswith('.html'):
        continue
    p = os.path.join(O, f)
    s = open(p, encoding='utf-8').read()
    t = re.sub(r'url\(img/([\w-]+\.png)\)', lambda m: f'url({uri(m.group(1))})', s)
    if t != s:
        open(p, 'w', encoding='utf-8').write(t)
        n += 1
left = [x for x in os.listdir(D) if x not in cache]
print(f'inline_img: {n} 页，用了 {len(cache)} 张图；没用到的：{left or "无"}')
