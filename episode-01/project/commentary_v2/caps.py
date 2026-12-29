# the lines, beside whoever speaks + the card on the golem + the list, top left
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from comp import *;import subs as SB
spr,glyph=SB.spr,SB.glyph;WHITE=(250,250,250);GAP=0
WT={'Dig. Dig. Dig.':[A('dig1')+.3+.45*k for k in range(3)],'Table. Table. Table.':[A('dig2')+v for v in(.2,.75,1.3)],'Bed. Fire. Meat.':[A(n)+.05 for n in('lookB','lookF','lookM')]}      # on the action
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
def adv(c,s):return glyph(c).shape[1]*s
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
def layout(L):
    w,a,b,m,_=L;yell=m[0]=='*';m=m.lstrip('*');t,k=parse(m);s=12 if yell else 7;LH=(10.6 if yell else 13.8)*s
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
    """second at which every letter pops in: with its word"""
    w,a,b,m,_=L;t=D['t'];u=units(t);n=max(u)+1
    if t in WT:return [WT[t][min(q,len(WT[t])-1)] for q in u]
    if n==1:return [a]*len(t)
    ln=[0]*n
    for c,q in zip(t,u):ln[q]+=1.6 if c==',' else 2.2 if c in '.?!—' else 1 if c!=' ' else .4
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
# --- the golem's card: during the freeze
def bossc(I,i):
    a,b=T_(A('boss')),T_(Z('boss'))
    if not a<=i<b:return I
    I=I.copy();x=1470;al=1-clamp((i-(b-4))/4)
    for t,y,s,c,k in(('IRON GOLEM',250,11,(238,232,222),3),('Village guard. Age: unknown.',496,5,(200,205,212),24),('Has done nothing wrong.',566,5,AMB,34)):
        q=pop(i,a+k,7,.9)
        if q>0:I=ov.put(I,flat(t,s,c),x,y,q,0,al)
    k=pop(i,a+9,6,.3)
    if k>0:                                                                             # health, filling up like a boss bar
        w=640;x0,y0=x-w//2,336;n=20;f=sm((i-a-10)/14);r=I[y0-6:y0+46,x0-6:x0+w+6].astype('f4')
        I[y0-6:y0+46,x0-6:x0+w+6]=np.clip(r*(1-.7*al)+np.array((18,14,12),'f4')*.7*al,0,255)
        for j in range(n):
            if j<f*n:
                p=x0+j*w//n+2;q=x0+(j+1)*w//n-2;r=I[y0:y0+40,p:q].astype('f4');c=np.array((52,46,214),'f4')*np.where(np.arange(40)<14,1.22,np.where(np.arange(40)>30,.7,1.))[:,None,None];I[y0:y0+40,p:q]=np.clip(r*(1-al)+c*al,0,255)
        I=ov.put(I,flat('100 HP',5,(255,255,255)),x,y0+92,1,0,al*clamp((i-a-14)/6))
    return I
# --- the list: slides in, gets its tick, slides out
def todo(I,i):
    for k,(t,small) in enumerate(DONE):
        a=T_(t);d=i-a
        if not -2<=d<74:continue
        if not (T_(A('spear'))<=i<T_(Z('dead')) or T_(A('splat'))<=i<T_(Z('splat'))):
            e=fx.back(clamp((d+3)/9),1.2)*(1-sm((d-64)/9));w,h=520,132;x0=int(36-(1-e)*(w+60));y0=36;x1=x0+w
            if x1<8:continue
            I=I.copy();p,q=max(0,x0),max(1,x1);r=I[y0:y0+h,p:q].astype('f4');m=np.zeros((h,w),'f4');m[6:-6,:]=1;m[:,6:-6]=1;b=np.zeros((h,w),'f4');b[6:-6,6:-6]=1;m,b=m[:,p-x0:],b[:,p-x0:]
            r=r*(1-.82*m[...,None])+np.array((30,24,22),'f4')*.82*m[...,None];g=(m-b)[...,None];r=r*(1-g)+np.array((210,214,222),'f4')*g;I[y0:y0+h,p:q]=np.clip(r,0,255)
            z=pop(i,a+12,7,1.8);bx=x0+62;c=(92,214,84)
            r0=np.zeros((h,w),'u1');cv2.rectangle(r0,(34,36),(90,92),1,5);r0=r0[:,p-x0:]>0;v=I[y0:y0+h,p:q];v[r0]=(200,205,214)
            I=ov.put(I,flat(LIST[k],6,(255,255,255) if z<.5 else c),x0+122+3*len(LIST[k])*6.2,y0+42,1);I=ov.put(I,flat(small,4,(190,196,206)),x0+122+3*len(small)*4.1,y0+94,1,0,clamp((d-14)/6))
            I=ov.put(I,flat(f'{k+1}/{len(LIST)}',4,(150,156,168)),x1-58,y0+42,1)
            if z>0:
                T=np.zeros((90,110,4),'f4');P=np.array([(12,46),(40,72),(96,14)],'i4');cv2.polylines(T,[P],False,(20,15,12,255),24);cv2.polylines(T,[P],False,(*c[::-1],255),13);I=ov.put(I,T,bx+6,y0+58,z)
    return I
def finish(i):return caption(todo(bossc(frame(i),i),i),i)
if __name__=='__main__':                                                                  # caps.py out.jpg f1 f2 a:b:step ...
    cv2.setNumThreads(1);L=[]
    for a in sys.argv[2:]:q=list(map(int,a.split(':')));L+=list(range(*q)) if len(q)>1 else q
    a=[cv2.putText(cv2.resize(finish(i),(800,450),interpolation=cv2.INTER_AREA),f'{i} {ME[seg(i)][0] if i<T_(ME[-1][2]) else "hero"}',(330,20),0,.55,(0,0,255),2) for i in L]
    while len(a)%3:a.append(a[0]*0)
    cv2.imwrite(sys.argv[1],np.vstack([np.hstack(a[k:k+3]) for k in range(0,len(a),3)]))
