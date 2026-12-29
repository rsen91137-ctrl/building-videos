import sys;sys.path.insert(0,__import__('os').path.abspath(__file__+'/../../commentary'))
from tm import *;import cv2,json,ov;from multiprocessing import Pool
WORD=open(S+'commentary/data/word.txt').read().strip()      # the tag's own text, kept out of the scripts
T=np.pad(ov.bits(WORD).astype('f4'),1);TH,TW=T.shape
K={564:(1227,83,486),570:(1180,15,560),576:(195,41,560),594:(963,448,190),600:(970,406,230),606:(1153,396,253),612:(1226,311,292),618:(1160,263,326),636:(1495,438,229),642:(1440,30,511),672:(1053,221,472),678:(1231,367,438),684:(1129,345,418),696:(1234,258,535),702:(1177,200,525),708:(1340,530,380),714:(1309,628,321),720:(1192,718,268),726:(1038,552,243),732:(971,275,243),738:(915,265,248),744:(804,173,263),750:(452,202,341)}
KS={sfr(i):v for i,v in K.items()}
def hp(g,w):
    k=max(3,int(w*.10)|1);return g-cv2.GaussianBlur(g,(0,0),k/2)
def job(f):
    cv2.setNumThreads(1);g=cv2.cvtColor(cv2.imread(S+f'commentary/src/{f:05d}.jpg'),cv2.COLOR_BGR2GRAY).astype('f4');ks=sorted(KS)
    a=max([k for k in ks if k<=f],default=ks[0]);b=min([k for k in ks if k>=f],default=ks[-1]);u=0 if a==b else (f-a)/(b-a)
    x,y,w=[KS[a][j]*(1-u)+KS[b][j]*u for j in range(3)];d=min(abs(f-a),abs(f-b));R=40+w*.25+d*45;best=(0,)
    for sc in np.geomspace(.72,1.35,15):
        W_=w*sc;q=W_/TW;dn=max(1,q/2.2);tw,th=int(round(W_/dn)),int(round(TH*q/dn))
        if tw<30:continue
        pad=int(W_*.75);x0,x1,y0,y1=int(x-R-pad),int(x+R+pad),int(y-R-TH*q),int(y+R+TH*q)
        G=cv2.copyMakeBorder(g,400,400,700,700,cv2.BORDER_REPLICATE)[max(0,y0+400):y1+400,max(0,x0+700):x1+700]
        G=cv2.resize(G,None,fx=1/dn,fy=1/dn,interpolation=cv2.INTER_AREA);G=np.clip(hp(G,tw),-60,60)
        t=cv2.resize(T,(tw,th),interpolation=cv2.INTER_AREA);t=t-cv2.GaussianBlur(t,(0,0),max(1.,tw*.05))
        if G.shape[0]<=th or G.shape[1]<=tw:continue
        r=cv2.matchTemplate(G.astype('f4'),t.astype('f4'),cv2.TM_CCOEFF_NORMED);_,v,_,p=cv2.minMaxLoc(r)
        if v>best[0]:best=(v,(p[0]+tw/2)*dn+max(0,x0+700)-700,(p[1]+th/2)*dn+max(0,y0+400)-400,W_)
    return f,best
if __name__=='__main__':
    F=sorted({sfr(i) for i in range(552,790)});F=[f for f in F if f>=1480 and f<1735]
    with Pool(3) as P:R=dict(P.map(job,F,chunksize=4))
    json.dump({k:[float(x) for x in v] for k,v in R.items()},open(S+'commentary/data/tag.json','w'))
    print(' '.join(f'{f}:{v[0]:.2f}' for f,v in sorted(R.items())))
