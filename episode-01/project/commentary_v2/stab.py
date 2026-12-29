# steady picture: the way of the camera is smoothed inside a tube as wide as the spare edge of the recording at that moment. One curve per unbroken piece of recording.
from src import *
import fx,tm
clamp,sm=fx.clamp,fx.smooth;W,H=1920,1080
def splitx(i):return -60+share(i)*2040
# --- camera on my picture: (centre x, centre y, zoom) from -> to, slow. The zoom buys the spare edge: a little more of it where I look about wildly
CALM=('wood1','wood2','wood3','wood4','table','trav1','trav2','trav3','found','view','copper','home','cook','vill','home2','ready')
CAM={'boss':((1030,660,1.19),(1125,700,1.62)),'spear':((1090,640,1.22),(1130,615,1.27)),'caught':((1000,760,1.12),(860,835,1.32)),'dead':((1152,560,1.14),(1152,560,1.20)),'splat':((1152,560,1.16),(1152,560,1.20)),
'ride':((1050,640,1.14),(1050,640,1.14)),'view':((1040,630,1.16),(1040,610,1.16)),'dusk':((1040,620,1.17),(1040,600,1.17)),'plank':((1080,690,1.17),(1100,690,1.22)),'eat':((1110,740,1.19),(1110,750,1.24)),'gape':((1080,700,1.19),(1080,700,1.27)),'stun':((1060,690,1.19),(1060,690,1.27)),'lookB':((1130,740,1.34),(1130,740,1.40))}
TOAST=((141.8,158.6),(324.5,330.5),(395.5,411.),(498.9,506.6))                             # recipe pop-ups, top right
def rest(k,j,i):
    n,a,b,K=ME[k];u=clamp((j/FPS-a)/(b-a));p,q=CAM.get(n,((1020,640,1.18),(1030,640,1.21)) if n in CALM else ((1012,625,1.26),(1016,625,1.29)));e=u if n!='boss' else fx.smoother(min(1,u*1.6))
    cx,cy,z=[p[m]*(1-e)+q[m]*e for m in range(3)];sr=share(i)
    if sr<.97:w=sm((.97-sr)/.4);cx=cx*(1-w)+1130*w;cy=cy*(1-w)+660*w                      # a slice of the picture: around the middle
    return cx,cy,z
def box(k,j,X):
    n,a,b,K=ME[k];s=float(np.interp(j/FPS,*zip(*K)));return min(max(X,40),W)/2,min(W,X+48),118 if any(q0<=s<=q1 for q0,q1 in TOAST) else 2,1178 if n in('ride','splat') or (n=='horse' and s>56.6) else 1214
MR=1.8
def room(k,j):
    """how far the window may move before it leaves the clean part of the recording: (lowest, highest) correction"""
    if ME[k][0]=='boss' and j/FPS>A('boss')+.35:return [-3,-3,-.2],[3,3,.2]                # the portrait stays framed as planned
    if ME[k][0] in('spear','caught','dead','splat'):return [-3,-3,-.05],[3,3,.05]          # menus stay straight
    cx,cy,z=rest(k,j,j);vis,R,top,bot=box(k,j,splitx(j));R=max(R,60);z=max(z,R/1922,H/(bot-top));x0=cx-vis/z;y0=cy-540/z;f=.93
    return [min(-4,f*(x0-(1926-R/z))),min(-4,f*(y0-(bot-H/z))),-MR],[max(4,f*(x0-3)),max(4,f*(y0-top)),MR]
def gauss(P,s):
    r=int(s*3+1);k=np.exp(-.5*(np.arange(-r,r+1)/s)**2);k/=k.sum();Q=np.pad(P,((r,r),(0,0)),'edge');return np.stack([np.convolve(Q[:,j],k,'valid') for j in range(P.shape[1])],1)
