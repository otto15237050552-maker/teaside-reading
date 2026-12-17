# 404 页：python3 -I gen_404.py <输出目录> （在 gen_updates.py、localize.py 之后跑，借用 updates.html 的页头、导航和页脚）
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
print('ok')
