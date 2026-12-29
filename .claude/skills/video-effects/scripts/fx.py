#!/usr/bin/env python3
"""帧级特效库。输入输出都是 uint8 BGR 数组；timeline.py 会调用它，也可以单独 import。

转场函数统一签名 f(A, B, p, n, **opt)：A、B 是这一刻前后两个镜头的画面，p 是转场进度 0..1（0.5 = 剪辑点），
n 是转场总帧数（用来算每帧位移，从而算出模糊长度）。模糊一律在线性光里做，灯火拖出来的光条才亮。
"""
import cv2, numpy as np
cv2.setNumThreads(1)                      # 并行交给 timeline.py 的多进程
_LIN = ((np.arange(256) / 255.) ** 2.2).astype('f4')

def lin(i): return cv2.LUT(i, _LIN)
def out(f): return (cv2.pow(np.clip(f, 0, 1), 1 / 2.2) * 255 + .5).astype('u1')
def clamp(a): return float(min(1, max(0, a)))
def smooth(a): a = clamp(a); return a * a * (3 - 2 * a)
def smoother(a): a = clamp(a); return a * a * a * (a * (a * 6 - 15) + 10)
def back(a, s=1.70158): a = clamp(a) - 1; return a * a * ((s + 1) * a + s) + 1      # 末尾略微冲过头再回来

def affine(img, s=1., dx=0., dy=0., c=(.5, .5), deg=0.):
    """以 c 为中心缩放/旋转再平移；空出来的边用镜像补，配合模糊看不出接缝。"""
    h, w = img.shape[:2]; M = cv2.getRotationMatrix2D((c[0] * w, c[1] * h), deg, s); M[0, 2] += dx; M[1, 2] += dy
    return cv2.warpAffine(img, M, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)

# ---------------------------------------------------------------- 单镜头效果
def grade(img, gamma=1., contrast=1., sat=1.):
    if gamma == contrast == sat == 1: return img
    x = np.arange(256) / 255.; t = np.clip(((x ** (1 / gamma)) - .5) * contrast + .5, 0, 1)
    img = cv2.LUT(img, (t * 255 + .5).astype('u1'))
    if sat != 1:
        g = cv2.cvtColor(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR); img = cv2.addWeighted(img, sat, g, 1 - sat, 0)
    return img

def flow(a, b, w=480):
    """相邻两帧之间的光流（在小图上算，够做模糊用）。"""
    H, W = a.shape[:2]; h = round(H * w / W); g = lambda i: cv2.cvtColor(cv2.resize(i, (w, h), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)
    f = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM).calc(g(a), g(b), None)
    return cv2.resize(cv2.GaussianBlur(f, (0, 0), 3), (W, H)) * (W / w)

