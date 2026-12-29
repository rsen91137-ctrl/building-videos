import sys,numpy as np;S=__import__('os').path.abspath(__file__+'/../..')+'/';sys.path[:0]=[S+'commentary',__import__('os').path.abspath(__file__+'/../../../../.claude/skills/video-effects/scripts'),S+'opening']
from script import *;import fx
def seg(i):
    t=i/FPS
    for k,(n,a,b,K) in enumerate(ME):
        if a-1e-6<=t<b-1e-6:return k
    return len(ME)-1
def src(i,at=None):
    n,a,b,K=ME[seg(i) if at is None else at];o,s=zip(*K);return float(np.interp(i/FPS,o,s))
def sfr(i):return int(round(src(i)*30))          # source frame number
def share(i):
    v=1.;t=i
    for (T,s,n) in SHARE:
        f=int(round(T*FPS))
        if i<f:break
        if n==0:v=s;continue
        u=fx.clamp((i-f+1)/n);e=1-(1-u)**3
        if n<=12:e=u if u<=0 else 1+1.9*(u-1)**3+.9*(u-1)**2          # a little overshoot: the line is pushed
        if n>=30:e=fx.smooth(u)
        v=v+(s-v)*e
    return v
def friend(i):
    t=i/FPS
    for a,b,f,z in FR:
        if a<=t<b:return f,int(round((t-a+z)*30))
    return None
if __name__=='__main__':
    need=sorted({sfr(i) for i in range(END)});print(END,'frames, needs',len(need),'source frames',need[0],need[-1])
    for n,a,b,K in ME:
        v=[(q[1]-p[1])/(q[0]-p[0]) for p,q in zip(K,K[1:])];print(f'{n:7s}{a:6.2f}-{b:5.2f}  speed {min(v):.2f}-{max(v):.2f}')
    for w,a,b,e,z in LINES:
        n=len(e.split());r=n/(b-a)
        if r>3.6 or b-a<.85:print('fast',round(r,1),w,a,b,e)
    for (w,a,b,e,z),(w2,a2,b2,e2,z2) in zip(LINES,LINES[1:]):
        if a2<b:print('overlap',e,e2)
