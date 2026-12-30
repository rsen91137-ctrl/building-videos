# small scenes and cards that are drawn, not filmed. Each one appears once: a joke told twice is no joke. cards.py out.jpg = a sheet of all of them
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from tm import *;import cv2,numpy as np,ov
from functools import lru_cache
W,H=1920,1080;sm,clamp=fx.smooth,fx.clamp;TX=V+'tex/';NN=cv2.INTER_NEAREST;PINK=(255,136,255)
tex=lru_cache(None)(lambda n:cv2.imread(TX+n+'.png',-1))
def pop(d,t0,dur=6,over=1.):return 0. if d<t0 else fx.back(clamp((d-t0+1)/dur),1.70158*over)
txt=lru_cache(64)(lambda t,s,c=(255,255,255):ov.text(t,s,c))
def spr(I,s,A,x,y,k,al=1.,deg=0.):return ov.put(I,A.astype('f4'),x,y,k,deg,al)
def big(a,k):return cv2.resize(a,None,fx=k,fy=k,interpolation=NN)
@lru_cache(4)
def head(w):
    """me: the face ; the friend: his hair, that is his front"""
    m=cv2.imread(S+f'../../toolkit/skin/{w}.png',-1).astype('f4');a=m[8:16,8:16,:3]
    if w=='me':q=m[8:16,40:48];a=a*(1-q[...,3:]/255)+q[...,:3]*q[...,3:]/255
    else:a=m[8:16,24:32,:3]
    a=np.dstack([a,np.full((8,8),255.)]);b=np.zeros((10,10,4));b[...,3]=255;b[...,:3]=(28,24,22) if w=='me' else (60,60,20);b[1:9,1:9]=a;return big(b.astype('f4'),6)
# --- the way to the mountain, on the game's own map. He follows.
def noise(n,c,seed):
    g=np.random.default_rng(seed).random((c+3,c+3)).astype('f4');return cv2.resize(g,None,fx=n/c,fy=n/c,interpolation=cv2.INTER_CUBIC)[:n,:n]
@lru_cache(1)
def land():
    n=128;h=.6*noise(n,5,3)+.28*noise(n,12,4)+.12*noise(n,30,5);Y,X=np.mgrid[0:n,0:n].astype('f4')
    hill=np.exp(-(((X-27)/25)**2+((Y-74)/27)**2));h=h*.55+.75*hill;riv=np.abs(Y-(30+16*np.sin(X/19)+.25*X))+5*noise(n,16,8);lake=np.hypot((X-104)/1.5,(Y-14))+6*noise(n,14,9)
    C=np.empty((n,n,3),'f4');C[:]=(56,178,127)[::1];wood=noise(n,14,11)>.62;C[wood]=(0,124,0);C[(h>.62)]=(112,112,112);C[(h>.50)&(h<=.62)]=(77,109,151);wa=(riv<6.5)|(lake<17);sand=((riv<9)|(lake<20))&~wa;C[sand]=(163,233,247);C[wa]=(255,64,64)
    d=np.pad(h,1,'edge');d=d[1:-1,1:-1]-d[:-2,1:-1]+.012*(np.random.default_rng(2).random((n,n))-.5);s=np.where(d>.006,1.,np.where(d<-.006,.71,.86));s=np.where(wa,.80+.1*((X+Y)%2<1),s);return np.clip(C*s[...,None],0,255).astype('u1')
WAY=np.array([(97,70),(90,78),(80,73),(72,80),(63,90),(52,86),(45,78),(37,80),(31,72)],'f4')
@lru_cache(1)
def way():
    t=np.linspace(0,1,600);n=len(WAY)-1;P=np.pad(WAY,((1,1),(0,0)),'edge');o=[]
    for x in t*n:
        i=min(int(x),n-1);u=x-i;a,b,c,d=P[i:i+4];o.append(.5*(2*b+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(3*b-a-3*c+d)*u**3))
    o=np.array(o);s=np.concatenate([[0],np.cumsum(np.hypot(*np.diff(o,axis=0).T))]);return o,s/s[-1]