def motion_blur(img, fl, k, samples=13):
    """沿光流方向拖影。k = 倍速 × 快门开合（180° 快门 = 0.5）。比叠帧干净：叠帧在 5 倍速以上会出重影。"""
    H, W = img.shape[:2]; X, Y = np.meshgrid(np.arange(W, dtype='f4'), np.arange(H, dtype='f4')); L = lin(img); acc = np.zeros_like(L)
    m = np.linalg.norm(fl, axis=2, keepdims=True) * k; fl = fl * k * np.minimum(1, W * .12 / np.maximum(m, 1e-3))   # 单帧拖影不超过画宽 12%
    for s in np.linspace(-.5, .5, samples, dtype='f4'): acc += cv2.remap(L, X + fl[..., 0] * s, Y + fl[..., 1] * s, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
    return out(acc / samples)

def pick_frames(small, n, v, keep=.012):
    """实录快进的智能选帧：从 small（m 帧小灰度图，0..1）里挑 n 帧，平均间隔 v，让相邻两帧尽量像。
    均匀抽帧会把左右张望抽成忽明忽暗的频闪；动态规划允许间隔在 0.3v 到 1.9v 之间浮动，躲开那些突兀的帧。"""
    m = len(small); d = small.reshape(m, -1).astype('f4'); steps = np.arange(max(1, int(v * .3)), int(np.ceil(v * 1.9)) + 1); INF = 1e9
    C = np.full((len(steps), m), INF, 'f4')
    for a, s in enumerate(steps):
        if s < m: C[a, s:] = np.abs(d[s:] - d[:-s]).mean(1) + keep * ((s - v) / v) ** 2
    f = np.full(m, INF, 'f4'); f[0] = 0; back = np.zeros((n, m), 'i2')
    for k in range(1, n):
        g = np.stack([np.concatenate([np.full(min(s, m), INF, 'f4'), f[:-s] if s < m else f[:0]])[:m] for s in steps]) + C; b = g.argmin(0); f = g[b, np.arange(m)]; back[k] = steps[b]
    j = int(m - 1 - np.argmin(f[::-1][:max(1, int(v))])); o = [j]
    for k in range(n - 1, 0, -1): j -= int(back[k][j]); o.append(max(0, j))
    return o[::-1]

def punch(img, a, amount=.07, c=(.5, .5)):
    """重拍上的顿一下：a = 距重拍的秒数。3 帧左右冲上去，再慢慢落回。"""
    if a < 0: return img
    e = smooth(a / .1) if a < .1 else np.exp(-(a - .1) * 5); return affine(img, 1 + amount * e, c=c)

def shake(img, a, amp=.012, dur=.35):
    """落地/砸下的震动：a = 距冲击的秒数。"""
    if not 0 <= a < dur: return img
    h, w = img.shape[:2]; d = (1 - a / dur) ** 2 * amp * w; return affine(img, 1.02, d * np.sin(a * 95), d * .7 * np.cos(a * 71))

def blueprint(img, grid=None):
    """蓝图线稿。先双边滤波抹掉方块贴图的噪点，只留结构线。"""
    H, W = img.shape[:2]; s = cv2.resize(img, (960, round(960 * H / W)), interpolation=cv2.INTER_AREA)      # 固定尺寸处理，小样和成片的线条粗细才一致
    for _ in range(3): s = cv2.bilateralFilter(s, 7, 38, 7)
    g = cv2.createCLAHE(3., (8, 8)).apply(cv2.cvtColor(s, cv2.COLOR_BGR2GRAY)); g = cv2.GaussianBlur(g, (0, 0), 1.2)
    e = cv2.magnitude(cv2.Sobel(g, cv2.CV_32F, 1, 0), cv2.Sobel(g, cv2.CV_32F, 0, 1)); e = np.clip((e - 55) / 130, 0, 1)
    e = cv2.resize(e, (W, H), interpolation=cv2.INTER_CUBIC)[..., None]; e = np.clip(e, 0, 1)
    bg = np.empty((H, W, 3), 'f4'); bg[:] = (74, 38, 12); bg += cv2.cvtColor(cv2.resize(g, (W, H)), cv2.COLOR_GRAY2BGR) * np.float32([.16, .09, .03])
    q = grid or H // 18; bg[::q] += 14; bg[:, ::q] += 14
    return np.clip(bg * (1 - e) + np.float32([255, 236, 205]) * e, 0, 255).astype('u1')

def blueprint_reveal(img, p, line=None):
    """p 0→1：一条亮线从左扫到右，扫过的地方从线稿变成实景。"""
    H, W = img.shape[:2]; e = p * (W * 1.12) - W * .06; x = np.arange(W, dtype='f4'); m = np.clip((e - x) / (W * .012) + .5, 0, 1)[None, :, None]
    o = img * m + (blueprint(img) if line is None else line) * (1 - m); o += (np.exp(-((x - e) / (W * .004)) ** 2) * 210)[None, :, None] * np.float32([1, .93, .8]); return np.clip(o, 0, 255).astype('u1')

# ---------------------------------------------------------------- 转场
def whip(A, B, p, n, dir='left', reach=1.1, shutter=.8, **_):
    """甩镜。dir 是画面移动方向：镜头向右甩 = 画面向左 = left。剪在最快处，前后同向同速。"""
    h, w = A.shape[:2]; q = p * 2 if p < .5 else (1 - p) * 2; a = q ** 3; v = 3 * q * q * reach / (n / 2.) * shutter
    ax = dir in ('left', 'right'); sg = -1 if dir in ('left', 'up') else 1; L = w if ax else h; d = sg * a * reach * L * (1 if p < .5 else -1)
    f = lin(affine(A if p < .5 else B, 1, d if ax else 0, 0 if ax else d)); k = max(1, int(v * L)) | 1
    return out(cv2.blur(f, (k, 1) if ax else (1, k)))

def zoom(A, B, p, n, a=(.5, .5), b=(.5, .5), amount=1.25, settle=.65, shutter=.8, **_):
    """推进穿过：A 冲向 a 点（窗、门、灯），B 从 b 点展开到位。amount<0 就是向后拉出；settle 小一些，B 开头的镜像拼接就看不出来。"""
    q = p * 2 if p < .5 else (1 - p) * 2; e = q ** 3 * amount * (1 if p < .5 else -settle); v = 3 * q * q * abs(amount) / (n / 2.) * shutter
    f = affine(lin(A if p < .5 else B), float(np.exp(e)), c=a if p < .5 else b); c = a if p < .5 else b
    for k in (7, 49):                       # 两遍各 7 次采样 = 49 级拖影，比一遍 15 次又快又没有一格格的重影
        if v * A.shape[1] > 3: f = sum(affine(f, float(np.exp(v * s / k * 7)), c=c) for s in np.linspace(-3 / 7, 3 / 7, 7)) / 7
    return out(f)

def dissolve(A, B, p, n, **_):
    e = smooth(p); return out(lin(A) * (1 - e) + lin(B) * e)

def luma(A, B, p, n, soft=.22, first='bright', **_):
    """亮度渐变：先从 A 最亮（或最暗）的地方透出 B，适合从灯火、窗户过到下一处。"""
    g = cv2.GaussianBlur(cv2.cvtColor(A, cv2.COLOR_BGR2GRAY), (0, 0), A.shape[1] / 45.); h = np.cumsum(np.bincount(g.ravel(), minlength=256)) / g.size
    r = h[g].astype('f4'); r = r if first == 'bright' else 1 - r; m = np.clip((r - (1 - p * (1 + soft))) / soft, 0, 1)[..., None]; m = m * m * (3 - 2 * m); return out(lin(A) * (1 - m) + lin(B) * m)

def blink(A, B, p, n, dark=.24, **_):
    """灯灭—灯亮：暗下去、黑一小会儿、新地方亮起来。只有一次明暗，不会频闪。"""
    h = (1 - dark) / 2; e = 1 - smooth(p / h) if p < h else smooth((p - 1 + h) / h) if p > 1 - h else 0
    return out(lin(A if p < .5 else B) * np.float32([e ** 1.7, e ** 1.25, e]))          # 蓝先灭，残留一点烛火色

def blocks(A, B, p, n, rows=9, dir=(1, .45), pop=.34, seed=3, **_):
    """方块波：下一个镜头一格一格弹出来，沿 dir 方向推进。本系列的招牌转场，留给 ME→FRIEND 这种大转折。"""
    h, w = A.shape[:2]; c = h // rows; nx = -(-w // c); ny = -(-h // c); gx, gy = np.meshgrid(np.arange(nx), np.arange(ny)); d = gx * dir[0] / nx + gy * dir[1] / ny
    d = d + np.random.default_rng(seed).random(d.shape) * .16; d = (d - d.min()) / (d.max() - d.min()) * (1 - pop); O = A.copy()
    for j in range(ny):
        for i in range(nx):
            t = (p - d[j, i]) / pop
            if t <= 0: continue
            y0, x0 = j * c, i * c; y1, x1 = min(h, y0 + c), min(w, x0 + c); T = B[y0:y1, x0:x1]
            if t >= 1: O[y0:y1, x0:x1] = T; continue
            s = back(t); hh, ww = T.shape[:2]; a, b = max(2, round(hh * s)), max(2, round(ww * s)); R = cv2.resize(T, (b, a), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_LINEAR)
            R = cv2.addWeighted(R, 1, R, .45 * (1 - t), 6 * (1 - t)); cy, cx = (y0 + y1) // 2 - a // 2, (x0 + x1) // 2 - b // 2; Y0, X0, Y1, X1 = max(0, cy), max(0, cx), min(h, cy + a), min(w, cx + b)
            O[Y0:Y1, X0:X1] = R[Y0 - cy:Y1 - cy, X0 - cx:X1 - cx]
    return O

def wipe(A, B, p, n, edge=None, side='right', feather=3, **_):
    """遮挡擦除：柱子/门框的边扫过画面，边的 side 一侧换成 B。edge(p) 给出这条边在画面顶、底的 x（像素），由 project.py 算。"""
    h, w = A.shape[:2]; xt, xb = edge(p) if edge else ((1.05 - 1.1 * p) * w,) * 2
    x = np.linspace(xt, xb, h, dtype='f4')[:, None]; m = np.clip((np.arange(w, dtype='f4')[None] - x) / feather + .5, 0, 1); m = (m if side == 'right' else 1 - m)[..., None]
    return (A * (1 - m) + B * m + .5).astype('u1')

def slider(A, B, p, n, bar=.0035, lo=0., hi=1., **_):
    """前后对比滑条：左边 A 右边 B，分界线从 hi 滑到 lo。"""
    h, w = A.shape[:2]; x = int(w * (hi + (lo - hi) * smoother(p))); O = A.copy(); O[:, x:] = B[:, x:]; k = max(2, int(w * bar))
    if 0 < x < w: O[:, max(0, x - k):x + k] = 245
    return O

# ---- 跳过时间用的转场：剪辑点之前 A 照常走，之后停在最后一帧被翻走、抽走、打碎；B 从剪辑点开始走，两头都不用多留素材
def _over(o, I, m): return o * (1 - m[..., None]) + I * m[..., None]
def page(A, B, p, n, dir='left', **_):
    """翻页：右下角掀起来，卷着翻过去，纸背是地图纸的颜色。dir 是翻去的方向。"""
    if dir == 'right': return page(A[:, ::-1].copy(), B[:, ::-1].copy(), p, n)[:, ::-1].copy()
    h, w = A.shape[:2]; a = np.radians(24 - 14 * p); c, s = np.float32(np.cos(a)), np.float32(np.sin(a)); r = np.float32(h * .115); Y, X = np.mgrid[0:h, 0:w].astype('f4')
    hi = w * c + h * s; e = p * p * (3 - 2 * p) * .55 + p * .45; d = X * c + Y * s - np.float32(hi + r * .2 - (hi + r * 1.6) * e)          # d = 离折线多远
    sh = np.clip(1 - (d - r * .6) / (h * .16), 0, 1) * (d > 0); o = B * (1 - .55 * sh * sh)[..., None]                               # 下一页上的影子
    flat = d <= 0; q = np.clip(d / r, 0, 1); roll = (d > 0) & (d < r); lo = r * np.arcsin(q)
    def at(t): k = (t - d).astype('f4'); x, y = X + k * c, Y + k * s; return x, y, (flat | roll) & (x >= 0) & (x < w) & (y >= 0) & (y < h)
    x, y, m = at(np.where(flat, d, lo)); o = np.where(m[..., None], cv2.remap(A, x, y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) * (1 - .45 * q * q * roll)[..., None], o)
    x, y, m = at(np.where(flat, np.pi * r - d, np.pi * r - lo))
    if m.any():                                                                                                                   # 纸背，正面的画面淡淡透过来
        z = max(3, h * .013); g = .90 + .10 * np.sin(np.floor(x / z) * 12.9 + np.floor(y / z) * 78.2); b = .72 * np.float32((150, 196, 222)) * g[..., None] + .28 * cv2.remap(cv2.blur(A, (9, 9)), x, y, cv2.INTER_LINEAR)
        b *= np.where(flat, 1 - .22 * np.exp(np.minimum(d, 0) / (r * 1.1)), .66 + .42 * np.sin(np.pi * q * .9))[..., None]; ms = cv2.GaussianBlur(m.astype('f4'), (0, 0), h * .012); o = o * (1 - .38 * ms * (1 - m))[..., None]; o = np.where(m[..., None], b, o)
    return np.clip(o, 0, 255).astype('u1')

def pull(A, B, p, n, dir='left', **_):
    """抽出照片：画面松开、变成一张带白边的照片，被抽走。"""
    sd = -1 if dir == 'left' else 1; h, w = A.shape[:2]; u = smooth(p / .38); v = clamp((p - .34) / .66) ** 2.1; b = int(h * .016); C = cv2.copyMakeBorder(A, b, b, b, b, cv2.BORDER_CONSTANT, value=(240, 244, 246)); ch, cw = C.shape[:2]
    M = cv2.getRotationMatrix2D((cw / 2, ch / 2), sd * (3.2 * u + 9 * v), 1 - .15 * u); M[0, 2] += w / 2 - cw / 2 + sd * v * w * 1.25; M[1, 2] += h / 2 - ch / 2 - v * h * .10
    m = cv2.warpAffine(np.ones((ch, cw), 'f4'), M, (w, h)); I = cv2.warpAffine(C, M, (w, h)); t = np.roll(cv2.GaussianBlur(m, (0, 0), h * .028), (int(h * .016), int(-sd * h * .012)), (0, 1))
    return np.clip(_over(B * (.50 + .50 * smooth((p - .25) / .6)) * (1 - .6 * t * min(1, u * 2))[..., None], I.astype('f4'), m), 0, 255).astype('u1')

def fade(A, B, p, n, **_):
    """淡出再淡入：过了很久，或者天黑了。"""
    k = 1 - smooth(p / .46) if p < .5 else smooth((p - .52) / .48); return (np.float32(A if p < .5 else B) * k).astype('u1')

def _cracks(h, w, hit, k, seed):
    """从 hit 往外爬的像素裂纹，k = 0..1 爬多远。自己画的，不用游戏贴图。"""
    c = max(2, h // 60); gh, gw = -(-h // c), -(-w // c); m = np.zeros((gh, gw), 'f4'); g = np.random.default_rng(seed); x0, y0 = hit[0] * gw, hit[1] * gh
    for j in range(11):
        a = (j + g.uniform(-.3, .3)) / 11 * 2 * np.pi; T = [(x0, y0, a, 1.)]
        while T:
            x, y, a, z = T.pop()
            for _ in range(int(gw * .5 * k * z)):
                x += np.cos(a); y += np.sin(a); a += g.normal(0, .22)
                if not (0 <= x < gw and 0 <= y < gh): break
                m[int(y), int(x)] = 1
                if z == 1 and g.random() < .05: T.append((x, y, a + g.choice([-.8, .8]), .35))
    return cv2.resize(m, (gw * c, gh * c), interpolation=cv2.INTER_NEAREST)[:h, :w]
def shatter(A, B, p, n, hit=(.5, .45), nx=16, ny=9, seed=5, **_):
    """碎屏：敲三下裂开，然后碎成方块掉下去。全片最重的一种。"""
    h, w = A.shape[:2]; k = min(3, int(p / .1) + 1) / 3; m = _cracks(h, w, hit, k, seed); lt = np.roll(m, (max(1, h // 360),) * 2, (0, 1)) * (1 - m); A = np.clip(A * (1 - .72 * m)[..., None] + 38 * lt[..., None], 0, 255).astype('f4')
    if p < .3: return A.astype('u1')
    q = (p - .3) / .7 * 1.12; o = B.astype('f4'); g = np.random.default_rng(seed); nx, ny = int(nx), int(ny); C = [(i, j, g.uniform(-1, 1), g.uniform(-1, 1), g.random()) for j in range(ny) for i in range(nx)]; far = lambda i, j: np.hypot((i + .5) / nx - hit[0], ((j + .5) / ny - hit[1]) * .56)
    for i, j, a, b, r in sorted(C, key=lambda c: -far(c[0], c[1])):                      # 离得远的先画，近处的盖在上面
        dd = .32 * far(i, j); t = max(0, q - dd) / (1 - dd); cx, cy = (i + .5) / nx, (j + .5) / ny; x = (cx + ((cx - hit[0]) * .9 + a * .10) * t) * w; y = (cy + ((cy - hit[1]) * .45 - .16 + b * .08) * t + 1.55 * t * t) * h
        T = A[int(j * h / ny):int((j + 1) * h / ny + .999), int(i * w / nx):int((i + 1) * w / nx + .999)] * (1 - .25 * min(1, t * 2)); th, tw = T.shape[:2]; s = 1 + .35 * t * (1 + r); R = int(np.hypot(tw, th) * s / 2 + 2); X, Y = int(x - R), int(y - R); u, v, U, V = max(0, X), max(0, Y), min(w, X + 2 * R), min(h, Y + 2 * R)
        if U <= u or V <= v: continue
        M = cv2.getRotationMatrix2D((tw / 2, th / 2), np.degrees(a * 2.2 * t), s); M[0, 2] += x - X - tw / 2; M[1, 2] += y - Y - th / 2; z = (slice(v - Y, V - Y), slice(u - X, U - X)); I = cv2.warpAffine(T, M, (2 * R, 2 * R), borderMode=cv2.BORDER_REPLICATE); e = cv2.warpAffine(np.ones((th, tw), 'f4'), M, (2 * R, 2 * R))
        if t > 0: k = int((6 + 10 * t) * h / 1080); o[v:V, u:U] *= (1 - .3 * np.roll(e, (k, k), (0, 1))[z] * (1 - e[z]))[..., None]
        o[v:V, u:U] = _over(o[v:V, u:U], I[z], e[z])
    return np.clip(o, 0, 255).astype('u1')

def chop(A, B, p, n, deg=78, c=(.5, .5), rot=4., **_):
    """劈开：一道亮边划过去，画面裂成两半往两边倒。deg 是刀口角度，90 = 竖着劈，28 = 斜着劈。"""
    h, w = A.shape[:2]; a = np.radians(deg); nx, ny = -np.sin(a), np.cos(a); Y, X = np.mgrid[0:h, 0:w].astype('f4'); D = ((X - c[0] * w) * nx + (Y - c[1] * h) * ny).astype('f4'); e = p * p * (3 - 2 * p) * .35 + p ** 3 * .65; o = B.astype('f4')
    for sg in (1, -1):
        M = cv2.getRotationMatrix2D((c[0] * w, c[1] * h), -sg * rot * e, 1 + .06 * e); M[:, 2] += np.array((nx, ny)) * sg * 1.05 * e * w * .62; m = cv2.warpAffine(np.clip(D * sg + .5, 0, 1), M, (w, h))
        o *= (1 - .45 * np.roll(cv2.GaussianBlur(m, (0, 0), 14 * w / 1920), int(10 * w / 1920), 1) * (1 - m))[..., None]; o = _over(o, cv2.warpAffine(A, M, (w, h)).astype('f4'), m)
    if p < .45:                                                                          # 刀光顺着刀口跑过去，然后变细
        k = 1 - p / .45; L = (X - c[0] * w) * np.cos(a) + (Y - c[1] * h) * np.sin(a); t = (9 * k + 1) * w / 1920; o += ((np.exp(-(D / t) ** 2) + .5 * np.exp(-(D / (t * 6)) ** 2)) * np.clip((np.hypot(w, h) * (-.55 + 1.3 * clamp(p / .16)) - L) / 60, 0, 1) * k)[..., None] * np.float32((255, 250, 240))
    return np.clip(o, 0, 255).astype('u1')

TRANS = dict(whip=whip, zoom=zoom, dissolve=dissolve, luma=luma, blink=blink, blocks=blocks, wipe=wipe, slider=slider,
             page=page, pull=pull, fade=fade, shatter=shatter, chop=chop)
OVERLAP = {'dissolve', 'luma', 'blocks', 'wipe', 'slider'}      # 这些转场要同时用到前后两个镜头，剪辑点两侧要留余量
LEAD = dict(page=.24, pull=.31, fade=.47, shatter=.35, chop=.25)      # 跳时间的转场：剪辑点之前占总长的几成；其余转场剪辑点在正中间
DEFAULT_FRAMES = dict(whip=12, zoom=14, dissolve=20, luma=20, blink=16, blocks=22, wipe=14, slider=40,
                      page=18, pull=16, fade=18, shatter=20, chop=12)      # 24-30 fps 下的总帧数
