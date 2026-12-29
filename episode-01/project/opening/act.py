# the greeting, replayed: both players' recorded walk, look, waves, crouches and hits -> puppet rows at 30 fps
import sys,numpy as np;sys.path.insert(0,__import__('os').path.abspath(__file__+'/../../opening'))
from sofa import T,sw,ps,hu,row,SK,S
WH={'ME':'ME','FR':'FR'}
def series(k):
    K=sorted(T[k]);n=400;P=np.zeros((n,3));Y=np.zeros(n);I=np.zeros(n);q=K[0]
    for t in range(n):
        if t in T[k]:q=t
        v=T[k][q];P[t]=(v[0],v[1],v[2]);Y[t]=v[3];I[t]=v[4]
    return P,np.degrees(np.unwrap(np.radians(Y))),I
D={}
for n,k in WH.items():
    P,Y,I=series(k)
    if n=='ME':
        w=lambda a:(a+180)%360-180
        for t in range(0,284):Y[t]=np.clip(w(Y[t]),-52,30) if t<238 else np.clip(w(Y[t]),-50,-2) if t<272 else np.clip(w(Y[t]),-50,60)          # keep the face to the viewers while greeting
        Y[284:]=np.degrees(np.unwrap(np.radians(np.r_[Y[283],Y[284:]])))[1:]
        I=np.clip(I*.55,-16,40)
    # the friend's packets arrive every 2-4 ticks: smooth the steps the way the client does
    ker=np.array([1,2,3,2,1])/9 if n=='FR' else np.array([1,2,1])/4;pad=len(ker)//2;sm=lambda a:np.convolve(np.pad(a,pad,'edge'),ker,'valid')
    Y=sm(Y);I=sm(I)
    if n=='FR':P=np.stack([sm(P[:,c]) for c in range(3)],1)
    B=np.zeros(400);b=Y[0]
    for t in range(400):
        mv=np.hypot(*(P[t]-P[max(0,t-1)])[[0,2]]);act=any(0<=t-s<6 for s in sw[k])
        if act or mv>.02:b+=(Y[t]-b)*.3
        b=np.clip(b,Y[t]-50,Y[t]+50);B[t]=b
    D[n]=dict(P=P,Y=Y,I=I,B=B,k=k)
def state(n,t):
    d=D[n];k=d['k'];t=min(max(t,0),398.99);a=int(t);u=t-a;L=lambda A:A[a]*(1-u)+A[a+1]*u
    s=-1
    for q in sw[k]:
        if 0<=t-q<6:s=(t-q)/6
    c=0
    for q,p,_ in ps[k]:
        if q<=t:c=int(p==5)
    h=max([1-(t-q)/10 for q in hu[k] if 0<=t-q<10],default=0);v=np.linalg.norm((d['P'][min(a+1,399)]-d['P'][a])[[0,2]])
    return L(d['P']),L(d['B']),L(d['Y']),L(d['I']),c,s,h,min(1,v*4)
def rows(f,t,skip=()):
    o=[]
    for i,n in enumerate(('ME','FR')):
        if n in skip:continue
        p,b,y,q,c,s,h,w=state(n,t);o.append(row(f,i,p,b,y,q,crouch=c,swing=s,hurt=h,walk=w,skin=5 if n=='ME' else 6))
    return o
