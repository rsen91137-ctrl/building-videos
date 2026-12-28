#!/usr/bin/env python3
"""成片质检：规格、响度、频闪、黑帧/定格、每镜时长，并把每个剪辑点前后的画面铺成一张图。

用法：check_video.py 视频.mp4 [--cuts 2.08,5.33 或 分镜.tsv] [--strip 输出.jpg] [--sheet 输出.jpg]
  --strip 每个剪辑点一行、连续 9 帧，专门看转场有没有接缝、重影、方向打架；不给 --cuts 时自动找硬切
  --sheet 整片每秒一格
频闪按 WCAG 2.3.1：任意一秒内超过 3 次闪烁（亮度来回变化 ≥10%，暗的一侧低于 0.8），且面积超过约 10° 视野的四分之一，就不合格。
"""
import argparse, json, os, re, subprocess, sys, numpy as np, cv2
def probe(p):
    q = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=codec_type,codec_name,width,height,r_frame_rate,duration,pix_fmt,channels,sample_rate:format=duration,size,bit_rate', '-of', 'json', p], capture_output=True, text=True, check=True).stdout); return q
def small(p, w=64, h=36):
    b = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-vf', f'scale={w}:{h}:flags=area,format=bgr24', '-f', 'rawvideo', '-'], capture_output=True, check=True).stdout; return np.frombuffer(b, 'u1').reshape(-1, h, w, 3)
