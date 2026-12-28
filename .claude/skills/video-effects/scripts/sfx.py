#!/usr/bin/env python3
"""合成转场音效（自己合成，没有版权问题，可以放进仓库和成片）。

用法：sfx.py 输出目录            生成 whoosh / whoosh_short / riser / impact / thud / pop / switch / rumble 的 wav
也可以 import：SFX['whoosh'](秒数) 返回 (48k 立体声 float32 数组, 峰值所在秒)。timeline.py 用“峰值秒”把最响处对到剪辑点上。
"""
import numpy as np, sys, os, wave
R = 48000

def _band(x, f0, f1, q=.9):
    """中心频率从 f0 滑到 f1 的带通（状态变量滤波，逐块更新系数）。"""
    n = len(x); y = np.zeros(n); lo = bp = 0.; f = np.geomspace(f0, f1, n) if np.isscalar(f1) else f1
    g = 2 * np.sin(np.pi * np.minimum(f, R / 6.5) / R)
    for i in range(n):
        lo += g[i] * bp; hi = x[i] - lo - q * bp; bp += g[i] * hi; y[i] = bp
    return y
def _env(n, peak, a=2.6, b=2.2):
    t = np.arange(n) / n; return np.where(t < peak, (t / peak) ** a, np.clip((1 - t) / (1 - peak), 0, 1) ** b)
def _st(l, r=None, level=.8):
    s = np.stack([l, l if r is None else r], 1); return (s / max(1e-9, abs(s).max()) * level).astype('f4')
def _pan(x, p0, p1):
    a = np.linspace(p0, p1, len(x)) * np.pi / 2; return np.stack([x * np.cos(a), x * np.sin(a)], 1)

def whoosh(d=.55, peak=.55, lo=260, hi=2600, seed=1, right=True):
    """甩镜/穿过用。频率先升后降，最响处就是剪辑点；声像跟着画面走。"""
    n = int(d * R); g = np.random.default_rng(seed); k = int(n * peak); f = np.concatenate([np.geomspace(lo, hi, k), np.geomspace(hi, lo * 1.4, n - k)])
    x = _band(g.standard_normal(n), 0, f) + .35 * _band(g.standard_normal(n), 0, f * .33); s = _pan(x * _env(n, peak), .2 if right else .8, .8 if right else .2)
    return (s / abs(s).max() * .7).astype('f4'), d * peak
def riser(d=1.6, seed=2):
    """蓄势：接在大转折前面，最后一刻断掉，断点就是剪辑点。"""
    n = int(d * R); t = np.arange(n) / R; g = np.random.default_rng(seed); e = (t / d) ** 2.4
    x = _band(g.standard_normal(n), 300, 5200) * .8; f = 110 * 2 ** (2.2 * (t / d) ** 1.6); x += .35 * np.sin(2 * np.pi * np.cumsum(f) / R) * (1 + .3 * np.sin(2 * np.pi * (4 + 10 * t / d) * t)); x *= e
    m = int(.02 * R); x[-m:] *= np.linspace(1, 0, m); return _st(x, np.roll(x, 220), .6), d - .02
def impact(d=1.3, seed=3):
    """落点：低频下坠 + 一点碎响。"""
    n = int(d * R); t = np.arange(n) / R; f = 42 + 70 * np.exp(-t * 16); x = np.sin(2 * np.pi * np.cumsum(f) / R) * np.exp(-t * 4.6)
    x += .3 * _band(np.random.default_rng(seed).standard_normal(n), 2400, 300) * np.exp(-t * 22); m = int(.003 * R); x[:m] *= np.linspace(0, 1, m); x *= np.clip((d - t) / .2, 0, 1); return _st(np.tanh(1.6 * x), level=.85), .012
def thud(d=.28, seed=4):
    """方块落地：短、闷。"""
    n = int(d * R); t = np.arange(n) / R; x = np.sin(2 * np.pi * np.cumsum(95 + 120 * np.exp(-t * 60)) / R) * np.exp(-t * 20) + .5 * _band(np.random.default_rng(seed).standard_normal(n), 1500, 400) * np.exp(-t * 45); return _st(x, level=.7), .006
def pop(d=.11, seed=5, pitch=1.):
    """方块弹出：成串使用时把 pitch 在 0.85-1.2 之间随机一下，免得像机关枪。"""
    n = int(d * R); t = np.arange(n) / R; x = np.sin(2 * np.pi * np.cumsum((420 + 380 * np.exp(-t * 90)) * pitch) / R) * np.exp(-t * 52) + .25 * _band(np.random.default_rng(seed).standard_normal(n), 3000, 1200) * np.exp(-t * 90); return _st(x, level=.5), .004
def switch(d=.09, seed=6):
    """开灯的“嗒”。"""
    n = int(d * R); t = np.arange(n) / R; g = np.random.default_rng(seed); x = _band(g.standard_normal(n), 3800, 2200, .5) * np.exp(-t * 130); k = int(.018 * R); x[k:] += .6 * x[:-k]; return _st(x, level=.5), .002
def rumble(d=1.4, seed=7):
    """走廊快进时垫的低频风声。"""
    n = int(d * R); g = np.random.default_rng(seed); x = _band(g.standard_normal(n), 120, 420, .7) * _env(n, .6, 1.4, 1.4); return _st(x, np.roll(x, 900), .5), d * .6

SFX = dict(whoosh=whoosh, riser=riser, impact=impact, thud=thud, pop=pop, switch=switch, rumble=rumble)

def save(p, s):
    with wave.open(p, 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(R); w.writeframes((np.clip(s, -1, 1) * 32767).astype('<i2').tobytes())
if __name__ == '__main__':
    if len(sys.argv) != 2: sys.exit(__doc__)
    D = sys.argv[1]; os.makedirs(D, exist_ok=True)
    for k, f in {**SFX, 'whoosh_short': lambda: whoosh(.32, .55, 400, 3600, 8)}.items():
        s, pk = f(); save(f'{D}/{k}.wav', s); m = np.abs(s).max(1); print(f'{k:13s}{len(s) / R:5.2f}s  对齐点 {pk:.3f}s  实测最响 {np.convolve(m, np.ones(960) / 960, "same").argmax() / R:.3f}s')
