# the lines, beside whoever speaks; one language per film
import sys,os;sys.path.insert(0,__import__('os').path.abspath(__file__+'/../../commentary'))
os.environ.setdefault('LANG_','en')
from comp import *;import subs as SB
LANG=os.environ['LANG_'];ZH=LANG=='zh'
spr,glyph=SB.spr,SB.glyph;WHITE=(250,250,250);GAP=0
WT={'Bed. Fire. Meat.':(85.7,86.3,86.9),'床，火，肉。':(85.7,86.3,86.9),'Dig, dig, dig.':(45.2,45.7,46.2),'挖，挖，挖。':(45.2,45.7,46.2),'Table, table, table.':(46.75,47.3,47.85),'桌子，桌子，桌子。':(46.75,47.3,47.85)}
def parse(m):
    t='';k=[];b=0
    for c in m:
        if c=='[':b=1;continue
        if c==']':b=0;continue
        t+=c;k.append(b)
    return t,k
def units(t):
    """index of the word (English) or piece of speech (Chinese) every letter belongs to"""
    o=[];u=0
    for j,c in enumerate(t):
        if ZH:
            o.append(u);u+=1
        else:
            if c==' ':u+=1
            o.append(u)
    return o
def adv(c,s):return glyph(c).shape[1]*s
def wrap(t,s,W0):
    """-> rows of (first, last) letter index"""
    tot=sum(adv(c,s) for c in t)
    if tot<=W0:return [(0,len(t))]
    best=None
    cuts=[j for j,c in enumerate(t) if (c==' ' if not ZH else c in '，。？！…')]
    for j in cuts:
        a=sum(adv(c,s) for c in t[:j]);b=sum(adv(c,s) for c in t[j+1:]);m=max(a,b)+(0 if t[j-1:j] in '.,?!' and not ZH else 60)
        if b>0 and (best is None or m<best[0]):best=(m,j)
    if best is None:return [(0,len(t))]
    j=best[1];return [(0,j),(j+1,len(t))] if not ZH else [(0,j+1),(j+1,len(t))]
def layout(L):
    w,a,b,e,z=L;m=z if ZH else e;yell=m[0]=='*';m=m.lstrip('*');t,k=parse(m);s=(6 if ZH else 12) if yell else (4 if ZH else 7);LH=(17.5 if ZH else 10.6)*s
    R=wrap(t,s,1080 if yell else 860);ws=[sum(adv(c,s) for c in t[p:q]) for p,q in R];bw=max(ws)
    if bw>1220:s-=1;return layout_(t,k,s,w,yell,R,LH)
    return layout_(t,k,s,w,yell,R,LH)
def layout_(t,k,s,w,yell,R,LH):
    ws=[sum(adv(c,s) for c in t[p:q]) for p,q in R];bw=max(ws);bh=LH*len(R);x0=352 if w=='me' else 1920-352-bw;yb=1012 if not yell else 985;y0=yb-bh;o=[]
    for r,((p,q),lw) in enumerate(zip(R,ws)):
        x=x0 if w=='me' else x0+bw-lw
        for j in range(p,q):
            c=t[j];d=adv(c,s);o.append((c,x+d/2,y0+LH*(r+.5),k[j],j));x+=d
    return dict(t=t,o=o,s=s,box=(x0,y0,bw,bh),yell=yell)
LAY=[layout(L) for L in LINES]
def times(L,D):
    w,a,b,e,z=L;m=(z if ZH else e).lstrip('*');t=D['t'];u=units(t);n=max(u)+1
    if m in WT and not ZH:return [WT[m][min(q,len(WT[m])-1)] for q in u]
    if m in WT:
        g=0;o=[]
        for c in t:
            o.append(WT[m][min(g,len(WT[m])-1)]);g+=c in '，'
        return o
    if n==1:return [a]*len(t)
    ln=[0]*n
    for c,q in zip(t,u):ln[q]+=1.6 if c in ',，' else 2.2 if c in '.。?？!！…—' else 1 if c!=' ' else .4
    c=np.cumsum([0]+ln[:-1])/sum(ln);return [a+c[q]*(b-a)*.72 for q in u]
TMS=[times(L,D) for L,D in zip(LINES,LAY)]
def plate(I,x0,y0,x1,y1,col,al,left):
    x0,y0,x1,y1=[int(v)//6*6 for v in (x0,y0,x1,y1)]
    if x1-x0<30:return I
    x0c,x1c=max(0,x0),min(W,x1);r=I[y0:y1,x0c:x1c].astype('f4');m=np.ones(r.shape[:2],'f4');m[:6,:6]=m[:6,-6:]=m[-6:,:6]=m[-6:,-6:]=0
    r=r*(1-.62*al*m[...,None])+np.array((24,17,14),'f4')*.62*al*m[...,None];e=(slice(6,-6),slice(0,6)) if left else (slice(6,-6),slice(-6,None));r[e]=r[e]*(1-al)+np.array(col[::-1],'f4')*al
    I[y0:y1,x0c:x1c]=np.clip(r,0,255);return I
def caption(I,i):
    I=I.copy()
    for L,D,TT in zip(LINES,LAY,TMS):
        w,a,b,_,_=L;A,B=T_(a),T_(b)
        nxt=[T_(q[1]) for q in LINES if q[1]>a];E=min(B+7,(nxt[0]-3) if nxt else 10**9)
        if not A-1<=i<E+4:continue
        left=w=='me';col=AMB if left else TEAL;s=D['s'];x0,y0,bw,bh=D['box'];q=pop(i,A-1,6,.6);ou=clamp((i-E)/4);al=clamp((i-A+2)/3)*(1-ou)
        if not D['yell']:
            pd=26;g=min(1.04,q)*(1-.25*ou);X0,X1=x0-pd,x0+bw+pd
            if left:X1=X0+(X1-X0)*g
            else:X0=X1-(X1-X0)*g
            I=plate(I,X0,y0-16,X1,y0+bh+14,col,al,left)
            for c,x,y,k,j in D['o']:
                t=T_(TT[j])
                if c==' ' or i<t:continue
                p=pop(i,t,5,1.2);cx=[v for v in D['o'] if units(D['t'])[v[4]]==units(D['t'])[j] and v[0]!=' '];mx=(cx[0][1]+cx[-1][1])/2
                I=ov.put(I,spr(c,s,col if k else WHITE,False),mx+(x-mx)*p,y+(1-min(1,p))*16,p,0,al)
        else:
            sh=1 if i<B else 0
            for c,x,y,k,j in D['o']:
                t=T_(TT[j])
                if c==' ' or i<t:continue
                p=pop(i,t,4,2.);dx,dy=5*np.sin(i*2.3+j*1.9)*sh,5*np.cos(i*2.9+j*2.7)*sh;mx=x0+bw/2;f=1+.05*np.sin(i*.9)
                I=ov.put(I,spr(c,s,(255,214,60) if (j+i//3)%7 else (255,120,60),False),mx+(x-mx)*f+dx,y+dy-j*0,p*f,4*np.sin(i*1.3+j),1-ou)
    return I
if __name__=='__main__':
    if sys.argv[1]=='-':
        K=[int(x) for x in sys.argv[2:]];a=[cv2.resize(caption(frame(i),i),(960,540),interpolation=cv2.INTER_AREA) for i in K]
        while len(a)%3:a.append(a[0]*0)
        cv2.imwrite(S+f'commentary/cap_{LANG}.jpg',np.vstack([np.hstack(a[k:k+3]) for k in range(0,len(a),3)]))