def flashes(V, fps):
    """返回任意一秒内同一位置的最多闪烁次数，以及发生的时刻。"""
    c = V.astype('f4') / 255; L = np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4) @ np.float32([.0722, .7152, .2126]); n, h, w = L.shape
    hi, lo, d = L[0].copy(), L[0].copy(), np.zeros((h, w), 'i1'); T = np.zeros((n, h, w), 'i1')
    for i in range(1, n):                                            # 每格跟踪上一个极值，变化 >=0.1 且暗侧 <0.8 记一次跳变
        x = L[i]; hi = np.maximum(hi, x); lo = np.minimum(lo, x); up = (d <= 0) & (x - lo >= .1) & (lo < .8); dn = (d >= 0) & (hi - x >= .1) & (x < .8) & ~up
        T[i] = up * 1 - dn * 1; d[up] = 1; d[dn] = -1; hi[up | dn] = x[up | dn]; lo[up | dn] = x[up | dn]
    kw, kh = round(w / 3), round(h * 256 / 576); S = np.zeros((n, h + 1, w + 1), 'f4'); S[:, 1:, 1:] = T.cumsum(1).cumsum(2)                  # 1/3 画宽 x 256/576 画高 约等于 10 度视野
    r = max(1, round(fps * .08)); f = round(fps); best = 0; when = set()
    for y in range(0, h - kh + 1, max(1, kh // 4)):
        for x in range(0, w - kw + 1, max(1, kw // 4)):              # 视野内净变化（变亮的格子 - 变暗的格子）占到 1/4 才算一次跳变；镜头平移时两者相互抵消
            v = (S[:, y + kh, x + kw] - S[:, y, x + kw] - S[:, y + kh, x] + S[:, y, x]) / (kw * kh); c = np.concatenate([[0], v.cumsum()]); s = 0; e = -1; ev = []
            for i in np.where(np.abs(v) > .02)[0]:
                q = c[i + 1] - c[max(e + 1, i - r)]
                if q >= .25 and s != 1 or q <= -.25 and s != -1: s = 1 if q > 0 else -1; e = i; ev.append(i)
            ev = np.array(ev); m = [((ev >= a) & (ev < a + f)).sum() / 2 for a in ev]; best = max([best] + m); when |= {round(a / fps, 1) for a, b in zip(ev, m) if b > 3}
    return best, sorted(when)
def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument('video'); a.add_argument('--cuts'); a.add_argument('--strip'); a.add_argument('--sheet'); a = a.parse_args(); bad = []
    q = probe(a.video); v = next(s for s in q['streams'] if s['codec_type'] == 'video'); au = [s for s in q['streams'] if s['codec_type'] == 'audio']; f = [float(x) for x in v['r_frame_rate'].split('/')]; fps = f[0] / f[1]; V = small(a.video); n = len(V); D = n / fps
    print(f"规格  {v['width']}x{v['height']} {fps:g} fps  {n} 帧 {D:.2f} 秒  {v['codec_name']}/{v['pix_fmt']}  {int(q['format']['size']) / 1e6:.1f} MB  {int(q['format']['bit_rate']) / 1e6:.1f} Mbps")
    if v['pix_fmt'] != 'yuv420p': bad.append('像素格式不是 yuv420p，有些播放器打不开')
    head = open(a.video, 'rb').read(400000)
    if a.video.endswith('.mp4') and not (0 <= head.find(b'moov') < (head.find(b'mdat') if b'mdat' in head else 1e9)): bad.append('没有 faststart，网页上要等下载完才能播')
    if au:
        if abs(float(au[0].get('duration', D)) - D) > .15: bad.append(f"声音 {float(au[0]['duration']):.2f} 秒，画面 {D:.2f} 秒，长度对不上")
        r = subprocess.run(['ffmpeg', '-hide_banner', '-i', a.video, '-vn', '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr.rsplit('Integrated loudness', 1)[-1]; I = float(re.search(r'I:\s+(-?[\d.]+|-inf)', r).group(1)); P = float(re.search(r'Peak:\s+(-?[\d.]+|-inf)', r).group(1)); print(f'声音  {I:.1f} LUFS，真峰值 {P:.1f} dBTP')
        if I > -13: bad.append('比 -14 LUFS 响，YouTube 会压低')
        if I < -20: bad.append('整体偏小声，YouTube 不会替你调大')
        if P > -1: bad.append('峰值高于 -1 dBTP，转码后可能破音')
    else: print('声音  无')
    g = V.astype('f4').mean((1, 2, 3)); df = np.abs(np.diff(V.astype('f4'), axis=0)).mean((1, 2, 3)); 
    def runs(m, k): 
        o = []; s = None
        for i, x in enumerate(list(m) + [False]):
            if x and s is None: s = i
            if not x and s is not None: (i - s >= k) and o.append((round(s / fps, 2), round((i - s) / fps, 2))); s = None
        return o
    b = [r for r in runs(g < 6, max(2, fps * .3)) if r[0] > .5 and r[0] + r[1] < D - .2]; z = runs(df < .04, fps * .5)
    if b: bad.append(f'中间有黑场（秒, 时长）：{b}')
    if z: bad.append(f'画面定住（秒, 时长）：{z}')
    m, ev = flashes(V, fps); print(f'频闪  任意一秒最多 {m:g} 次（上限 3）'); m > 3 and bad.append(f'频闪超标，出现在 {ev[0]}-{ev[-1] + 1:.1f} 秒之间')
    if a.cuts and os.path.exists(a.cuts):
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import timeline; S = timeline.plan(a.cuts)[1]; C = [s['a'] for s in S[1:]]
    elif a.cuts: C = [round(float(x) * fps) for x in a.cuts.split(',')]
    else: med = np.array([np.median(df[max(0, i - 12):i + 13]) for i in range(len(df))]); C = [i + 1 for i in range(len(df)) if df[i] > 9 and df[i] > med[i] * 4 and df[i] == df[max(0, i - 4):i + 5].max()]
    d = np.diff([0] + C + [n]) / fps; print(f'镜头  {len(d)} 个，平均 {d.mean():.2f} 秒，最短 {d.min():.2f}，最长 {d.max():.2f}' + ('' if a.cuts else '（自动识别硬切，渐变和甩镜可能漏掉）'))
    if a.strip and C:
        X = cv2.VideoCapture(a.video); want = {c + k: (r, k + 4) for r, c in enumerate(C) for k in range(-4, 5)}; w = 320; h = round(w * v['height'] / v['width']); O = np.zeros((len(C) * h, 9 * w, 3), 'u1'); i = 0
        while True:
            ok, im = X.read()
            if not ok: break
            if i in want: r, k = want[i]; O[r * h:r * h + h, k * w:k * w + w] = cv2.resize(im, (w, h), interpolation=cv2.INTER_AREA)
            i += 1
        cv2.imwrite(a.strip, O); print('转场图', a.strip)
    if a.sheet: subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', a.video, '-vf', f'fps=1,scale=384:-1,tile=6x{int(np.ceil(D / 6))}', '-frames:v', '1', a.sheet], check=True); print('总览图', a.sheet)
    print('结果  ' + ('没有发现问题' if not bad else '需要处理：\n  - ' + '\n  - '.join(bad))); sys.exit(1 if bad else 0)
if __name__ == '__main__': main()
