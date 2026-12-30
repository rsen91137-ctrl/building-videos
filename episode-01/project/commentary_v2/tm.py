# time: film frame -> clip, source second, source frame ; share of the screen ; friend's film
import sys,os,numpy as np;S=os.path.abspath(__file__+'/../..')+'/';V=S+'commentary_v2/'
sys.path[:0]=[V,os.path.abspath(__file__+'/../../../../.claude/skills/video-effects/scripts'),S+'opening']
from script import *;import fx
PTS=np.load(V+'data/pts.npy')                              # true time of every frame of the recording (its rate wanders a little)
PICK=np.load(V+'data/pick.npy') if os.path.exists(V+'data/pick.npy') else None
def seg(i):
    t=i/FPS
    for k,(n,a,b,K) in enumerate(ME):
        if a-1e-6<=t<b-1e-6:return k
    return len(ME)-1
def first(t):return int(np.ceil(t*FPS-1e-4))                 # first film frame at or after a second (cuts sit on quarter seconds: between two frames now and then)
def src(i):
    n,a,b,K=ME[seg(i)];o,s=zip(*K);return float(np.interp(i/FPS,o,s))
def speed(i):
    n,a,b,K=ME[seg(i)];t=min(i/FPS,b-1e-4)
    for (p,u),(q,v) in zip(K,K[1:]):
        if p-1e-6<=t<q:return (v-u)/(q-p)
    return 0.
def fpos(i):
    """position in the recording, in frames, with a fraction. Real-speed pieces run frame by frame: no doubled, no dropped picture"""
    if PICK is not None and i<len(PICK) and PICK[i]>0:return float(PICK[i])               # quick pieces: chosen by pace.py
    n,a,b,K=ME[seg(i)];t=i/FPS
    for (p,u),(q,v) in zip(K,K[1:]):
        if p-1e-6<=t<q-1e-6 or q==b:
            r=(v-u)/(q-p);x0=float(np.interp(u,PTS,np.arange(len(PTS))))
            if abs(r-1)<.02:return float(round(x0)+int(round((t-p)*FPS)))
            if r==0:return float(round(x0))
            x=float(np.interp(u+(t-p)*r,PTS,np.arange(len(PTS))));return float(round(x)) if r>1 else x      # whole pictures: a mix of two would show moving things twice
def share(i):
    v=1.
    for (t,s,n) in SHARE:
        f=first(t) if n==0 else int(round(t*FPS))                    # a jump has to fall on the very picture where the cut is
        if i<f:break
        if n==0:v=s;continue
        u=fx.clamp((i-f+1)/n);v=v+(s-v)*fx.smoother(u)
    return v
def friend(i):
    t=i/FPS
    for a,b,f,z in FR:
        if a-1e-6<=t<b-1e-6:return f,i-int(round(a*FPS))+int(round(z*FPS))                # whole frames only: none doubled, none skipped
    return None
