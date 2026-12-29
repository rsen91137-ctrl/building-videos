# is the player's name anywhere in the picture? whole-frame search on the cleaned source pictures
import sys;sys.path.insert(0,__import__('os').path.abspath(__file__+'/../../commentary'))
from comp import *;from multiprocessing import Pool
WORD=open(S+'commentary/data/word.txt').read().strip();T=np.pad(ov.bits(WORD).astype('f4'),1);TH,TW=T.shape
def job(f):
    cv2.setNumThreads(1);I=raw(f)[:1220,:1935];g0=cv2.cvtColor(I,cv2.COLOR_BGR2GRAY).astype('f4');best=(0,)
    for w in(60,68,78,90,104,120,140,165,200,250,320,420):
        dn=max(1,w/TW/1.5);g=cv2.resize(g0,None,fx=1/dn,fy=1/dn,interpolation=cv2.INTER_AREA) if dn>1 else g0;tw=int(w/dn);th=max(6,int(TH*w/TW/dn));s=max(1.,tw*.05)
        G=np.clip(g-cv2.GaussianBlur(g,(0,0),s),-60,60);t=cv2.resize(T,(tw,th),interpolation=cv2.INTER_AREA);t=t-cv2.GaussianBlur(t,(0,0),s)
        r=cv2.matchTemplate(G,t,cv2.TM_CCOEFF_NORMED);m1=cv2.boxFilter(G,-1,(tw,th),anchor=(0,0),borderType=cv2.BORDER_REPLICATE)[:r.shape[0],:r.shape[1]];m2=cv2.boxFilter(G*G,-1,(tw,th),anchor=(0,0),borderType=cv2.BORDER_REPLICATE)[:r.shape[0],:r.shape[1]]
        r=np.where(m2-m1*m1>36,r,0);_,v,_,p=cv2.minMaxLoc(r)
        if v>best[0]:best=(v,(p[0]+tw/2)*dn,(p[1]+th/2)*dn,w)
    return f,best
if __name__=='__main__':
    A=[int(x) for x in sys.argv[2:]];F=sorted({sfr(i) for a,b in zip(A[::2],A[1::2]) for i in range(a,b)});F=[f for f in F if not(1156<=f<=1164 or 1938<=f<=1968)];R=[]
    with Pool(2) as P:
        for r in P.imap(job,F,chunksize=8):R.append(r)
    R.sort(key=lambda r:-r[1][0]);json.dump(R,open(S+'work/scan_'+sys.argv[1]+'.json','w'));print(len(R),[(f,round(b[0],2)) for f,b in R[:30]])
    a=[]
    for f,b in (R+R)[:40]:
        I=raw(f);w=b[3]*1.6;x0,y0=int(max(0,b[1]-w/2)),int(max(0,b[2]-w/6));c=I[y0:y0+int(w/3),x0:x0+int(w)];c=cv2.resize(c,(480,160),interpolation=cv2.INTER_CUBIC);a.append(cv2.putText(c,f'{f} {b[0]:.2f}',(4,22),0,.7,(0,0,255),2))
    cv2.imwrite(S+'commentary/scan_'+sys.argv[1]+'.jpg',np.vstack([np.hstack(a[k:k+4]) for k in range(0,40,4)]))