def along(u):
    o,s=way();return np.array([np.interp(u,s,o[:,k]) for k in(0,1)])
def map_(d,back):
    I=(cv2.GaussianBlur(cv2.resize(back,(480,270),interpolation=cv2.INTER_AREA),(0,0),7)*.45).astype('u1');I=cv2.resize(I,(W,H),interpolation=cv2.INTER_CUBIC);k=7;pb=cv2.resize(tex('map_background'),(142*k,142*k),interpolation=NN);m=pb.copy();e=7*k;m[e:e+128*k,e:e+128*k,:3]=big(land(),k);m[e:e+128*k,e:e+128*k,3]=255
    def xy(p):return int(e+(p[0]+.5)*k),int(e+(p[1]+.5)*k)
    me=clamp((d-6)/74);u=me*me*(3-2*me)*.35+me*.65;o,s=way()
    for q in np.arange(0,u,.030):                                                        # dotted, one dab per few steps
        x,y=xy(along(q));r=9;m[y-r:y+r,x-r:x+r,:3]=(255,255,255);m[y-r+3:y+r-3,x-r+3:x+r-3,:3]=(40,40,214)
    v=np.zeros((*m.shape[:2],4),'f4');v[...,:3]=m[...,:3];v[...,3]=m[...,3]
    vi=big(tex('plains_village'),5).astype('f4');J=ov.put(np.zeros((H,W,3),'u1'),v*0,0,0,.02);z=.94+.06*pop(d,0,7,.6);cx,cy=W/2,H/2-8;I=spr(I,0,v,cx,cy,z)
    at_=lambda p:(cx+(xy(p)[0]-m.shape[1]/2)*z,cy+(xy(p)[1]-m.shape[0]/2)*z)
    x,y=at_((100,70));I=spr(I,0,vi,x+18,y-30,1.6)
    a=txt('mountain',3);x,y=at_((26,58));I=ov.put(I,a,x,y,1);a=txt('village',3);x,y=at_((103,80));I=ov.put(I,a,x,y,1)
    f=clamp((d-42)/62);f=f*.80 if f*.80<u-.10 else max(0,u-.10)                             # the friend, right behind
    if d>=42:x,y=at_(along(f));I=ov.put(I,head('friend'),x,y-6*abs(np.sin(d*.55))*(f<u-.101),pop(d,42,6)*.95)
    x,y=at_(along(u));return ov.put(I,head('me'),x,y-7*abs(np.sin(d*.6))*(me<1),1.)
