import numpy as np, sys
from PIL import Image
OUT = sys.argv[1]
CREAM = np.array([255,254,242], float)
def hexc(h): h=h.lstrip('#'); return np.array([int(h[i:i+2],16) for i in (0,2,4)], float)
def smooth_noise(gw, gh, seed, oct=3):
    rng = np.random.default_rng(seed); f = np.zeros((gh, gw))
    for o in range(oct):
        s = 2**o; cw, ch = max(2, gw//(6//s if 6//s else 1)), max(2, gh//(6//s if 6//s else 1))
        base = rng.random((ch+1, cw+1))
        img = Image.fromarray((base*255).astype(np.uint8)).resize((gw, gh), Image.BICUBIC)
        f += np.asarray(img, float)/255 / s
    f -= f.min(); f /= f.max(); return f
def ramp(v, cols):
    cols = [hexc(c) for c in cols]; n = len(cols)-1
    x = np.clip(v, 0, 1)*n; i = np.minimum(x.astype(int), n-1); t = (x-i)[..., None]
    a = np.stack([cols[k] for k in range(n+1)])
    return a[i]*(1-t) + a[i+1]*t
def mosaic(name, w, h, block, cols, seed, fade=.16, light=None, jitter=.06):
    gw, gh = w//block, h//block
    v = smooth_noise(gw, gh, seed)
    if light is not None:  # diagonal light: brighter toward one corner
        yy, xx = np.mgrid[0:gh, 0:gw]; d = (xx/gw*light[0] + yy/gh*light[1]); d = (d-d.min())/(d.max()-d.min())
        v = .55*v + .45*d
    rng = np.random.default_rng(seed+7); v = np.clip(v + rng.normal(0, jitter, v.shape), 0, 1)
    rgb = ramp(v, cols)
    rgb = rgb*(1-fade) + CREAM*fade
    im = Image.fromarray(rgb.astype(np.uint8)).resize((gw*block, gh*block), Image.NEAREST)
    im.save(f"{OUT}/img/{name}.png")
# hero: amber glass to dark wood, light from top-left
mosaic("hero", 1200, 1000, 40, ["#2c160a","#4d2b17","#7d4a20","#a8692f","#c9a06a","#e0c79c"], 11, fade=.14, light=(-1,-1))
mosaic("preface", 1000, 800, 40, ["#0f3335","#1d5052","#2a6d6f","#5f8f86","#a9bfae"], 23, fade=.14, light=(-1,-.6))
T = {"huayan":["#4a3410","#7a5a1c","#b08a3e","#d6b56e","#ecd9a6"], "ahan":["#2a2f13","#465028","#657039","#89a65a"],
     "fangdeng":["#0f3335","#10676c","#2a6d6f","#6e9a92"], "bore":["#2f3636","#4b5151","#6d7171","#8c8d8e","#b7b8b6"],
     "fahua":["#2e0f0a","#4e1d14","#7a3328","#a8532e","#c98a64"], "zhongguan":["#5e3416","#8a4f22","#b8783a","#d9a868"],
     "weishi":["#1d2a33","#33465a","#4a5f73","#7f93a3"], "chan":["#160c06","#34180a","#4d2b17","#663a25","#8c5530"],
     "mi":["#1c0d10","#3a1a1f","#5c2a2c","#8a4a3c"], "dandao":["#4a3420","#6b4c30","#8a6744","#ac8e74","#d1b594"]}
mosaic("hy-hero", 1200, 1000, 40, ["#3a2708","#5e4314","#8a6a28","#b08a3e","#d6b56e","#efdcaa"], 31, fade=.14, light=(-1,-1))
mosaic("fh-hero", 1200, 1000, 40, ["#2a0d08","#4e1d14","#7a3328","#a8532e","#c98a64","#e6c2a0"], 37, fade=.14, light=(-1,-1))
for k,(cols) in T.items():
    mosaic("t-"+k, 480, 360, 30, cols, sum(map(ord,k)), fade=.12, light=(-1,-1))
print("done")
# 12-15 目录地图分门后各门的页头（阿含、方等、般若、论、宗门、旁通）
mosaic("ahan-hero", 1200, 1000, 40, ["#1f2410","#3a4220","#566233","#66733f","#89a65a","#c3d2a0"], 41, fade=.14, light=(-1,-1))
mosaic("fangdeng-hero", 1200, 1000, 40, ["#0a2626","#10494c","#2a6d6f","#4f8c88","#8fb5ab","#cfe0d6"], 43, fade=.14, light=(-1,-1))
mosaic("bore-hero", 1200, 1000, 40, ["#232828","#3d4343","#5a5f5f","#6f7474","#999b9a","#cfd0cc"], 47, fade=.14, light=(-1,-1))
mosaic("lun-hero", 1200, 1000, 40, ["#2a1a10","#5e3416","#8a4f22","#a8692f","#7f93a3","#c9d2d6"], 53, fade=.14, light=(-1,-1))
mosaic("zong-hero", 1200, 1000, 40, ["#160c06","#34180a","#4d2b17","#7a3a1f","#b0562f","#d99a6c"], 59, fade=.14, light=(-1,-1))
mosaic("pang-hero", 1200, 1000, 40, ["#1c0d10","#3a1a1f","#5c2a2c","#8a6744","#ac8e74","#dcc6a6"], 61, fade=.14, light=(-1,-1))
