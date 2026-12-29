# is a player's name readable anywhere in the finished film?   check_name.py film.mp4 a:b:step a:b:step ...
# same search as ../commentary/check_name.py, on smaller pictures: every frame where the friend is around, every 3rd elsewhere is enough
import sys,os,cv2,numpy as np,importlib.util as iu;sys.path.insert(0,os.path.abspath(__file__+'/../../commentary'))
q=iu.spec_from_file_location('check_v1',sys.path[0]+'/check_name.py');C=iu.module_from_spec(q);q.loader.exec_module(C)
from multiprocessing import Pool
S,T,TH,TW=C.S,C.T,C.TH,C.TW
def one(g0,best=(0,)):
    pyr={}
    for w in(56,68,82,98,118,142,170,210,260,330,430,560):
        dn=max(1.,w/TW/1.12);g=g0 if dn==1 else cv2.resize(g0,None,fx=1/dn,fy=1/dn,interpolation=cv2.INTER_AREA);tw=int(w/dn);th=max(6,int(TH*w/TW/dn));s=max(1.,tw*.05)
        G=np.clip(g-cv2.GaussianBlur(g,(0,0),s),-60,60);t=cv2.resize(T,(tw,th),interpolation=cv2.INTER_AREA);t=t-cv2.GaussianBlur(t,(0,0),s);r=cv2.matchTemplate(G,t,cv2.TM_CCOEFF_NORMED)
        m1=cv2.boxFilter(G,-1,(tw,th),anchor=(0,0))[:r.shape[0],:r.shape[1]];m2=cv2.boxFilter(G*G,-1,(tw,th),anchor=(0,0))[:r.shape[0],:r.shape[1]];r=np.where(m2-m1*m1>36,r,0);_,v,_,p=cv2.minMaxLoc(r)
        if v>best[0]:best=(v,(p[0]+tw/2)*dn,(p[1]+th/2)*dn,w)
    return best
def part(a):
    cv2.setNumThreads(1);c=cv2.VideoCapture(sys.argv[1]);c.set(cv2.CAP_PROP_POS_FRAMES,a[0]);o=[]
    for i in range(a[0],a[1]):
        if (i-a[0])%a[2]:c.grab();continue
        ok,I=c.read()
        if not ok:break
        v,x,y,w=one(cv2.cvtColor(I,cv2.COLOR_BGR2GRAY).astype('f4'));x0,y0=int(max(0,x-w*.8)),int(max(0,y-w*.27));o.append((v,i,cv2.resize(I[y0:y0+int(w*.54),x0:x0+int(w*1.6)],(480,160))))
    return o
if __name__=='__main__':
    P0=[]
    for q in sys.argv[2:]:
        a,b,s=map(int,q.split(':'));P0+=[(k,min(k+36,b),s) for k in range(a,b,36)]
    with Pool(4) as P:R=sorted(sum(P.imap_unordered(part,P0),[]),key=lambda r:-r[0])
    print(len(R),[(i,round(v,2)) for v,i,_ in R[:24]]);a=[cv2.putText(c,f'{i} {v:.2f}',(4,22),0,.7,(0,0,255),2) for v,i,c in R[:28]]
    while len(a)%4:a.append(a[0]*0)
    cv2.imwrite(S+'work/name.jpg',np.vstack([np.hstack(a[k:k+4]) for k in range(0,len(a),4)]))
