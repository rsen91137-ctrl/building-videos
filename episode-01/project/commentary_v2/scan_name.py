# where in the recording does the friend's name stand (it shines through walls)? scan_name.py out|in STEP -> scores + work/scan_name_*.jpg
# scan_name.py track FRAME X Y WIDTH -> follows one hit both ways, into data/tag.json (the name itself: commentary/data/word.txt)
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from src import *;import ov;from multiprocessing import Pool
WORD=open(S+'commentary/data/word.txt').read().strip();T=np.pad(ov.bits(WORD).astype('f4'),1);TH,TW=T.shape
def look(f,Ws=(48,58,70,85,104,128,158,200,260,340)):
    g0=cv2.cvtColor(RAW.get(f),cv2.COLOR_BGR2GRAY).astype('f4');best=(0,0,0,0)
    for w in Ws:
        dn=max(1,w/TW/1.4);g=cv2.resize(g0,None,fx=1/dn,fy=1/dn,interpolation=cv2.INTER_AREA) if dn>1 else g0;tw=int(w/dn);th=max(6,int(TH*w/TW/dn));s=max(1.,tw*.05)
        G=np.clip(g-cv2.GaussianBlur(g,(0,0),s),-60,60);t=cv2.resize(T,(tw,th),interpolation=cv2.INTER_AREA);t=t-cv2.GaussianBlur(t,(0,0),s);r=cv2.matchTemplate(G,t,cv2.TM_CCOEFF_NORMED)
        a,b=(cv2.boxFilter(q,-1,(tw,th),anchor=(0,0))[:r.shape[0],:r.shape[1]] for q in(G,G*G));r=np.where(b-a*a>4,r,0);_,v,_,p=cv2.minMaxLoc(r)
        if v>best[0]:best=(v,(p[0]+tw/2)*dn,(p[1]+th/2)*dn,w)
    return best
def part(F):
    cv2.setNumThreads(1);o=[]
    for f in F:
        b=look(f);x,y,w=b[1:];x0,y0=int(max(0,x-w*.8)),int(max(0,y-w*.27));o.append((b[0],f,b[1:],cv2.resize(RAW.get(f)[y0:y0+int(w*.54),x0:x0+int(w*1.6)],(480,160))))
    return o
BK={}
def back(f):
    if f not in BK:
        BK.clear()
        for k in range(max(0,f-24),f+1):BK[k]=RAW.get(k)
    return BK[f]
def follow(f0,x,y,w,step,lost=8):
    """from one sure place on, frame by frame: only looks where the camera's own way says the name must be now"""
    o={};miss=0;f=f0
    while 0<f<len(PTS)-1 and miss<lost:
        d=D_[f][:2] if step>0 else -D_[f+1][:2];x,y=x+d[0]*(f!=f0),y+d[1]*(f!=f0);r=int(26+.35*np.hypot(*d)+10*miss+w*.12);I=back(f) if step<0 else RAW.get(f);g0=cv2.cvtColor(I,cv2.COLOR_BGR2GRAY).astype('f4');P=int(w+r);g0=cv2.copyMakeBorder(g0,P,P,P,P,cv2.BORDER_REPLICATE);best=(0,)
        if not(-w/2<x<CW+w/2 and -20<y<CH+20):break
        X0,Y0=int(x-w*.6-r)+P,int(y-w*.1-r)+P;c=g0[max(0,Y0):Y0+int(w*.2+2*r)+2,max(0,X0):X0+int(1.2*w+2*r)+2];X0,Y0=max(0,X0),max(0,Y0)
        for q in(.86,.93,1.,1.07,1.15):
            tw=int(round(w*q));th=max(6,int(round(TH*tw/TW)));s=max(1.,tw*.05)
            if c.shape[0]<=th or c.shape[1]<=tw:continue
            G=np.clip(c-cv2.GaussianBlur(c,(0,0),s),-60,60);t=cv2.resize(T,(tw,th),interpolation=cv2.INTER_AREA);t=t-cv2.GaussianBlur(t,(0,0),s);m=cv2.matchTemplate(G,t,cv2.TM_CCOEFF_NORMED);_,v,_,p=cv2.minMaxLoc(m)
            if v>best[0]:best=(v,p[0]+X0-P+tw/2,p[1]+Y0-P+th/2,tw)
        if best[0]>=.42:x,y=best[1:3];w=max(44,.7*w+.3*best[3]);miss=0;o[f]=best
        else:miss+=1
        f+=step
    return o
if __name__=='__main__':
    if sys.argv[1]=='track':
        import json;f,x,y,w=map(int,sys.argv[2:6]);o={**follow(f,x,y,w,-1),**follow(f,x,y,w,1)};K=sorted(o);print(K[0],K[-1],len(K),' '.join(f'{k}:{o[k][0]:.2f}@{o[k][1]:.0f},{o[k][2]:.0f},{o[k][3]}' for k in K[::max(1,len(K)//30)]));d=json.load(open(V+'data/tag.json'))
        for f in range(K[0]-1,K[-1]+2):                                                 # between two finds: in between them. 2 = wipe out, no label (it shone through a wall or was far away)
            a=max([k for k in K if k<=f],default=K[0]);b=min([k for k in K if k>=f],default=K[-1]);u=0 if a==b else (f-a)/(b-a);d[str(f)]=[2.]+[o[a][j]*(1-u)+o[b][j]*u for j in(1,2,3)]
        json.dump(d,open(V+'data/tag.json','w'));sys.exit()
    OUT=('wood1','wood2','wood3','wood4','table','walk','boss','fight','back','back2','log','trav1','trav2','trav3','trav4','trav5','found','view','tree','tree2','door2','coal1','dusk','out','sheep','sheep2','vill','steal');SKIP=('spear','caught','dead','again','horse0','horse1','horse','splat');m,st=sys.argv[1],int(sys.argv[2]);F=[]
    for n,a,b,K in ME:
        if (n in OUT)==(m=='out') and n not in SKIP:F+=sorted({int(fpos(i)) for i in range(int(round(a*FPS)),int(round(b*FPS)),st)})
    with Pool(2) as P:R=sorted(sum(P.map(part,[F[k:k+24] for k in range(0,len(F),24)],chunksize=1),[]),key=lambda r:-r[0])
    print(len(R),[(f,round(v,2),[int(q) for q in b]) for v,f,b,_ in R[:30]]);a=[cv2.putText(c,f'{f} {v:.2f}',(4,22),0,.7,(0,0,255),2) for v,f,b,c in R[:40]]
    cv2.imwrite(S+f'work/scan_name_{m}.jpg',np.vstack([np.hstack(a[k:k+5]) for k in range(0,40,5)]))
