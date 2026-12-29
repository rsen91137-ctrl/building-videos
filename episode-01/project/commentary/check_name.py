# is a player's name readable anywhere in a finished film?   check_name.py film.mp4 firstframe lastframe
# the name itself stays out of the repository: write it into commentary/data/word.txt (ignored by git)
import sys;sys.path.insert(0,__import__('os').path.abspath(__file__+'/../../commentary'))
from comp import *;from multiprocessing import Pool
WORD=open(S+'commentary/data/word.txt').read().strip();T=np.pad(ov.bits(WORD).astype('f4'),1);TH,TW=T.shape
def part(a):
    cv2.setNumThreads(1);c=cv2.VideoCapture(sys.argv[1]);c.set(cv2.CAP_PROP_POS_FRAMES,a[0]);o=[]
    for i in range(*a):
        ok,I=c.read()
        if not ok:break
        g0=cv2.cvtColor(I,cv2.COLOR_BGR2GRAY).astype('f4');best=(0,)
        for w in(60,75,92,112,138,170,215,280,380,520):
            dn=max(1,w/TW/1.5);g=cv2.resize(g0,None,fx=1/dn,fy=1/dn,interpolation=cv2.INTER_AREA) if dn>1 else g0;tw=int(w/dn);th=max(6,int(TH*w/TW/dn));s=max(1.,tw*.05)
            G=np.clip(g-cv2.GaussianBlur(g,(0,0),s),-60,60);t=cv2.resize(T,(tw,th),interpolation=cv2.INTER_AREA);t=t-cv2.GaussianBlur(t,(0,0),s);r=cv2.matchTemplate(G,t,cv2.TM_CCOEFF_NORMED)
            m1=cv2.boxFilter(G,-1,(tw,th),anchor=(0,0))[:r.shape[0],:r.shape[1]];m2=cv2.boxFilter(G*G,-1,(tw,th),anchor=(0,0))[:r.shape[0],:r.shape[1]];r=np.where(m2-m1*m1>36,r,0);_,v,_,p=cv2.minMaxLoc(r)
            if v>best[0]:best=(v,(p[0]+tw/2)*dn,(p[1]+th/2)*dn,w)
        x,y,w=best[1:];x0,y0=int(max(0,x-w*.8)),int(max(0,y-w*.27));o.append((best[0],i,cv2.resize(I[y0:y0+int(w*.54),x0:x0+int(w*1.6)],(480,160))))
    return o
if __name__=='__main__':
    A,B=map(int,sys.argv[2:4]);P0=[(a,min(a+35,B)) for a in range(A,B,35)]
    with Pool(4) as P:R=sorted(sum(P.map(part,P0,chunksize=1),[]),key=lambda r:-r[0])
    print(len(R),[(i,round(v,2)) for v,i,_ in R[:16]]);a=[cv2.putText(c,f'{i} {v:.2f}',(4,22),0,.7,(0,0,255),2) for v,i,c in R[:20]]
    cv2.imwrite(S+'work/name.jpg',np.vstack([np.hstack(a[k:k+4]) for k in range(0,20,4)]))
