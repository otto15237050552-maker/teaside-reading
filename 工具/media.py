# 讲义原稿把图片、字体用 base64 写在页面里，一份就有几 MB，网页打不快。生成时拆成单独的文件：
#   data:image/webp;base64,… → m/<内容的 md5 前 12 位>.webp（放在 a/m/ 里，页面用相对链接，双击打开也能看）
# 内容相同的只存一份；小于 2 KB 的留在页面里。当遮罩（CSS mask）用的也留着：双击打开时浏览器不许遮罩读本机文件。讲义原稿不动。
import base64
import hashlib
import os
import re

EXT = {'image/webp': 'webp', 'image/png': 'png', 'image/jpeg': 'jpg', 'image/gif': 'gif', 'font/woff2': 'woff2'}
PAT = re.compile(r'data:(' + '|'.join(map(re.escape, EXT)) + r')(?:;charset=[\w-]+)?;base64,([A-Za-z0-9+/=]{2700,})')


def externalize(s, folder, sub='m'):
    """folder：页面所在的目录；返回换好链接的页面"""
    if ';base64,' not in s:
        return s
    os.makedirs(os.path.join(folder, sub), exist_ok=True)
    var = re.compile(r'var\((--[\w-]+)')
    masks = {v for d in re.findall(r'mask(?:-image)?\s*:([^;}]*)', s) for v in var.findall(d)}
    alias = re.findall(r'(--[\w-]+)\s*:\s*var\((--[\w-]+)\)', s)  # --g:var(--gmid) 这样转一道的也算
    for _ in range(3):
        masks |= {b for a, b in alias if a in masks}

    def one(m):
        pre = s[max(0, m.start() - 80):m.start()]
        name = re.search(r'(--[\w-]+)\s*:\s*url\(["\']?$', pre)
        if (name and name.group(1) in masks) or re.search(r'mask(?:-image)?\s*:[^;}]*url\(["\']?$', pre):
            return m.group(0)
        raw = base64.b64decode(m.group(2))
        fn = f'{hashlib.md5(raw).hexdigest()[:12]}.{EXT[m.group(1)]}'
        p = os.path.join(folder, sub, fn)
        if not os.path.exists(p):
            with open(p, 'wb') as f:
                f.write(raw)
        return f'{sub}/{fn}'
    return PAT.sub(one, s)
