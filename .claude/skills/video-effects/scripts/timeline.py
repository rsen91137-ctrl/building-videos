#!/usr/bin/env python3
"""按分镜表合成成片：剪切、变速、转场、音效、配乐、地点名一次出齐。

用法：timeline.py 分镜.tsv 输出.mp4 [--size 1280x720] [--plan] [--jobs 4]
  --plan 只打印时间线和提醒，不渲染；--size 临时改尺寸，先出小样。没改动的片段用缓存，反复调很快。

分镜表是制表符分隔的 TSV。以 #! 开头的行是全局设置，第一个普通行是表头，之后每行一个镜头：
  #! fps=24 size=1920x1080 src_fps=24 music=song.ogg music_in=104 beats=beats.tsv lead=1 lufs=-15 sfx_db=-6 fade_in=0.4 fade_out=1.5
  src    帧文件夹（00000.png 起）、视频文件或一张图片，相对分镜表所在目录。还没拍的镜头随便写个名字，会用写着名字的灰卡占位，先把节奏定下来再去渲染
  in     从素材第几秒开始
  dur    在成片里占多久：3.2 = 秒，4b = 4 拍（有 beats 就按真实拍点走，剪辑点提前 lead 帧）
  speed  1 | 0 定格 | 12 快进 | 1>10@0.5 结尾 0.5 秒加速 | 10>1@0.5 开头减速 | 10>1>10@0.4 两头都快
  gamma  亮度，1.2 = 提亮
  fx     空格分隔：punch@0.0 重拍顿一下  shake@1.2 震动  blueprint@0.2-1.6 蓝图扫成实景  push=1>1.05 缓慢推近
         noblur 快进不拖影  even 实录快进改回均匀抽帧（默认智能选帧，避免忽明忽暗）
  trans  到下一镜的转场：cut（默认）或 名字:参数=值,参数=值/总帧数，例 whip:dir=left/12  zoom:a=.62 .41/14  blocks  wipe:edge=e.tsv,side=right
         跳过时间用：page:dir=left  pull:dir=left  fade  shatter  chop:deg=78
  sfx    音效：空 = 按转场自动配；- = 不要；或 riser@-1.6 impact@0（相对本镜开头的秒数，对齐到音效峰值）
  vol    素材原声音量（只在 speed=1 时有效），jl = 声音提前/拖后秒数，例 0.3/0.5（J/L 剪辑）
  label  左下角地点名
  place  记账用的地点或正在做的事，不显示。写了它，--plan 会算每处停多久、通道占几成、同一件事里转场是不是太多；过路镜头写“通道”
"""
import sys, os, csv, json, hashlib, subprocess, argparse, multiprocessing as mp, functools, shutil
import cv2, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fx
SR = 48000; HERE = os.path.dirname(os.path.abspath(__file__))
FONT = next((f for f in ('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc', '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc') if os.path.exists(f)), None)

def load(path):
    G = dict(fps='24', size='1920x1080', src_fps='24', music='', music_in='0', beats='', lead='1', lufs='-15', sfx_db='-6', fade_in='0', fade_out='0'); rows = []; head = None
    for l in open(path, encoding='utf-8'):
        l = l.rstrip('\n')
        if l.startswith('#!'): G.update(kv.split('=', 1) for kv in l[2:].split()); continue
        if not l.strip() or l.startswith('#'): continue
        c = [x.strip() for x in l.split('\t')]
        if head is None: head = c; continue
        rows.append(dict(zip(head, c + [''] * (len(head) - len(c)))))
    return G, rows

def speed_fn(s, dur):
    """返回 speed(t)。变速在对数上走平滑曲线，听感和观感都是匀着加速的。"""
    s = s or '1'; body, _, r = s.partition('@'); v = [float(x) for x in body.split('>')]; r = float(r or .4)
    if len(v) == 1: return lambda t: v[0]
    v = [max(.02, x) for x in v]; lerp = lambda a, b, e: float(np.exp(np.log(a) + (np.log(b) - np.log(a)) * fx.smooth(e)))
    if len(v) == 3: return lambda t: lerp(v[0], v[1], t / r) if t < dur / 2 else lerp(v[1], v[2], (t - dur + r) / r)
    return (lambda t: lerp(v[0], v[1], t / r)) if v[0] > v[1] else (lambda t: lerp(v[0], v[1], (t - dur + r) / r))

