# track.py : where the friend's name tag stands in every frame of clips `again`..`ride` (it gets covered by "FRIEND"). Starts from data/tag.json, fills the gaps.
# the tag's own text stays out of the repository: commentary/data/word.txt
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from src import *;import json,ov;from multiprocessing import Pool
WORD=open(S+'commentary/data/word.txt').read().strip();T=np.pad(ov.bits(WORD).astype('f4'),1);TH,TW=T.shape
KS={int(k):v[1:] for k,v in json.load(open(V+'data/tag.json')).items() if v[0]>=.46}
def hp(g,w):k=max(3,int(w*.10)|1);return g-cv2.GaussianBlur(g,(0,0),k/2)
def one(f):
    g=cv2.cvtColor(RAW.get(f),cv2.COLOR_BGR2GRAY).astype('f4');ks=sorted(KS);a=max([k for k in ks if k<=f],default=ks[0]);b=min([k for k in ks if k>=f],default=ks[-1]);u=0 if a==b else (f-a)/(b-a)
    x,y,w=[KS[a][j]*(1-u)+KS[b][j]*u for j in range(3)];d=min(abs(f-a),abs(f-b));R=30+w*.2+min(d,8)*40;best=(0,)
    for sc in np.geomspace(.75,1.32,13):
        W_=w*sc;q=W_/TW;dn=max(1,q/2.2);tw,th=int(round(W_/dn)),int(round(TH*q/dn))
        if tw<30:continue
        pad=int(W_*.75);x0,x1,y0,y1=int(x-R-pad),int(x+R+pad),int(y-R-TH*q),int(y+R+TH*q)
        G=cv2.copyMakeBorder(g,500,500,900,900,cv2.BORDER_REPLICATE)[max(0,y0+500):y1+500,max(0,x0+900):x1+900]
        if min(G.shape)<8:continue
        G=cv2.resize(G,None,fx=1/dn,fy=1/dn,interpolation=cv2.INTER_AREA);G=np.clip(hp(G,tw),-60,60);t=cv2.resize(T,(tw,th),interpolation=cv2.INTER_AREA);t=t-cv2.GaussianBlur(t,(0,0),max(1.,tw*.05))
        if G.shape[0]<=th or G.shape[1]<=tw:continue
        r=cv2.matchTemplate(G.astype('f4'),t.astype('f4'),cv2.TM_CCOEFF_NORMED);_,v,_,p=cv2.minMaxLoc(r)
        if v>best[0]:best=(v,(p[0]+tw/2)*dn+max(0,x0+900)-900,(p[1]+th/2)*dn+max(0,y0+500)-500,W_)
    return f,best
def part(L):cv2.setNumThreads(1);return [one(f) for f in L]
if __name__=='__main__':
    a0,a1=map(int,sys.argv[1:3]);F=[f for f in range(a0,a1) if f not in KS]
    with Pool(3) as P:R=sum(P.map(part,[F[k:k+20] for k in range(0,len(F),20)],chunksize=1),[])
    d=json.load(open(V+'data/tag.json'));n=0
    for f,b in R:
        if b[0]>=.46:d[str(f)]=[float(q) for q in b];n+=1
    json.dump(d,open(V+'data/tag.json','w'));print(len(F),'looked at, found',n);print(' '.join(f'{f}:{b[0]:.2f}' for f,b in R))