# --- so dark that only eyes are left
def eyes(d):
    I=np.full((H,W,3),(9,7,7),'u1');q=34
    def lid(d,t,n=5):return min(1,abs(d-t)/n*1.0) if abs(d-t)<n else 1
    o=clamp((d-2)/4)*min(lid(d,24),lid(d,68,4),lid(d,132,3));wide=1+.28*sm((d-84)/4)
    lx,ly=(0,0) if d<14 else (-1,0) if d<30 else (1,0) if d<46 else (1,1) if d<72 else (1,0);k=clamp(((d-(14 if d<30 else 30 if d<46 else 46 if d<72 else 72))+1)/3)
    px={14:0}.get(0,0);last=(0,0) if d<30 else (-1,0) if d<46 else (1,0) if d<72 else (1,1);dx,dy=(last[0]*(1-k)+lx*k),(last[1]*(1-k)+ly*k)
    for c in(700,846):
        w,h=int(104*wide),int(104*wide*o);
        if h>4:
            cv2.rectangle(I,(c-w//2,470-h//2),(c+w//2,470+h//2),(236,240,242),-1);r=23;x,y=c+int(dx*(w/2-r-4)),470+int(dy*(h/2-r-4));
            if h>2*r:cv2.rectangle(I,(x-r,y-r),(x+r,y+r),(12,10,10),-1)
            else:cv2.rectangle(I,(x-r,470-h//2),(x+r,470+h//2),(12,10,10),-1)
    s=clamp((d-74)/5)*min(lid(d,90,4),lid(d,132,3))                                        # somebody else is here: eight of them, red
    for x,y,w,h in((1200,452,54,54),(1282,452,54,54),(1138,470,30,30),(1344,470,30,30),(1166,412,24,24),(1316,412,24,24),(1212,398,22,22),(1270,398,22,22)):
        g=int(h*s)
        if g>2:cv2.rectangle(I,(x-w//2,y-g//2),(x+w//2,y+g//2),(34,26,200),-1);cv2.rectangle(I,(x-w//2,y-g//2),(x-w//2+w//3,y-g//2+g//3),(110,110,255),-1)
    return I
# --- "Loading terrain", nearly
@lru_cache(1)
def dirt():
    t=cv2.resize(tex('dirt')[...,:3],(128,128),interpolation=NN);return (np.tile(t,(9,15,1))[:H,:W]*.26).astype('u1')
def load(d):
    I=dirt().copy();p=np.interp(d,[2,16,20,32,36,40,62,66],[0,.34,.36,.71,.73,.98,.99,1.]);I=ov.put(I,txt('Digging terrain',5),W/2,430,1)
    s='Removing stone' if d<20 else 'Removing more stone' if d<38 else 'Almost done' if d<54 else 'Still almost done';I=ov.put(I,txt(s,3,(186,190,196)),W/2,508,1)
    x0,x1,y0=660,1260,560;cv2.rectangle(I,(x0-4,y0-4),(x1+4,y0+16),(0,0,0),-1);cv2.rectangle(I,(x0,y0),(x1,y0+12),(110,110,110),-1);cv2.rectangle(I,(x0,y0),(int(x0+(x1-x0)*p),y0+12),(96,236,104),-1);return I
# --- ten minutes later: the game's clock runs from noon into the night, the sky with it
def late(d):
    u=sm((d-8)/40);t=cv2.resize(np.array([[(238,178,112)],[(255,214,160)]],'f4'),(1,H))*(1-u)+cv2.resize(np.array([[(46,22,14)],[(70,38,26)]],'f4'),(1,H))*u;du=np.exp(-((u-.55)/.2)**2);g=np.linspace(0,1,H)[:,None,None]**2;t=t[:,:,:] if t.ndim==3 else t[...,None]
    t=t.reshape(H,1,3);t=t*(1-.75*du*g)+np.array((70,120,235),'f4')*.75*du*g;I=np.repeat(t,W,1);rg=np.random.default_rng(4)
    for k in range(90):
        x,y,z=int(rg.integers(0,W//6))*6,int(rg.integers(0,H*3//4//6))*6,rg.uniform(.4,1);I[y:y+6,x:x+6]+=(np.array((255,250,245))-I[y:y+6,x:x+6])*clamp((u-.6)/.35)*z
    I=np.clip(I,0,255).astype('u1');c=tex(f'clock_{int(round(32*u*1.0))%64:02d}');q=big(c,26).astype('f4');I=ov.put(I,q,W/2,400,.90+.10*pop(d,0,7,.8))
    p=pop(d,6,6,1.);a=txt('10 MINUTES LATER',8,(255,226,120));return ov.put(I,a,W/2,790,p) if p>0 else I
# --- the photo he sends
@lru_cache(1)
def picture_():
    I=fx.grade(cv2.imread(S+'shots/bath.png'),1.75,1.12,1.10);I=cv2.resize(I,(1040,585),interpolation=cv2.INTER_AREA);I=cv2.copyMakeBorder(I,16,16,16,16,cv2.BORDER_CONSTANT,value=(240,244,246));return np.dstack([I,np.full(I.shape[:2],255,'u1')]).astype('f4')
def photo(I,d):
    k=sm(d/6);I=cv2.addWeighted(I,1-.55*k,cv2.GaussianBlur(cv2.resize(cv2.resize(I,(480,270),interpolation=cv2.INTER_AREA),(W,H)),(0,0),9),.55*k-.35*k if k<1 else .20,0)
    u=clamp((d-3)/7);e=1-(1-u)**3
    if u<=0:return I
    P=picture_();sh=np.zeros_like(P);sh[...,3]=150;y=440+(1-e)*760;I=ov.put(I,sh,W/2+12,y+16,1,-3.2);return ov.put(I,P,W/2,y,1,-3.2)
# --- the game's own pop-up
def toast(I,d,n=100):
    """slides in from above, left of the map"""
    if not 0<=d<n:return I
    e=sm(d/9)*(1-sm((d-n+10)/9));t=big(tex('advancement'),3).astype('f4');w,h=480,96;x,y=1330,16+h/2-(1-e)*(h+30);I=ov.put(I,t,x,y,1)
    for s,yy,c in(('Challenge Complete!',-16,PINK),('How Did We Get Here?',14,(255,255,255))):
        b=np.repeat(np.repeat(ov.bits(s),3,0),3,1);a=np.zeros((*b.shape,4),'f4');a[b]=(*c[::-1],255);a=np.pad(a,((0,0),(0,480-a.shape[1]%480),(0,0)))[:,:480] if a.shape[1]<480 else a;I=ov.put(I,a,x-w/2+90+a.shape[1]/2,y+yy,1)
    return ov.put(I,big(tex('saddle'),3).astype('f4'),x-w/2+48,y,1)
# --- the game writes down what is heard
def heard(I,s,x=W/2,y=968,al=1.):
    b=np.repeat(np.repeat(ov.bits(s),4,0),4,1);w,h=b.shape[1]+28,b.shape[0]+22;x0,y0=int(x-w/2),int(y-h/2);I=I.copy();r=I[y0:y0+h,x0:x0+w].astype('f4');r*=1-.72*al;m=np.pad(b,((11,h-11-b.shape[0]),(14,w-14-b.shape[1])));r[m]=r[m]*(1-al)+255*al;I[y0:y0+h,x0:x0+w]=r;return I
def flipped(I,d):
    """the whole photo turned over like a card: now the horse is the right way up"""
    u=sm(d/8);k=np.cos(np.pi*u)
    if u<=0:return I
    if u>=1:return I[::-1].copy()
    A=I if k>0 else I[::-1];h=max(2,int(H*abs(k)));o=np.zeros_like(I);o[:]=(14,12,12);y=(H-h)//2;o[y:y+h]=cv2.resize(A,(W,h),interpolation=cv2.INTER_AREA)*(.55+.45*abs(k));return o
def badge(I,d,n=132):
    if not 0<=d<n:return I
    al=min(1,(d+1)/8,(n-d)/8);a=txt('WILD CAVES',4,(236,240,226));I=ov.put(I,a,24+a.shape[1]/2,50,1,0,al);a=txt('Episode 1: The Hunt',2,(196,204,190));return ov.put(I,a,26+a.shape[1]/2,88,1,0,al)
if __name__=='__main__':
    B=cv2.resize(cv2.imread(S+'shots/q_O3_40.png'),(W,H));L=[map_(d,B) for d in(4,40,70,110)]+[eyes(d) for d in(10,50,80,120)]+[load(d) for d in(10,30,45,70)]+[late(d) for d in(3,24,36,60)]+([photo(B,d) for d in(4,7,20)] if os.path.exists(S+'shots/bath.png') else [B]*3)+[heard(badge(toast(B,30),30),'Villager mumbles')]+[flipped(B,d) for d in(1,3,5,9)]
    cv2.imwrite(sys.argv[1],np.vstack([np.hstack([cv2.resize(x,(640,360),interpolation=cv2.INTER_AREA) for x in L[k:k+4]]) for k in range(0,len(L),4)]))
