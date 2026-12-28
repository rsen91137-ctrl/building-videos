#!/usr/bin/env python3
"""找拍点和重拍，给剪辑点用。

用法：beats.py 音乐 [起始秒] [长度秒] [--bar 4] [-o beats.tsv]
对整首歌一起判断重拍（起音强度 + 低音起音 + 和弦变化三种线索投票），再把起点吸附到最近的重拍。
打印的 music_in 要原样写进分镜表，TSV 里的秒数是相对它算的。TSV 每行：拍号  秒  是否重拍  强度
“把握”低于 0.3 就说明重拍不明显，听一遍再决定，或者只按拍、不按小节来剪。
"""
import argparse, warnings, numpy as np; warnings.filterwarnings('ignore')
import librosa
def analyse(path, bar=4, limit=300):
    y, sr = librosa.load(path, sr=22050, mono=True, duration=limit); hop = 256; o = librosa.onset.onset_strength(y=y, sr=sr, hop_length=hop, aggregate=np.median)
    _, b = librosa.beat.beat_track(onset_envelope=o, sr=sr, hop_length=hop, trim=False); b = np.asarray(b); n = len(b); w = 4; near = lambda v: np.array([v[max(0, i - w):i + w + 1].max() for i in b])
    S = np.abs(librosa.stft(y, hop_length=hop)); f = librosa.fft_frequencies(sr=sr); low = librosa.onset.onset_strength(S=librosa.amplitude_to_db(S[(f > 40) & (f < 260)], ref=np.max), sr=sr, hop_length=hop)
    C = librosa.util.sync(librosa.feature.chroma_cqt(y=y, sr=sr, hop_length=hop), b, aggregate=np.mean); nov = np.zeros(n)
    for i in range(2, n - 2): p, q = C[:, i - 1:i + 1].mean(1), C[:, i + 1:i + 3].mean(1); nov[i] = 1 - p @ q / (np.linalg.norm(p) * np.linalg.norm(q) + 1e-9)
    z = lambda v: (v - v.mean()) / (v.std() + 1e-9); st = near(o); s = z(st) + z(near(low)) + z(nov); r = [s[k::bar].mean() for k in range(bar)]; k = int(np.argmax(r)); u = sorted(r)
    t = librosa.frames_to_time([max(0, i - w) + int(np.argmax(o[max(0, i - w):i + w + 1])) for i in b], sr=sr, hop_length=hop); g = np.polyval(np.polyfit(np.arange(n), t, 1), np.arange(n))
    even = np.std(t - g) < .025                               # 速度恒定的曲子用等距网格，比逐拍检测更准
    return (g if even else t), np.arange(n) % bar == k, st / st.max(), u[-1] - u[-2], even
if __name__ == '__main__':
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument('music'); a.add_argument('start', nargs='?', type=float, default=0); a.add_argument('dur', nargs='?', type=float, default=60); a.add_argument('--bar', type=int, default=4); a.add_argument('-o'); a = a.parse_args()
    t, d, s, conf, even = analyse(a.music, a.bar); g = float(np.median(np.diff(t))); D = t[d]; t0 = float(D[np.argmin(abs(D - a.start))]); m = (t >= t0 - 1e-6) & (t <= t0 + a.dur + 2 * g)
    print(f'{60 / g:.2f} BPM（{"速度恒定" if even else "速度有浮动"}），一拍 {g:.3f}s，一小节 {g * a.bar:.2f}s，重拍把握 {conf:.2f}{"（偏低，请听一遍确认）" if conf < .3 else ""}\nmusic_in={t0:.3f}')
    L = [f'{i}\t{x - t0:.3f}\t{int(k)}\t{v:.2f}' for i, (x, k, v) in enumerate(zip(t[m], d[m], s[m]))]
    if a.o: open(a.o, 'w', encoding='utf-8').write('# 拍号\t秒\t重拍\t强度\n' + '\n'.join(L) + '\n'); print(f'写入 {a.o}，{len(L)} 拍')
    else: print('\n'.join(L))