def tube(P,lo,hi,s=12,n=200):
    Q=P.copy()
    for j in range(n):Q=np.clip(gauss(Q,s),P+lo,P+hi)
    for s2 in (6,4,3,2):Q=np.clip(gauss(Q,s2),P+lo*1.05,P+hi*1.05)
    return Q
def runs():
    """clips that follow on in the recording share one curve"""
    R=[]
    for k,(n,a,b,K) in enumerate(ME):
        if R and abs(K[0][1]-ME[k-1][3][-1][1])<.09:R[-1].append(k)
        else:R.append([k])
    return R
def picks():
    """quick mining: out of the frames around every step, the ones that look the same way are taken (like a hyperlapse) instead of every third one"""
    O=np.zeros(END+1,int);tm.PICK=None
    for n,a,b,K in ME:
        r=(K[-1][1]-K[0][1])/(b-a)
        if r<2.2:continue
        i0,i1=int(round(a*FPS)),int(round(b*FPS));f0,f1=int(fpos(i0)),int(fpos(i1-1));N=i1-i0;F=f1-f0+1;P=PATH[f0:f1+1,:2];st=np.arange(1,int(r*2.6)+1);C=np.full(F,np.inf);C[0]=0;B=np.zeros((N,F),int)
        for m in range(1,N):
            best=np.full(F,np.inf);arg=np.zeros(F,int)
            for d in st:
                if d>=F:break
                c=C[:F-d]+np.minimum(np.hypot(*(P[d:]-P[:F-d]).T),260)+3.*(d-r)**2;g=np.full(F,np.inf);g[d:]=c;w=g<best;best[w]=g[w];arg[w]=np.arange(F)[w]-d
            C=best+.35*np.maximum(0,np.abs(np.arange(F)-m*r)-14*r);B[m]=arg
        q=int(np.argmin(C+np.abs(np.arange(F)-(F-1))*2));o=[q]
        for m in range(N-1,0,-1):q=B[m][q];o.append(q)
        O[i0:i1]=f0+np.array(o[::-1])
    np.save(V+'data/pick.npy',O);tm.PICK=O
COR=np.zeros((END+1,3))
def make():
    picks()
    for r in runs():
        i0,i1=int(round(ME[r[0]][1]*FPS)),int(round(ME[r[-1]][2]*FPS));P=np.array([where(fpos(i)) for i in range(i0,i1)]);P-=P[0]
        B=np.array([room(seg(i),i) for i in range(i0,i1)]);lo=-gauss(np.minimum(-B[:,0],np.inf),4);COR[i0:i1]=tube(P,np.maximum(lo,B[:,0]),np.minimum(gauss(B[:,1],4),B[:,1]))-P
    np.save(V+'data/cor.npy',COR)
F_=V+'data/cor.npy'
if __name__=='__main__':
    b4=lambda:np.array([where(fpos(i)) for i in range(int(round(ME[-1][2]*FPS)))])
    tm.PICK=None;P0=b4();make();P=np.array([where(fpos(i)) for i in range(int(round(ME[-1][2]*FPS)))]);v0=np.diff(P0,axis=0);v1=np.diff(P+COR[:len(P)],axis=0)
    J=lambda v:np.hypot(*np.diff(v,axis=0)[:,:2].T)
    for n in('wood1','walk','fight','again','horse','back2','trav1','trav2','trav4','trav5','mouth','dig1','dig2','dig3','dig4','dig5','wall','recess','coal2','out','sheep','vill','eat','look2'):
        a,b=int(A(n)*FPS)+2,int(Z(n)*FPS)-3;print(f'{n:6s} shake before {np.median(J(v0[a:b])):5.1f} / p90 {np.percentile(J(v0[a:b]),90):5.1f}   after {np.median(J(v1[a:b])):5.1f} / {np.percentile(J(v1[a:b]),90):5.1f}   fastest turn {np.hypot(*v0[a:b,:2].T).max():4.0f} -> {np.hypot(*v1[a:b,:2].T).max():4.0f} px/frame')
elif os.path.exists(F_):COR=np.load(F_)
