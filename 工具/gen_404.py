# 404 页和旧网址转向：python3 -I gen_404.py <输出目录> （在 gen_updates.py、localize.py 之后跑，借用 updates.html 的页头、导航和页脚）
# Cloudflare Pages 找不到 404.html 时会把整站当成单页应用：任何打错的网址都返回首页、状态 200，
# 坏链接看不出来，搜索引擎也会收一堆假页面。有了 404.html，打错的网址就显示这一页，状态 404。
# 这一页可能出现在任何深度的网址下，所以用 <base href="/">，链接都从站点根目录算。
import os, re, sys

OUT = sys.argv[1]
s = open(os.path.join(OUT, 'updates.html'), encoding='utf-8').read()
head = s[:s.index('</title>') + len('</title>')]
head = re.sub(r'<title>.*?</title>', '<title>没找到这一页 · 茶边读经</title>', head, flags=re.S)
links = ''.join(re.findall(r'<link [^>]*rel="stylesheet"[^>]*>|<link href="[^"]*" rel="stylesheet">', s[:s.index('</head>')]))
body = s[s.index('<body>'):]
top = body[:body.index('</nav></div>') + len('</nav></div>')]
foot = body[body.index('<footer'):]
page = (head.replace('<head>', '<head><base href="/">', 1)
        + '\n<meta name="robots" content="noindex">\n' + links
        + '<style>.nf{max-width:640px;margin:0 auto;padding:8vh 0 10vh}'
          '.nf h1{font-family:var(--serif);font-weight:500;color:var(--head);font-size:clamp(28px,4vw,40px);letter-spacing:.12em;margin:0 0 18px}'
          '.nf p{color:var(--soft);line-height:1.9;margin:0 0 14px}.nf a{color:var(--head)}</style></head>\n'
        + top + '\n<section class="band sand"><div class="nf">'
          '<h1>没找到这一页</h1>'
          '<p>可能是网址打错了，也可能这一页挪了地方。</p>'
          '<p><a href="index.html">回首页</a> · <a href="index.html#map">目录地图</a> · <a href="updates.html">更新记录</a></p>'
          '</div></section>\n' + foot)
open(os.path.join(OUT, '404.html'), 'w', encoding='utf-8').write(page)

# 撤下的页 → 现在在哪。Cloudflare Pages 按 _redirects 转过去；离线看用不到。
MOVED = {  # 12-25：怀让、行思、马祖、石头四篇指月录公案并进指月录讲义卷五的原文页
    '/r/zm-zy-nanyue': '/a/zhiyue-juan5-yw#o5-1', '/r/zm-zy-qingyuan': '/a/zhiyue-juan5-yw#o5-2',
    '/r/zm-zy-mazu': '/a/zhiyue-juan5-yw#o5-3', '/r/zm-zy-shitou': '/a/zhiyue-juan5-yw#o5-4'}
with open(os.path.join(OUT, '_redirects'), 'w', encoding='utf-8') as f:
    for a, b in MOVED.items():
        f.write(f'{a} {b} 301\n{a}.html {b} 301\n')

# a/m/ 里的样式、脚本、图片、字体按内容取名，内容一变名字就变，可以让浏览器长期存着：翻到下一讲时不用再问一遍。别的照 Cloudflare 默认。
with open(os.path.join(OUT, '_headers'), 'w', encoding='utf-8') as f:
    f.write('/a/m/*\n  Cache-Control: public, max-age=31536000, immutable\n')
print('ok')
