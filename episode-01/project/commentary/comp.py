# picture without captions: my recording (retimed, reframed), the friend's films, the moving line, the two people in the corners
import sys,os,json,subprocess;sys.path.insert(0,__import__('os').path.abspath(__file__+'/../../commentary'))
from tm import *;import cv2,ov;from functools import lru_cache
W,H=1920,1080;clamp,sm=fx.clamp,fx.smooth;T_=lambda t:int(round(t*FPS))
TAG={int(k):v for k,v in json.load(open(S+'commentary/data/tag.json')).items()};TEAL=(110,235,225);AMB=(255,178,84);RED=(255,62,50)
def pop(i,t0,dur=6,over=1.):return 0. if i<t0 else fx.back(clamp((i-t0+1)/dur),1.70158*over)
@lru_cache(64)
def flat(t,s,col):return ov.text(t,s,col)
def label(I,t,cx,cy,h,col=(255,255,255),box=.35,wide=0):
    """name tag like the game's: dark plate, plain letters, any height"""
    b=ov.bits(t).astype('f4');b=np.pad(b,1);k=h/10;w=int(round(b.shape[1]*k));hh=int(round(b.shape[0]*k));w0=max(w,int(wide))
    x0,y0=int(round(cx-w0/2)),int(round(cy-hh/2));P=np.zeros((hh,w0),'f4');P[:,(w0-w)//2:(w0-w)//2+w]=cv2.resize(b,(w,hh),interpolation=cv2.INTER_AREA if k<1 else cv2.INTER_LINEAR if k<3 else cv2.INTER_NEAREST)
    X0,Y0,X1,Y1=max(0,x0),max(0,y0),min(I.shape[1],x0+w0),min(I.shape[0],y0+hh)
    if X1<=X0 or Y1<=Y0:return I
    P=P[Y0-y0:Y1-y0,X0-x0:X1-x0,None];r=I[Y0:Y1,X0:X1].astype('f4')*(1-box);I[Y0:Y1,X0:X1]=np.clip(r*(1-P)+P*np.array(col[::-1],'f4'),0,255);return I
def untag(I,f):
    v=TAG.get(f)
    if not v:return I
    ok=v[0]>=.46 or 1530<=f<=1538 or 1603<=f<=1604
    if not ok:return I
    if v[0]<.46:                                              # between two sure frames
        a=max(k for k in TAG if k<f and TAG[k][0]>=.46);b=min(k for k in TAG if k>f and TAG[k][0]>=.46);u=(f-a)/(b-a);v=[0]+[TAG[a][j]*(1-u)+TAG[b][j]*u for j in (1,2,3)]
    _,x,y,w=v;h=w*.17;p=.10*w+6;x0,x1,y0,y1=int(x-w/2-p),int(x+w/2+p),int(y-h/2-p*.8),int(y+h/2+p*.8);x0,y0,x1,y1=max(0,x0),max(0,y0),min(I.shape[1],x1),min(I.shape[0],y1)
    if x1-x0<8 or y1-y0<4:return I
    r=I[y0:y1,x0:x1];g=cv2.cvtColor(r,cv2.COLOR_BGR2GRAY).astype('f4');m=(g-cv2.GaussianBlur(g,(0,0),max(2.,w*.035))>5).astype('u1')
    k=max(3,int(w*.018)|1);m=cv2.dilate(m,np.ones((k,k),'u1'));I=I.copy();q=min(1.,260/(x1-x0));rs=cv2.resize(r,None,fx=q,fy=q,interpolation=cv2.INTER_AREA);ms=cv2.resize(m,(rs.shape[1],rs.shape[0]),interpolation=cv2.INTER_NEAREST)
    fil=cv2.resize(cv2.inpaint(rs,ms,4,cv2.INPAINT_TELEA),(x1-x0,y1-y0),interpolation=cv2.INTER_LINEAR);M=cv2.GaussianBlur(m.astype('f4'),(0,0),1.2)[...,None];M=np.clip(M*1.6,0,1);I[y0:y1,x0:x1]=(r*(1-M)+fil*M).astype('u1')
    return label(I,'FRIEND',x,y,h*1.12,TEAL,.38,w*1.02)
DEAD=(1156,1938,1968)
def ui(I,msg,press=0):
    """the death screen again, in English, on the picture without the old letters"""
    I=I.copy();r=I[195:400,800:1500];g=cv2.cvtColor(r,cv2.COLOR_BGR2GRAY).astype('f4');m=(g-cv2.GaussianBlur(g,(0,0),14)>9).astype('u1');m=cv2.dilate(m,np.ones((9,9),'u1'));I[195:400,800:1500]=cv2.inpaint(r,m,5,cv2.INPAINT_TELEA)
    for k,(y,t) in enumerate(((620,'Respawn'),(706,'Title Screen'))):
        a,b=791,1512;I[y:y+70,a:b]=(66,64,62) if not(k==0 and press) else (120,110,96);cv2.rectangle(I,(a,y),(b-1,y+69),(0,0,0) if not(k==0 and press) else (255,255,255),4);cv2.line(I,(a+4,y+6),(b-6,y+6),(120,118,116) if not press or k else (190,180,160),4);cv2.line(I,(a+4,y+63),(b-6,y+63),(40,38,36),6);I=ov.put(I.astype('u1'),flat(t,5,(240,240,240)),1151/1.0052,(y+35)/1.0052)
    k=I.shape[1]/W;I=ov.put(I,flat('You Died!',12,(255,255,255)),1151/k,298/k);return ov.put(I,flat(msg,5,(255,255,255)),1151/k,396/k)
@lru_cache(6)
def raw(f):
    I=cv2.imread(S+f'commentary/src/{f:05d}.jpg');I=untag(I,f)
    if f==1164:                                                                         # the evidence: no red veil, no name in the air
        r=I[500:700,470:1600];g=cv2.cvtColor(r,cv2.COLOR_BGR2GRAY).astype('f4');m=(g-cv2.GaussianBlur(g,(0,0),30)>9).astype('u1');m[112:,310:1050]=0;m=cv2.dilate(m,np.ones((13,13),'u1'));m[116:,315:1046]=0
        I=I.copy();I[500:700,470:1600]=cv2.inpaint(r,m,7,cv2.INPAINT_TELEA);r=I.astype('f4');r[...,0]*=1.48;r[...,1]*=1.38;r[...,2]*=1.12;I=np.clip(r,0,255).astype('u1')
    if 1156<=f<=1200:I=ui(I,'Caveman was speared by Friend')
    return I
# --- camera on my picture: per clip (cx,cy,zoom) from -> to ; hits push in for a moment
CAM={'wood':((1010,700,1.04),(1060,690,1.10)),'golem':((1060,720,1.05),(1090,720,1.12)),'spear':((1100,630,1.16),(1152,612,1.24)),'caught':((1000,760,1.12),(850,840,1.34)),'again':((1050,720,1.04),(1080,720,1.10)),
'horse':((1000,700,1.03),(1050,690,1.06)),'horse2':((1060,690,1.03),(1060,690,1.05)),'ride':((1060,700,1.05),(1060,700,1.05)),'splat':((1152,612,1.24),(1152,612,1.26)),'walk1':((1000,700,1.05),)*2,'walk2':((1000,700,1.05),)*2,'walk3':((1000,700,1.05),)*2,'found':((1000,690,1.02),(1060,690,1.10)),
'plank':((1100,700,1.05),(1120,700,1.10)),'door':((1060,700,1.02),(1130,700,1.08)),'door2':((1130,660,1.05),(1130,660,1.10)),'door3':((1040,680,1.05),(1130,690,1.12)),'sheep':((1080,740,1.05),(1120,760,1.12)),'sheep2':((1080,720,1.05),(1080,720,1.10)),'out':((1050,700,1.03),(1050,700,1.03)),'look1':((1130,740,1.34),(1130,740,1.46)),'lookF':((1000,640,1.10),(1000,640,1.16)),'lookM':((1120,800,1.10),(1120,800,1.16)),'look2':((1040,690,1.0),(1080,700,1.06)),'bed':((1120,760,1.05),(1120,780,1.10))}
HIT=[(2.5,.05,1),(4.,.05,1),(5.5,.05,1),(7.25,.02,0),(7.5,.02,0),(7.75,.02,0)]+[(8.25+.25*k,.028,.5) for k in range(9)]+[(10.5,.10,3),(11.2,.10,0),(15.75,.03,.6),(16.,.03,.6),(16.75,.035,.7),(17.,.05,1.2),(27.,.0,1.5),(32.,.12,4),
(38.,.0,1.4),(38.5,.03,.5)]+[(45+.25*k,.020,.35) for k in range(1,16)]+[(49+.125*k,.014,.3) for k in range(1,28)]+[(55.,.05,.8),(58.35,.04,.6),(59.5,.06,1.2),(60.75,.05,.8),(62.0,.05,.8),(62.5,.07,1.),(72.25,.05,1.),(72.5,.03,.6),(73.,.06,1.4),(74.,.04,.8),(74.25,.05,1.),(85.,.06,1.)]
def hits(i):
    z=sh=0
    for t,a,b in HIT:
        d=i-T_(t)
        if 0<=d<14:z+=a*np.exp(-d/3.6);sh+=b*np.exp(-d/3.4)
    if T_(27)<=i<T_(32):sh+=.55*(1-abs((i-T_(27))/150-.2))
    return z,min(sh,4)
GR={'day':(1.04,1.06,1.10),'cave':(1.42,1.05,1.12),'home':(1.22,1.05,1.12),'night':(1.75,1.08,1.16)}
def look(n):return GR['night'] if n in('out','sheep','sheep2') else GR['cave'] if n in('fire','dig1','dig2','dig3','wall','door','door2','door3','mouth','home') else GR['home'] if n in('dig4','room','plank','kit1','kit2','kit3','cook','ready','eat','bed','look1','lookF','lookM','look2') else GR['day']
def splitx(i):return -60+share(i)*2040
def mine(i,X):
    k=seg(i);n,a,b,_=ME[k];u=clamp((i/FPS-a)/(b-a));p,q=CAM.get(n,((1152,700,1.),(1152,700,1.05)));e=u if n not in('caught','splat','spear') else 1-(1-u)**3
    cx,cy,z=[p[j]*(1-e)+q[j]*e for j in range(3)];zh,sh=hits(i);sr=share(i)
    if sr<.95:                                                                          # a slice of the picture: around the cross hair, a bit wider
        w=sm((.95-sr)/.3);cx=cx*(1-w)+1152*w;cy=cy*(1-w)+690*w;z=z*(1-w)+(.90+.10*u*.5)*w
    z*=1+zh;I=raw(sfr(i));f=sfr(i)
    if n=='splat':I=ui(I,'Caveman fell for it',i>=T_(33.3)) if f>=DEAD[1] else I
    vis=min(max(X,40),W)/2;ph=i*2.1;sx,sy=sh*7*np.sin(ph*1.7),sh*7*np.cos(ph*2.3);R=min(W,X+48)
    # what the picture must not show: map (x>1930), toasts (top right), item names and hot bar (y>1216)
    m=sh*7/z;x0=cx-vis/z;tall=x0+R/z<1716
    if not tall:z=max(z,.986)
    z=max(z,R/1926,.892);x0=min(max(cx-vis/z,2+m),1928-R/z-m) if R/z+2*m<1926 else (1930-R/z)/2;top,bot=(2,1216) if x0+R/z<1716 else (118,1216)
    if n in('ride','splat') or (n=='horse2' and f>=1700):bot=1178                          # 'press shift to get off' stands higher up
    if (H+2*sh*7)/z>bot-top:z=(H+2*min(sh,1.5)*7)/(bot-top);m=min(m,10);x0=min(max(cx-vis/z,2+m),1928-R/z-m) if R/z+2*m<1926 else (1930-R/z)/2
    y0=min(max(cy-540/z,top+m*.7),bot-H/z-m*.7);sx,sy=np.clip([sx,sy],-10,10) if m<=10 else (sx,sy)
    M=np.array([[z,0,-x0*z+sx],[0,z,-y0*z+sy]],'f4');o=cv2.warpAffine(I,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);g=look(n)
    if n=='caught':
        g=(1.14,1.12,1.05)
    if n=='fire':q=sm((i-T_(42.2))/7);g=(.80+.68*q,1.05,.85+.30*q)                     # dark until the torch burns
    o=fx.grade(o,*g)
    if n=='caught':o=caught(o,i-T_(11.2),M)
    if n=='kit3':                                                                       # stunned: my colours drain away
        q=sm((i-T_(64.4))/26)
        if q>0:gr=cv2.cvtColor(cv2.cvtColor(o,cv2.COLOR_BGR2GRAY),cv2.COLOR_GRAY2BGR);o=cv2.addWeighted(o,1-q*.85,gr,q*.85,0)
    return o,M
def caught(o,d,M):
    """evidence: a red ring is drawn round the friend, arrow pops in"""
    c=(M@np.array([800,905,1.]));rx,ry=640*M[0,0],235*M[0,0];u=sm((d-6)/12)
    if u>0:
        k=np.linspace(0,u,90);a=-2.2+2*np.pi*1.05*k;j=1+.02*np.sin(k*36)+.04*k;q=np.stack([(c[0]+rx*j*np.cos(a))/8,(c[1]+ry*j*np.sin(a))/8],1);L=np.zeros((H//8,W//8),'u1');E=L.copy()
        cv2.polylines(E,[np.round(q).astype('i4')],False,1,5);cv2.polylines(L,[np.round(q).astype('i4')],False,1,3)
        for m,col in((E,(14,10,46)),(L,(52,56,255))):o[cv2.resize(m,(W,H),interpolation=cv2.INTER_NEAREST)>0]=col
    v=pop(d,18,7)
    if v>0:o=ov.put(o,flat('FRIEND',7,TEAL),c[0]-rx*.62,c[1]-ry-26,v,-5)
    return o
# --- friend's picture
FOC={'F_R':[(0,1000),(4,1000),(5.2,1080),(8,1150),(15,1080),(17,1150),(20,1130),(23.5,1080)],'F_L':[(0,1000),(4,900),(6.5,1050),(9,1150),(12.5,1100),(15,1000)],'F_H':[(0,960),(9,960)]}
FG={'F_R':(1.42,1.06,1.10),'F_L':(1.50,1.08,1.10),'F_H':(1.36,1.08,1.12)}
def his(i,X):
    q=friend(i)
    if not q:return None
    n,f=q;p=S+f'commentary/{n}/{f:05d}.jpg'
    if not os.path.exists(p):p=S+f'commentary/{n}/{max(0,min(f,{"F_R":704,"F_L":449,"F_H":194}[n])):05d}.jpg'
    if os.path.exists(p):I=cv2.imread(p)
    else:                                                                               # not filmed yet: the small test film
        q=S+f'shots/{"pvR" if n=="F_R" else "pvL"}/{min(143 if n!="F_R" else 131,int((f if n!="F_H" else 420)/5)):05d}.png';I=cv2.resize(cv2.imread(q),(W,H))
    vis=(min(W,max(0,X))+W)/2;cx=np.interp(f/30,*zip(*FOC[n]));w=W-max(0,X-48);z=1.0 if n=='F_H' else 1.04;L=max(0,X-48);x0=cx-(vis-L)/z;x0=min(max(x0,0),W-w/z);y0=(H-H/z)*(.62)
    M=np.array([[z,0,L-x0*z],[0,z,-y0*z]],'f4');o=cv2.warpAffine(I,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);return fx.grade(o,*FG[n])
YY,XX=np.mgrid[0:H,0:W].astype('f4')
def panels(i):
    X=splitx(i);A,_=mine(i,X) if X>-40 else (None,0);B=his(i,X) if X<W+45 else None
    if B is None:return A
    if A is None:return B
    d=XX-(X+38-76*YY/H);a=np.clip(d+.5,0,1)[...,None];o=A*(1-a)+B*a;e=np.abs(d);v=X-splitx(i-1);sp=clamp(abs(v)/60)
    sh=np.clip(1-(e-7)/(26+30*sp),0,1)[...,None]*.55;o=o*(1-sh);l=np.clip(7.5-e,0,1)[...,None];c=np.array((235,245,250),'f4')*(1-sp)+np.array((120,215,255),'f4')*sp
    return np.clip(o*(1-l)+c*l,0,255).astype('u1')
# --- cuts
def whip(i,t,dr=1,n=5):
    """motion smear on both sides of a cut -> (blur length, shift)"""
    d=i-T_(t);return 0 if not -n<=d<n else (1-abs(d+.5)/n)**1.5*dr
CUT=[(18.0,0,.55),(20.75,1,1.),(33.5,0,0),(34.5,1,1.),(35.5,-1,1.),(47.,1,.8),(49.,-1,.8),(51.,1,.8),(52.5,0,.5),(54.5,0,.4),(55.9,1,.6),(56.5,1,.7),(58.,-1,.7),(68.5,1,1.),(75.0,-1,1.),(77.3,0,0),(84.,0,0),(85.5,0,.9),(86.25,0,.9),(86.85,0,.9),(87.5,1,.8)]
def smear(I,k,X):
    if abs(k)<.04:return I
    n=int(abs(k)*230)|1;w=int(min(W,X+38)) if X<W else W;J=cv2.blur(I[:,:w],(n,1));m=int(k*140);J=np.roll(J,m,1) if X>=W else J;I=I.copy()
    if X<W:
        a=np.clip((X+30-76*YY[:,:w]/H)-XX[:,:w],0,1)[...,None];I[:,:w]=(I[:,:w]*(1-a)+J*a).astype('u1')
    else:I=J
    return I
def rblur(I,k,n=7):
    if k<.01:return I
    s=cv2.resize(I,(W//2,H//2),interpolation=cv2.INTER_AREA);a=np.zeros(s.shape,'f4')
    for j in range(n):a+=fx.affine(s,1+k*j/n)
    b=cv2.resize(np.clip(a/n,0,255).astype('u1'),(W,H));m=np.clip(np.hypot((XX-W/2)/W,(YY-H/2)/H)*3-.35,0,1)[...,None]*min(1,k*14);return (I*(1-m)+b*m).astype('u1')
def flash(I,a,c=(255,255,255)):return cv2.addWeighted(I,1-a,np.full_like(I,c[::-1]),a,0) if a>.01 else I
def picture(i):
    I=panels(i);X=splitx(i)
    for t,d,a in CUT:
        k=whip(i,t)
        if d and k:I=smear(I,k*a*d,X)
        elif a and 0<=i-T_(t)<7 and X>W:I=fx.affine(I,1+.10*a*(1-(i-T_(t))/7)**2)
    t=i/FPS;d=i-T_(10.5)
    if 0<=d<8:I=flash(I,(.85,.6,.4,.26,.16,.09,.05,.02)[d],(200,16,10))
    d=i-T_(11.2)
    if 0<=d<8:I=flash(I,(.95,.8,.55,.34,.2,.11,.06,.02)[d])
    d=i-T_(32.)
    if 0<=d<9:I=flash(I,(.9,.7,.5,.34,.22,.14,.08,.05,.02)[d],(200,16,10))
    if 26.95<t<32:I=rblur(I,.13*(clamp((t-26.95)/.2)*(1-.65*clamp((t-28)/1.5))))
    d=i-T_(33.5)
    if -4<=d<6:                                                                          # respawn: blocks
        n=(10,20,40,72,120,96,60,36,20,10)[d+4];I=cv2.resize(cv2.resize(I,(W//n+1,H//n+1),interpolation=cv2.INTER_AREA),(W,H),interpolation=cv2.INTER_NEAREST)
    d=i-T_(14.7)
    if -4<=d<6:n=(10,20,40,72,120,96,60,36,20,10)[d+4];I=cv2.resize(cv2.resize(I,(W//n+1,H//n+1),interpolation=cv2.INTER_AREA),(W,H),interpolation=cv2.INTER_NEAREST)
    d=i-T_(92.)
    if 0<=d<10:I=flash(fx.affine(I,1+.14*(1-d/10)**2),.5*(1-d/10)**2,(255,236,200))
    return I
# --- the two people
@lru_cache(8)
def person(n,f):
    p=S+f'commentary/{n}/{f:05d}.png'
    I=cv2.imread(p) if os.path.exists(p) else cv2.imread(S+f'shots/{n}/{f:05d}.png')
    if I is None:return None
    b=I[4:24,4:24].reshape(-1,3).mean(0);J=I.astype('f4');a=(np.abs(J-b).max(2)>26).astype('f4');a=cv2.morphologyEx(a,cv2.MORPH_OPEN,np.ones((2,2),'u1'))
    J=np.clip(J*1.28+6,0,255);return np.dstack([J*a[...,None],a*255]).astype('f4')        # premultiplied
def talk(w,i):
    """0..1: how much this one is speaking, and beats of the words"""
    v=0;hop=0
    for (q,a,b,e,z) in LINES:
        if q!=w:continue
        A,B=T_(a),T_(b);v=max(v,sm((i-A+3)/5)*sm((B+4-i)/6))
        if A<=i<B:
            n=len(e.split());k=(i-A)/max(1,(B-A)*.8)*n
            if k<n:hop=abs(np.sin(np.pi*(k%1)))
    return v,hop
def people(I,i,only=None):
    t=i/FPS
    for w,n,cx in(('me','AM',178),('fr','AF',1742)):
        P=person(n,i)
        if P is None:continue
        v,hop=talk(w,i);s=.50+.085*v;y=H+6-hop*11*v;x=cx+(10 if w=='me' else -10)*v;deg=0;red=0;sy=1.;br=.62+.38*v;y+=0
        if w=='me':
            if 10.5<=t<14.7:                                                              # speared
                d=i-T_(10.5);deg=88*fx.smooth(d/9);red=.55;br=.95;y+=-70*np.sin(np.pi*clamp(d/12))+(40 if d>9 else 0)+max(0,(t-12.25))**2*2600
            elif 14.7<=t<15.1:y+=(1-pop(i,T_(14.7),8))*420
            elif 27.<=t<32.:y-=46+26*np.sin(t*7);x+=30+14*np.sin(t*11);deg=9*np.sin(t*9);br=1
            elif 32.<=t<33.3:d=i-T_(32);sy=.30+.10*np.exp(-d/3)*np.cos(d*1.2);red=.55;br=.95;s*=1.25
            elif 33.3<=t<33.9:y+=(1-pop(i,T_(33.4),8))*420
            if t<.4:y+=(1-pop(i,2,9))*420
        else:
            a=pop(i,T_(3.05),9);y+=(1-a)*420
        h,wd=P.shape[:2];M=cv2.getRotationMatrix2D((wd/2,h*.62),deg,1.);D=np.array([[s,0,x-s*wd/2],[0,s*sy,y-s*sy*h],[0,0,1]]);M=(D@np.vstack([M,[0,0,1]]))[:2]
        r=int(560*s/.5);x0,x1=max(0,int(x-r)),min(W,int(x+r));y0=max(0,int(H-760*s-120));M2=M.copy();M2[0,2]-=x0;M2[1,2]-=y0
        if x1<=x0:continue
        o=cv2.warpAffine(P,M2,(x1-x0,H-y0),flags=cv2.INTER_AREA);a=o[...,3]/255
        c=o[...,:3]*br
        if red:c=c*(1-red)+a[...,None]*np.array((40,40,235),'f4')*red
        ol=cv2.dilate(a,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(11,11)));sh=cv2.GaussianBlur(cv2.warpAffine(ol,np.array([[1,0,6],[0,1,8]],'f4'),(ol.shape[1],ol.shape[0])),(0,0),9);col=np.array((AMB if w=='me' else TEAL)[::-1],'f4')*v+np.array((22,18,16),'f4')*(1-v)
        r=I[y0:H,x0:x1].astype('f4');r*=1-.5*sh[...,None];r=r*(1-ol[...,None])+ol[...,None]*col;r=r*(1-a[...,None])+c;I=I.copy();I[y0:H,x0:x1]=np.clip(r,0,255)
    return I
def frame(i):return people(picture(i),i)
if __name__=='__main__':
    cv2.setNumThreads(1);o=sys.argv[1]
    if o=='-':                                                                            # stills: - f1 f2 ...
        L=[int(x) for x in sys.argv[2:]];a=[cv2.resize(frame(i),(640,360),interpolation=cv2.INTER_AREA) for i in L]
        for f,i in zip(a,L):cv2.putText(f,f'{i} {i/30:.2f}',(6,20),0,.6,(0,0,255),2)
        while len(a)%4:a.append(a[0]*0)
        cv2.imwrite(S+'commentary/still.jpg',np.vstack([np.hstack(a[k:k+4]) for k in range(0,len(a),4)]))
