# 一条命令生成整站：python3 make.py <讲义根> <foss根> <输出目录> [--sample]
#   正式网站（默认）：字体放在本站 fonts/（localize.py），马赛克图留在 img/ 单独文件。
#     生成完双击 <输出目录>/index.html 就能离线看，页面之间都是相对链接；要公开时整个目录原样上传。
#   --sample：照旧给 Claude 样站用（字体走 Google，图片写进页面，省文件数，样站一个版本最多 512 个文件）。
# 需要：Python 3.10+，pip install -r requirements.txt（markdown、opencc、pillow、numpy）。
import os, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
args = [a for a in sys.argv[1:] if not a.startswith('--')]
if len(args) != 3:
    sys.exit(__doc__ or '用法：python3 make.py <讲义根> <foss根> <输出目录> [--sample]')
H, F, OUT = args
SAMPLE = '--sample' in sys.argv
os.makedirs(os.path.join(OUT, 'img'), exist_ok=True)


def run(script, *a):
    t = time.time()
    print(f'== {script}', flush=True)
    subprocess.run([sys.executable, '-I', os.path.join(HERE, script), *a], check=True)
    print(f'   {time.time() - t:.0f} 秒', flush=True)


run('mosaic.py', OUT)          # 页头、色块的马赛克图 → img/
run('md2html.py', F, OUT, *(['--sample'] if SAMPLE else []))  # 阅读页 r/（正式站全部原文，样站只出示范页）
run('build.py', H, F, OUT, *(['--sample'] if SAMPLE else []))  # 讲义页 a/（拆页、入口页、原文页）
run('gen_people.py', OUT)      # 禅宗谱系点名字的去处：小导读页 a/zu-*，并核对各入口页有没有漏（排法在 ruko.py）
# 讲义、阅读页先生成，首页和目录页才知道哪些页有（按上架清单没进仓库的不列）
run('gen_index.py', OUT)       # 首页 + site.css
run('gen_sub.py', OUT)         # 五时、论、宗门、旁通各页（要 site.css）
run('gen_prompts.py', OUT)     # 提示词页
run('gen_updates.py', OUT)     # 数字数，更新记录页，首页"本周更新"
run('inline_img.py' if SAMPLE else 'localize.py', OUT)
if not SAMPLE:
    run('gen_404.py', OUT)       # 404 页（Cloudflare 有它才不会把打错的网址都当首页）
for f in ('r/_books.json', 'a-index.json'):  # 生成时用的清单（书目、讲义统计），不发布
    if os.path.exists(os.path.join(OUT, f)):
        os.remove(os.path.join(OUT, f))
n = sum(len(fs) for _, _, fs in os.walk(OUT))
print(f'完成：{OUT}，共 {n} 个文件')
