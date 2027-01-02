# the lines, beside whoever speaks + the card on the golem + the list, top left
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from comp import *;import subs as SB;from script import DUB
spr,glyph=SB.spr,SB.glyph;WHITE=(250,250,250);GAP=0
WT={'Table. Table. Table.':[A('dig3')+v for v in(.2,.75,1.3)],'Bed. Fire. Meat.':[A(n)+.05 for n in('lookB','lookF','lookM')]}      # on the action
def parse(m):
    t='';k=[];b=0
    for c in m:
        if c=='[':b=1;continue
        if c==']':b=0;continue
        t+=c;k.append(b)
    return t,k
def units(t):
    """index of the word every letter belongs to"""
    o=[];u=0
    for c in t:
        u+=c==' ';o.append(u)
    return o
def adv(c,s):return (glyph(c).shape[1]+3*(c==' '))*s
def wrap(t,s,W0):
    """-> rows of (first, last) letter index"""
    tot=sum(adv(c,s) for c in t)
    if tot<=W0:return [(0,len(t))]
    best=None
    cuts=[j for j,c in enumerate(t) if c==' ']
    for j in cuts:
        a=sum(adv(c,s) for c in t[:j]);b=sum(adv(c,s) for c in t[j+1:]);m=max(a,b)+(0 if t[j-1:j] in '.,?!' else 60)
        if b>0 and (best is None or m<best[0]):best=(m,j)
    if best is None:return [(0,len(t))]
    j=best[1];return [(0,j),(j+1,len(t))]
YC,XL,XR=900,204,1690                                                                   # one small line, as big as the game's own chat, beside the head of whoever speaks, above hearts and chat ; nothing behind it
def layout(L):
    w,a,b,m,_=L;yell=m[0]=='*';m=m.lstrip('*');t,k=parse(m);mid=w=='na' or w[0] in ALONE.get(ME[seg(T_(a))][0],'');s=3 if yell or mid else 2;LH=17*s      # whoever is in the picture has no head in the corner: the line stands in the middle
    if yell and mid:s=6;LH=17*s
    R=wrap(t,s,1500 if mid else 1010);ws=[sum(adv(c,s) for c in t[p:q]) for p,q in R];bw=max(ws);bh=LH*len(R);x0=W/2-bw/2 if mid else XL if w=='me' else XR-bw;y0=(128 if w=='na' else 930)+LH/2-bh if mid else YC+LH/2-bh;o=[]
    for r,((p,q),lw) in enumerate(zip(R,ws)):
        x=x0+(bw-lw)/2 if mid else x0 if w=='me' else x0+bw-lw
        for j in range(p,q):
            c=t[j];d=adv(c,s);o.append((c,x+d/2,y0+LH*(r+.5),k[j],j));x+=d
    return dict(t=t,o=o,s=s,box=(x0,y0,bw,bh),yell=yell)
LAY=[layout(L) for L in LINES]
def times(L,D):
    """second at which every letter pops in: with its word"""
    w,a,b,m,_=L;t=D['t'];u=units(t);n=max(u)+1
    if t in WT:return [WT[t][min(q,len(WT[t])-1)] for q in u]
    if n==1:return [a]*len(t)
    ln=[0]*n
    for c,q in zip(t,u):ln[q]+=1.6 if c==',' else 2.2 if c in '.?!—' else 1 if c!=' ' else .4
    c=np.cumsum([0]+ln[:-1])/sum(ln);return [a+c[q]*(b-a)*(.92 if DUB else .72) for q in u]
TMS=[times(L,D) for L,D in zip(LINES,LAY)]
def caption(I,i):
    I=I.copy()
    for L,D,TT in zip(LINES,LAY,TMS):
        w,a,b,_,_=L;A,B=T_(a),T_(b)
        nxt=[T_(q[1]) for q in LINES if q[1]>a];E=min(B+7,(nxt[0]-3) if nxt else 10**9)
        if not A-1<=i<E+4:continue
        col=(AMB if w=='me' else TEAL if w=='fr' else (232,226,196)) if not D['yell'] else (255,196,60);s=D['s'];al=1-clamp((i-E)/4);u=units(D['t'])
        for c,x,y,k,j in D['o']:
            t=T_(TT[j])
            if c==' ' or i<t:continue
            p=pop(i,t,5,1.9 if D['yell'] else 1.);cx=[v[1] for v in D['o'] if u[v[4]]==u[j] and v[0]!=' '];mx=(cx[0]+cx[-1])/2                      # word by word, then it stands still
            I=ov.put(I,spr(c,s,col if k or D['yell'] else WHITE,False),mx+(x-mx)*p,y+(1-min(1,p))*9,p,0,al)
    return I