def parse_trans(s, base):
    if not s or s == 'cut': return None
    s, _, n = s.partition('/'); name, _, o = s.partition(':'); opt = {}
    if name not in fx.TRANS: sys.exit(f'没有这个转场：{name}（可用：cut {" ".join(fx.TRANS)}）')
    for kv in filter(None, o.split(',')):
        k, v = kv.split('=')
        try: x = [float(q) for q in v.split()]; opt[k] = x[0] if len(x) == 1 else x
        except ValueError: opt[k] = os.path.join(base, v) if k == 'edge' else v
    n = int(n or fx.DEFAULT_FRAMES[name]); return name, n + n % 2, opt

def sides(tr):
    """转场在剪辑点前、后各占几帧"""
    if not tr: return 0, 0
    a = round(tr[1] * fx.LEAD.get(tr[0], .5)); return a, tr[1] - a

class Src:
    """帧文件夹直接读；视频先把用到的那一段抽成图片再读。"""
    def __init__(s, path, fps):
        s.path = path; s.still = not os.path.exists(path) or path.lower().endswith(('.png', '.jpg', '.jpeg')); s.video = os.path.isfile(path) and not s.still; s.off = 0
        if s.still: s.fps = fps; s.n = 1; s.dir = None
        elif s.video:
            q = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=r_frame_rate:format=duration', '-of', 'json', path], capture_output=True, text=True, check=True).stdout)
            a, b = q['streams'][0]['r_frame_rate'].split('/'); s.fps = float(a) / float(b); s.n = int(float(q['format']['duration']) * s.fps); s.dir = None
        else: s.dir = path; s.fps = fps; s.n = len([f for f in os.listdir(path) if f.endswith('.png')]); s.ext = 'png'
    def card(s, W, H, cache):
        k = hashlib.md5(f'{s.path}{os.path.exists(s.path) and os.path.getmtime(s.path)}{W}{H}'.encode()).hexdigest()[:10]; s.dir = f'{cache}/still_{k}'; s.ext = 'png'; os.makedirs(s.dir, exist_ok=True)
        im = cv2.imread(s.path) if os.path.exists(s.path) else None
        if im is None:
            from PIL import Image, ImageDraw, ImageFont
            I = Image.new('RGB', (W, H), (52, 56, 60)); ImageDraw.Draw(I).text((W // 2, H // 2), os.path.basename(s.path), font=ImageFont.truetype(FONT, H // 12), fill=(205, 210, 215), anchor='mm'); im = np.asarray(I)[..., ::-1]
        h, w = im.shape[:2]; z = max(W / w, H / h); im = cv2.resize(im, (max(W, round(w * z)), max(H, round(h * z))), interpolation=cv2.INTER_AREA if z < 1 else cv2.INTER_CUBIC); y, x = (im.shape[0] - H) // 2, (im.shape[1] - W) // 2
        cv2.imwrite(s.dir + '/00000.png', im[y:y + H, x:x + W])
    def small(s, a, b, w=64, h=36):
        r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{max(0, a / s.fps - .001):.4f}', '-i', s.path, '-frames:v', str(b - a + 1), '-vf', f'scale={w}:{h}:flags=area,format=gray', '-f', 'rawvideo', '-'], capture_output=True, check=True).stdout
        return np.frombuffer(r, 'u1').reshape(-1, h, w) / 255.
    def extract(s, a, b, W, H, cache):
        k = hashlib.md5(f'{s.path}{os.path.getmtime(s.path)}{a}{b}{W}{H}'.encode()).hexdigest()[:10]; d = f'{cache}/src_{k}'; s.dir, s.off, s.ext = d, a, 'jpg'
        if os.path.exists(d + '/ok'): return
        shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
        subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{max(0, a / s.fps - .001):.4f}', '-i', s.path, '-frames:v', str(b - a + 1), '-vf', f'scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H}', '-q:v', '1', '-qmin', '1', '-start_number', '0', d + '/%05d.jpg'], check=True); open(d + '/ok', 'w')

def plan(path, size=None):
    G, rows = load(path); base = os.path.dirname(os.path.abspath(path)); W, H = map(int, (size or G['size']).split('x')); F = float(G['fps']); warn = []; beats = None
    if G['beats']: beats = [float(l.split('\t')[1]) for l in open(os.path.join(base, G['beats']), encoding='utf-8') if l.strip() and l[0] != '#']
    S = []; cur = 0; bi = 0; srcs = {}
    for i, r in enumerate(rows):
        p = os.path.join(base, r['src']); srcs.setdefault(p, Src(p, float(r.get('sfps') or G['src_fps']))); d = r['dur']
        if d.endswith('b'):
            if beats is None: sys.exit('dur 用了拍数，但没有给 beats=')
            bi += float(d[:-1])
            if bi > len(beats) - 1: sys.exit(f'第 {i + 1} 镜之后拍点不够用了，beats.py 的长度给长一些')
            end = round(float(np.interp(bi, range(len(beats)), beats)) * F) - int(G['lead'])
        else:
            end = cur + round(float(d) * F)
            if beats: bi = float(np.interp((end + int(G['lead'])) / F, beats, range(len(beats))))
        n = end - cur; S.append(dict(i=i, p=p, a=cur, n=n, r=r, sp=speed_fn(r.get('speed'), n / F), tr=parse_trans(r.get('trans'), base))); cur = end
    N = cur; S[-1]['tr'] = None
    miss = []; odd = {}
    for s in S:                                                 # 每个输出帧对应素材的哪一刻（含转场要用的余量）
        q = srcs[s['p']]; h = 40; v = [s['sp'](min(max(k / F, 0), s['n'] / F)) for k in range(-h, s['n'] + h)]; c = np.concatenate([[0], np.cumsum(v)]) / F; c = c[:-1] - c[h]
        s['pos'] = lambda k, c=c, s=s, q=q, h=h: (float(s['r']['in'] or 0) + c[min(max(k + h, 0), len(c) - 1)]) * q.fps; s['v'] = lambda k, v=v, h=h: v[min(max(k + h, 0), len(v) - 1)]
        lo, hi = s['pos'](0), s['pos'](s['n'] - 1); d = s['n'] / F; fast = s['sp'](d / 2); s['pick'] = None
        if q.video and fast >= 3 and '>' not in (s['r'].get('speed') or '') and 'even' not in (s['r'].get('fx') or '').split():      # 实录快进：智能选帧，压住频闪
            a, b = max(0, int(lo)), min(q.n - 1, int(hi) + 1); s['pick'] = [a + i for i in fx.pick_frames(q.small(a, b), s['n'], fast * q.fps / F)]
        if q.still:
            s['pos'] = s['v'] = lambda k: 0
            if not os.path.exists(q.path): miss.append(f"{s['i'] + 1} {os.path.basename(s['r']['src'])}")
        elif hi > q.n - .5 or lo < 0: warn.append(f"第 {s['i'] + 1} 镜超出素材范围（用到第 {hi:.0f} 帧，素材只有 {q.n} 帧），末尾会定住")
        s['see'] = d - (sides(s['tr'])[0] + (sides(S[s['i'] - 1]['tr'])[1] if s['i'] else 0)) / F     # 扣掉两头转场，真正看得清的时间
        if .8 <= fast <= 1.5 and s['see'] < 1.5 and s['r'].get('place') != '通道': warn.append(f"第 {s['i'] + 1} 镜能看清的时间只有 {s['see']:.2f} 秒（已扣掉转场）；至少 1.5 秒，主要房间 3 秒以上")
        if fast <= 1.5 and d > 6: warn.append(f"第 {s['i'] + 1} 镜长 {d:.1f} 秒，超过 6 秒要保证画面里有新东西出现")
        if not q.still and abs(q.fps - F) > .01 and not s['r'].get('speed', '1').startswith('0'): odd.setdefault(f'{q.fps:g}', []).append(str(s['i'] + 1))
    P = {}
    for s in S:
        if s['r'].get('place'): P.setdefault(s['r']['place'], []).append(s['n'] / F)
    if P:
        run = sum(P.get('通道', [])) / (N / F); G['places'] = '，'.join(f'{k} {sum(v):.1f}' + (f'（{len(v)} 镜）' if len(v) > 1 else '') for k, v in P.items()) + f'；通道占 {run:.0%}'
        if run > .1: warn.append(f'通道占了 {run:.0%}，超过一成；用变速冲过去或直接切掉')
        for k, v in P.items():
            if k != '通道' and sum(v) > 10: warn.append(f'{k} 一共停了 {sum(v):.1f} 秒，超过 10 秒容易拖')
    for k, v in odd.items(): warn.append(f"第 {'、'.join(v)} 镜素材 {k} fps、成片 {F:g} fps，运动会有顿挫；尽量按成片帧率渲染")
    if miss: warn.insert(0, f'{len(miss)} 镜还没有素材，先用写着名字的灰卡占位：' + '，'.join(miss))
    hv = [s for s in S if s['tr'] and s['tr'][0] not in ('dissolve',)]
    if len(S) > 4 and len(hv) > (len(S) - 1) * .6: warn.append(f'{len(S) - 1} 个剪辑点里有 {len(hv)} 个重转场，超过六成会累；普通切换留给大多数剪辑点')
    R = []                                                      # 同一件事（place 相同、挨在一起）里面的特效转场
    for s in S:
        k = s['r'].get('place')
        if R and R[-1][0] == k: R[-1][1].append(s)
        else: R.append([k, [s]])
    for k, v in R:
        t = [x for x in v[:-1] if x['tr'] and x['tr'][0] != 'dissolve']
        if k and k != '通道' and len(t) > 1: warn.append(f"{k}（第 {v[0]['i'] + 1}–{v[-1]['i'] + 1} 镜）中间有 {len(t)} 个特效转场；同一件事里最多 1 个，其余直接切，或者少放几段、每段放长")
    return G, S, srcs, N, W, H, F, warn, base

def shot_desc(s, k, F):
    r = s['r']; v = s['v'](k); g = float(r.get('gamma') or 1); e = []; blur = v * .5 if v >= 1.5 and not s['pick'] else 0
    for t in (r.get('fx') or '').split():
        if t == 'noblur': blur = 0
        elif '@' in t:
            nm, _, a = t.partition('@'); e.append([nm, [round(k / F, 4)] + [float(x) for x in a.split('-')]])
        elif '=' in t:
            nm, _, a = t.partition('='); a = [float(x) for x in a.split('>')]; e.append([nm, [a[0] + (a[1] - a[0]) * k / max(1, s['n'] - 1)]])
    i = s['pick'][k] if s['pick'] and 0 <= k < s['n'] else int(round(s['pos'](k))); return [s['p'], i, round(blur, 2), g, e]

def describe(S, N, F):
    D = [None] * N
    for j, s in enumerate(S):
        L = s['r'].get('label')
        for k in range(s['n']):
            D[s['a'] + k] = dict(A=shot_desc(s, k, F), B=None, t=None, lab=[])
            if L:
                t = k / F; T = s['n'] / F; a = min(1, max(0, (t - .25) / .35), max(0, (T - .15 - t) / .3)); a > 0 and D[s['a'] + k]['lab'].append([L, round(a, 2)])
    for s, u in zip(S, S[1:]):
        if not s['tr']: continue
        nm, n, o = s['tr']; a, b = sides(s['tr']); skip = nm in fx.LEAD
        for m in range(-a, b):
            i = u['a'] + m
            if not 0 <= i < N: continue
            p = (m + a + .5) / n; q = dict(D[i]); both = nm in fx.OVERLAP or skip
            q['A'] = shot_desc(s, s['n'] + (min(m, -1) if skip else m), F) if both or m < 0 else None; q['B'] = shot_desc(u, max(m, 0) if skip else m, F) if both or m >= 0 else None; q['t'] = [nm, round(p, 4), n, o]; D[i] = q
    return D

@functools.lru_cache(6)
def _read(d, i, W, H, ext):
    im = cv2.imread(f'{d}/{i:05d}.{ext}')
    if im is None: raise SystemExit(f'读不到 {d}/{i:05d}.{ext}')
    return im if im.shape[:2] == (H, W) else cv2.resize(im, (W, H), interpolation=cv2.INTER_AREA)
def _shot(d, C):
    p, i, blur, g, e = d; q = C['srcs'][p]; W, H = C['W'], C['H']; i = min(max(i, q['off']), q['off'] + q['n'] - 1) - q['off']; f = lambda j: _read(q['dir'], min(max(j, 0), q['n'] - 1), W, H, q['ext']); im = f(i)
    if blur > .7: a = min(i, q['n'] - 2); im = fx.motion_blur(im, fx.flow(f(a), f(a + 1)), blur)
    im = fx.grade(im, g, C['con'], C['sat'])
    for nm, a in e:
        if nm == 'punch': im = fx.punch(im, a[0] - a[1])
        elif nm == 'shake': im = fx.shake(im, a[0] - a[1])
        elif nm == 'push': im = fx.affine(im, a[0])
        elif nm == 'blueprint' and a[0] < a[2]: im = fx.blueprint_reveal(im, fx.smooth((a[0] - a[1]) / (a[2] - a[1])))
    return im
@functools.lru_cache(32)
def _label(text, W, H):
    from PIL import Image, ImageDraw, ImageFont
    f = ImageFont.truetype(FONT, round(H * .062)); x, y = round(W * .065), round(H * .86); I = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(I)
    d.rectangle([x, y - H * .036, x + max(3, W * .0028), y + H * .036], fill='white', outline=(0, 0, 0, 160)); d.text((x + W * .016, y), text, font=f, fill='white', stroke_width=max(2, round(H * .0035)), stroke_fill=(0, 0, 0, 215), anchor='lm')
    b = I.getbbox(); a = np.asarray(I.crop(b)).astype('f4'); return b, a[..., 2::-1].copy(), a[..., 3:] / 255
@functools.lru_cache(8)
def _edge(path, W):
    E = np.array([[float(v) for v in l.split('\t')] for l in open(path) if l.strip() and l[0] != '#']); return lambda p: tuple(np.interp(p * len(E) - .5, range(len(E)), E[:, c]) * W for c in (0, 1))      # 行数等于转场帧数时逐帧精确对应
def render(D, C):
    A = _shot(D['A'], C) if D['A'] else None; B = _shot(D['B'], C) if D['B'] else None; im = A if A is not None else B
    if D['t']:
        nm, p, n, o = D['t']; o = dict(o)
        if 'edge' in o: o['edge'] = _edge(o['edge'], C['W'])
        im = fx.TRANS[nm](A if A is not None else B, B if B is not None else A, p, n, **o)
    for text, a in D['lab']:
        (x0, y0, x1, y1), c, m = _label(text, C['W'], C['H']); m = m * a; im = im.copy() if not im.flags.writeable else im; im[y0:y1, x0:x1] = (im[y0:y1, x0:x1] * (1 - m) + c * m + .5).astype('u1')
    return im
def _chunk(job):
    path, ds, C = job
    if os.path.exists(path): return 0
    t = path + '.tmp.mp4'; e = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f"{C['W']}x{C['H']}", '-r', str(C['F']), '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:v', 'libx264', '-crf', '17', '-preset', 'fast', '-threads', '1', t], stdin=subprocess.PIPE)
    for d in ds: e.stdin.write(np.ascontiguousarray(render(d, C)).tobytes())
    e.stdin.close()
    if e.wait(): raise SystemExit('编码失败')
    os.replace(t, path); return len(ds)

