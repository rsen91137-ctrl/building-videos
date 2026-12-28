#!/usr/bin/env python3
"""世界坐标 → 屏幕坐标。镜头路径是我们自己写的，所以任何一点在每一帧的位置都能直接算，不用手工跟踪。

project.py 路径.key 帧率 point X Y Z                      这个点每帧在画面哪里（贴标签、匹配剪辑对位置用）
project.py 路径.key 帧率 edge X Z Y0 Y1 起帧 止帧 [-o e.tsv]   竖直柱边在每帧的位置，给 timeline.py 的 wipe:edge= 用
project.py 路径.key 帧率 pick 帧 px py --blocks 目录          画面上这个像素是哪个方块（目录里要有 toolkit/tools/dense.py 生成的 g.npy、airids.npy）
选项：--fov 70（竖直视角，和 path 命令一致；.key 第 7 列有值时以它为准） --size 1920x1080
"""
import argparse, numpy as np
def pose(K, t):
    """和 shotcam 的 Cam.pose 完全一致：Catmull-Rom；关键帧不超过 4 个时整体带缓入缓出。"""
    n = len(K); T = K[-1, 0]
    if n == 1: return K[0, 1:]
    u = min(1, max(0, t / T)); u = (u ** 3 * (u * (u * 6 - 15) + 10)) * .6 + u * .4 if n <= 4 else u; t = u * T; i = 0
    while i < n - 2 and t > K[i + 1, 0]: i += 1
    a = (t - K[i, 0]) / (K[i + 1, 0] - K[i, 0]); p0, p1, p2, p3 = K[max(0, i - 1)], K[i], K[i + 1], K[min(n - 1, i + 2)]; m1 = (p2 - p0) * .5 if i else p2 - p1; m2 = (p3 - p1) * .5 if i < n - 2 else p2 - p1
    return ((2 * a ** 3 - 3 * a * a + 1) * p1 + (a ** 3 - 2 * a * a + a) * m1 + (3 * a * a - 2 * a ** 3) * p2 + (a ** 3 - a * a) * m2)[1:]
def basis(p):
    y, q = np.radians(p[3]), np.radians(p[4]); f = np.array([-np.sin(y) * np.cos(q), -np.sin(q), np.cos(y) * np.cos(q)]); r = np.array([-np.cos(y), 0, -np.sin(y)]); return f, r, np.cross(r, f)
def screen(p, X, W, H, fov=70.):
    f, r, u = basis(p); d = np.asarray(X, float) - p[:3]; z = d @ f; k = H / 2 / np.tan(np.radians(p[5] if len(p) > 5 else fov) / 2); return W / 2 + d @ r / z * k, H / 2 - d @ u / z * k, z
def pick(p, x, y, W, H, g, air, o=(-176, -64, -208), fov=70., far=80):
    f, r, u = basis(p); k = H / 2 / np.tan(np.radians(p[5] if len(p) > 5 else fov) / 2); d = f + r * ((x - W / 2) / k) + u * ((H / 2 - y) / k); d /= np.linalg.norm(d)
    for s in np.arange(.05, far, .02):
        q = p[:3] + d * s; b = np.floor(q).astype(int); i = (b[1] - o[1], b[2] - o[2], b[0] - o[0])
        if not air[g[i]]: return b, q, s
if __name__ == '__main__':
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument('key'); a.add_argument('fps', type=float); a.add_argument('mode', choices=['point', 'edge', 'pick']); a.add_argument('v', nargs='+', type=float); a.add_argument('--fov', type=float, default=70); a.add_argument('--size', default='1920x1080'); a.add_argument('--blocks'); a.add_argument('-o'); a = a.parse_args()
    K = np.array([[float(x) for x in l.split()] for l in open(a.key) if l.strip()]); W, H = map(int, a.size.split('x')); N = int(round(K[-1, 0] * a.fps)) + 1
    if a.mode == 'point':
        for i in range(N): x, y, z = screen(pose(K, i / a.fps), a.v, W, H, a.fov); print(f'{i}\t{x:.0f}\t{y:.0f}\t{z:.1f} 格\t' + ('在画面内' if z > 0 and 0 <= x < W and 0 <= y < H else '-'))
    elif a.mode == 'edge':
        X, Z, y0, y1, s, e = a.v; L = []
        for i in range(int(s), int(e) + 1):
            p = pose(K, i / a.fps); (xa, ya, za), (xb, yb, zb) = screen(p, (X, y1, Z), W, H, a.fov), screen(p, (X, y0, Z), W, H, a.fov)
            if min(za, zb) <= .05: L.append(L[-1] if L else '0\t0'); continue
            m = (xb - xa) / (yb - ya); L.append(f'{(xa - ya * m) / W:.5f}\t{(xa + (H - ya) * m) / W:.5f}')       # 延长到画面顶边、底边
        t = '# 柱边在画面顶、底的横向位置（0=左 1=右），每行一帧\n' + '\n'.join(L) + '\n'; open(a.o, 'w', encoding='utf-8').write(t) if a.o else print(t)
    else:
        g = np.load(a.blocks + '/g.npy', mmap_mode='r'); air = np.load(a.blocks + '/airids.npy'); p = pose(K, a.v[0] / a.fps); r = pick(p, a.v[1], a.v[2], W, H, g, air, fov=a.fov); print('没有碰到方块' if r is None else f'方块 {r[0].tolist()}，距离 {r[2]:.1f} 格，落点 {np.round(r[1], 2).tolist()}')