# --- the golem's card: during the freeze
def bossc(I,i):
    a,b=T_(A('boss')),T_(Z('boss'))
    if not a<=i<b:return I
    I=I.copy();x=1372;al=1-clamp((i-(b-4))/4)
    for t,y,s,c,k in(('IRON GOLEM',300,6,(238,232,222),2),('Village guard. Age: unknown.',438,3,(200,205,212),14),('Has done nothing wrong.',478,3,AMB,34)):
        q=pop(i,a+k,7,.9)
        if q>0:I=ov.put(I,flat(t,s,c),x,y,q,0,al)
    k=pop(i,a+9,6,.3)
    if k>0:                                                                             # health, filling up like a boss bar
        w=360;x0,y0=x-w//2,344;n=20;f=sm((i-a-10)/14);r=I[y0-4:y0+24,x0-4:x0+w+4].astype('f4')
        I[y0-4:y0+24,x0-4:x0+w+4]=np.clip(r*(1-.7*al)+np.array((18,14,12),'f4')*.7*al,0,255)
        for j in range(n):
            if j<f*n:
                p=x0+j*w//n+1;q=x0+(j+1)*w//n-1;r=I[y0:y0+20,p:q].astype('f4');c=np.array((52,46,214),'f4')*np.where(np.arange(20)<7,1.22,np.where(np.arange(20)>15,.7,1.))[:,None,None];I[y0:y0+20,p:q]=np.clip(r*(1-al)+c*al,0,255)
        I=ov.put(I,flat('100 HP',3,(255,255,255)),x,y0+48,1,0,al*clamp((i-a-14)/6))
    return I
# --- the list: slides in, gets its tick, slides out
def todo(I,i):
    for k,(t,small) in enumerate(DONE):
        a=T_(t);d=i-a
        if not -2<=d<74:continue
        if not (T_(A('spear'))<=i<T_(Z('dead')) or T_(A('splat'))<=i<T_(Z('splat'))):
            e=fx.back(clamp((d+3)/9),1.2)*(1-sm((d-64)/9));w,h=324,84;x0=int(24-(1-e)*(w+40));y0=24;x1=x0+w
            if x1<8:continue
            I=I.copy();p,q=max(0,x0),max(1,x1);r=I[y0:y0+h,p:q].astype('f4');m=np.zeros((h,w),'f4');m[4:-4,:]=1;m[:,4:-4]=1;b=np.zeros((h,w),'f4');b[4:-4,4:-4]=1;m,b=m[:,p-x0:],b[:,p-x0:]
            r=r*(1-.82*m[...,None])+np.array((30,24,22),'f4')*.82*m[...,None];g=(m-b)[...,None];r=r*(1-g)+np.array((210,214,222),'f4')*g;I[y0:y0+h,p:q]=np.clip(r,0,255)
            z=pop(i,a+12,7,1.8);bx=x0+40;c=(92,214,84)
            r0=np.zeros((h,w),'u1');cv2.rectangle(r0,(22,24),(58,60),1,3);r0=r0[:,p-x0:]>0;v=I[y0:y0+h,p:q];v[r0]=(200,205,214)
            a_=flat(LIST[k],4,(255,255,255) if z<.5 else c);I=ov.put(I,a_,x0+74+a_.shape[1]/2,y0+28,1);a_=flat(small,2,(190,196,206));I=ov.put(I,a_,x0+76+a_.shape[1]/2,y0+61,1,0,clamp((d-14)/6))
            I=ov.put(I,flat(f'{k+1}/{len(LIST)}',2,(150,156,168)),x1-32,y0+24,1)
            if z>0:
                T=np.zeros((90,110,4),'f4');P=np.array([(12,46),(40,72),(96,14)],'i4');cv2.polylines(T,[P],False,(20,15,12,255),24);cv2.polylines(T,[P],False,(*c[::-1],255),13);I=ov.put(I,T,bx+4,y0+38,z*.62)
    return I
def finish(i):return caption(todo(bossc(frame(i),i),i),i)
if __name__=='__main__':                                                                  # caps.py out.jpg f1 f2 a:b:step ...
    cv2.setNumThreads(1);L=[]
    for a in sys.argv[2:]:q=list(map(int,a.split(':')));L+=list(range(*q)) if len(q)>1 else q
    a=[cv2.putText(cv2.resize(finish(i),(800,450),interpolation=cv2.INTER_AREA),f'{i} {ME[seg(i)][0] if i<T_(ME[-1][2]) else "hero"}',(330,20),0,.55,(0,0,255),2) for i in L]
    while len(a)%3:a.append(a[0]*0)
    cv2.imwrite(sys.argv[1],np.vstack([np.hstack(a[k:k+3]) for k in range(0,len(a),3)]))