AUTO = dict(whip=[('whoosh', .32)], zoom=[('whoosh', .55)], blocks=[('impact', 1.2)], slider=[], wipe=[], dissolve=[], luma=[], fade=[], page=[('whoosh', .42)], pull=[('switch', .09), ('whoosh', .42)], shatter=[('impact', .9)], chop=[('thud', .28), ('whoosh', .3)], blink=[('switch', .09)])
def audio(G, S, N, F, base, out):
    import sfx; T = N / F; n = int(T * SR); M = np.zeros((n, 2), 'f4'); X = M.copy(); O = M.copy(); note = []
    def dec(p, ss, t): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{max(0, ss):.4f}', '-t', f'{t:.4f}', '-i', p, '-vn', '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, 'f4').reshape(-1, 2).copy()
    def put(D, s, t):
        a = int(round(t * SR)); b = max(0, -a); e = min(len(s), n - a)
        if e > b: D[a + b:a + e] += s[b:e]
    if G['music']: m = dec(os.path.join(base, G['music']), float(G['music_in']), T)[:n]; M[:len(m)] = m
    g = 10 ** (float(G['sfx_db']) / 20)
    for j, s in enumerate(S):
        r = s['r']; t0 = s['a'] / F; x = r.get('sfx', ''); auto = AUTO.get(s['tr'][0], []) if s['tr'] else []
        if x != '-':
            for q in x.split(): nm, _, at = q.partition('@'); w, pk = sfx.SFX[nm](); put(X, w * g, t0 + float(at or 0) - pk); note.append((t0 + float(at or 0), nm))
            if not (S[j + 1]['r'].get('sfx') if j + 1 < len(S) else '-'):       # 下一镜没写音效，就按转场自动配
                for nm, d in auto: w, pk = sfx.SFX[nm](d); put(X, w * g, S[j + 1]['a'] / F - pk); note.append((S[j + 1]['a'] / F, nm))
        if float(r.get('vol') or 0) and (r.get('speed') or '1') == '1' and os.path.isfile(s['p']):
            J, _, L = (r.get('jl') or '0.03/0.03').partition('/'); J, L = float(J), float(L or 0); J = min(J, float(r['in'] or 0), t0); w = dec(s['p'], float(r['in'] or 0) - J, s['n'] / F + J + L); k = min(len(w) // 2, int(max(.02, min(J, L) or .02) * SR)); e = np.ones(len(w), 'f4'); e[:k] = np.linspace(0, 1, k); e[-k:] = np.linspace(1, 0, k); put(O, w * e[:, None] * float(r['vol']), t0 - J)
    if abs(M).max() > 0:                                          # 原声或音效响的时候，音乐让一让
        k = SR // 10; e = np.convolve(np.abs(O + X * .6).max(1)[::k // 10], np.ones(20) / 20, 'same'); d = np.interp(np.arange(n), np.arange(len(e)) * (k // 10), 1 / (1 + np.clip(e * 3.2, 0, .9))); M *= d[:, None].astype('f4')
    def write(D, p, fi=0., fo=0.):
        def lufs(af): r = subprocess.run(['ffmpeg', '-hide_banner', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-af', af + 'ebur128', '-f', 'null', '-'], input=D.tobytes(), capture_output=True).stderr.decode(); return float(r.rsplit('I:', 1)[1].split()[0])
        lim = lambda g: f'volume={g:.2f}dB,aresample=192000,alimiter=limit=0.75:attack=4:release=120:level=disabled,aresample={SR},'       # 升采样后限幅，压住真峰值
        I = lufs(''); gain = 0 if I < -69 else min(24, float(G['lufs']) - I)
        if I >= -69: gain += min(4, max(0, float(G['lufs']) - lufs(lim(gain))))                                                     # 限幅会吃掉一点响度，补一次
        af = lim(gain) + (f'afade=in:st=0:d={fi},' if fi else '') + (f'afade=out:st={T - fo:.3f}:d={fo},' if fo else '') + 'anull'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-af', af, '-c:a', 'aac', '-b:a', '384k', p], input=D.tobytes(), check=True)
    f = float(G['fade_in']), float(G['fade_out']); have = abs(M).max() > 0; write(M + X + O, out + '.mix.m4a', *f)
    if have: write(X + O, out + '.nomusic.m4a', *f)
    return have, sorted(note)

def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument('board'); a.add_argument('out', nargs='?'); a.add_argument('--size'); a.add_argument('--plan', action='store_true'); a.add_argument('--jobs', type=int, default=os.cpu_count()); a = a.parse_args()
    G, S, srcs, N, W, H, F, warn, base = plan(a.board, a.size)
    print(' 镜   开始    时长   看清   倍速        转场        地点/说明')
    for s in S: r = s['r']; print(f"{s['i'] + 1:3d} {s['a'] / F:7.2f} {s['n'] / F:6.2f} {s['see']:6.2f}   {r.get('speed') or '1':11s} {(s['tr'] or ['cut'])[0]:10s} {r.get('label', '')} {r.get('note', '')}")
    print(f'共 {len(S)} 镜，{N / F:.2f} 秒，平均每镜 {N / F / len(S):.2f} 秒'); G.get('places') and print('每处停留（秒）：' + G['places']);[print('提醒：', w) for w in warn]
    if a.plan or not a.out: return
    D = describe(S, N, F); cache = a.out + '.parts'; os.makedirs(cache, exist_ok=True)
    fi, fo = round(float(G['fade_in']) * F), round(float(G['fade_out']) * F)
    for p, q in srcs.items():
        if q.still: q.card(W, H, cache)
        elif q.video: u = [d[k][1] for d in D for k in 'AB' if d[k] and d[k][0] == p]; q.extract(max(0, min(u)), min(q.n - 1, max(u) + 1), W, H, cache)
    C = dict(W=W, H=H, F=F, con=float(G.get('contrast', 1.06)), sat=float(G.get('sat', 1.05)), srcs={p: dict(dir=q.dir, off=q.off, ext=q.ext, n=len([f for f in os.listdir(q.dir) if f.endswith(q.ext)])) for p, q in srcs.items()})
    ver = hashlib.md5(open(HERE + '/fx.py', 'rb').read() + open(__file__, 'rb').read() + json.dumps([C[k] for k in ('W', 'H', 'F', 'con', 'sat')]).encode()).hexdigest(); J = []
    for i in range(0, N, 36): ds = D[i:i + 36]; J.append((f"{cache}/{hashlib.md5((ver + json.dumps(ds)).encode()).hexdigest()}.mp4", ds, C))
    with mp.Pool(a.jobs) as P: done = sum(P.imap_unordered(_chunk, J, chunksize=1))
    open(cache + '/list.txt', 'w').write(''.join(f"file '{os.path.abspath(j[0])}'\n" for j in J)); have, note = audio(G, S, N, F, base, a.out); T = N / F
    vf = ','.join(([f"fade=in:0:{fi}"] if fi else []) + ([f"fade=out:{N - fo}:{fo}"] if fo else [])); v = ['-vf', vf, '-c:v', 'libx264', '-crf', '16', '-preset', 'fast', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709'] if vf else ['-c:v', 'copy']
    outs = [(a.out, '.mix.m4a')] + ([(a.out.replace('.mp4', '_no_music.mp4'), '.nomusic.m4a')] if have else [])
    for k, (o, m) in enumerate(outs):
        if k == 0: subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', cache + '/list.txt', '-i', a.out + m, '-map', '0:v', '-map', '1:a'] + v + ['-c:a', 'copy', '-t', f'{T:.4f}', '-movflags', '+faststart', o], check=True)
        else: subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', a.out, '-i', a.out + m, '-map', '0:v', '-map', '1:a', '-c', 'copy', '-movflags', '+faststart', o], check=True)
        os.remove(a.out + m)
    print(f'新渲染 {done} 帧，缓存 {N - done} 帧 →', '，'.join(o for o, _ in outs)); print('音效：', '  '.join(f'{t:.2f}s {n}' for t, n in note) or '无')
if __name__ == '__main__': main()
