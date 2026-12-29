# picture without captions: my recording (real speed, steadied, reframed), the friend's films, the moving line, the two people in the corners
import sys,os,json,subprocess;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from src import *;from stab import *;import ov;from functools import lru_cache
W,H=1920,1080;clamp,sm=fx.clamp,fx.smooth;T_=lambda t:int(round(t*FPS))
TAG={int(k):v for k,v in json.load(open(V+'data/tag.json')).items()};TEAL=(110,235,225);AMB=(255,178,84);RED=(255,62,50)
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
    if v[0]<.46:return I
    x,y,w=v[1:4];h=w*.17;p=.10*w+6;q=max(h/2+p*.8,v[4]/2+8 if len(v)>4 else 0);x0,x1,y0,y1=int(x-w/2-p),int(x+w/2+p),int(y-q),int(y+q);x0,y0,x1,y1=max(0,x0),max(0,y0),min(I.shape[1],x1),min(I.shape[0],y1)
    if x1-x0<8 or y1-y0<4:return I
    r=I[y0:y1,x0:x1];g=cv2.cvtColor(r,cv2.COLOR_BGR2GRAY).astype('f4');m=(g-cv2.GaussianBlur(g,(0,0),max(2.,w*.035))>5).astype('u1')
    k=max(3,int(w*.018)|1);m=cv2.dilate(m,np.ones((k,k),'u1'));I=I.copy();q=min(1.,260/(x1-x0));rs=cv2.resize(r,None,fx=q,fy=q,interpolation=cv2.INTER_AREA);ms=cv2.resize(m,(rs.shape[1],rs.shape[0]),interpolation=cv2.INTER_NEAREST)
    fil=cv2.resize(cv2.inpaint(rs,ms,4,cv2.INPAINT_TELEA),(x1-x0,y1-y0),interpolation=cv2.INTER_LINEAR);M=cv2.GaussianBlur(m.astype('f4'),(0,0),1.2)[...,None];M=np.clip(M*1.6,0,1);I[y0:y1,x0:x1]=(r*(1-M)+fil*M).astype('u1')
    return I if v[0]>1 else label(I,'FRIEND',x,y,h*1.12,TEAL,.38,w*1.02)
def ui(I,msg,press=0,title=True):
    """the death screen again, in English, on the picture without the old letters"""
    I=I.copy();r=I[195:400,800:1500];g=cv2.cvtColor(r,cv2.COLOR_BGR2GRAY).astype('f4');m=(g-cv2.GaussianBlur(g,(0,0),14)>9).astype('u1');m=cv2.dilate(m,np.ones((9,9),'u1'));I[195:400,800:1500]=cv2.inpaint(r,m,5,cv2.INPAINT_TELEA)
    for k,(y,t) in enumerate(((620,'Respawn'),(706,'Title Screen'))):
        a,b=791,1512;I[y:y+70,a:b]=(66,64,62) if not(k==0 and press) else (120,110,96);cv2.rectangle(I,(a,y),(b-1,y+69),(0,0,0) if not(k==0 and press) else (255,255,255),4);cv2.line(I,(a+4,y+6),(b-6,y+6),(120,118,116) if not press or k else (190,180,160),4);cv2.line(I,(a+4,y+63),(b-6,y+63),(40,38,36),6);I=ov.put(I.astype('u1'),flat(t,5,(240,240,240)),1151/1.0052,(y+35)/1.0052)
    if not title:return I
    k=I.shape[1]/W;I=ov.put(I,flat('You Died!',12,(255,255,255)),1151/k,298/k);return ov.put(I,flat(msg,5,(255,255,255)),1151/k,396/k)
# --- pictures of the recording by true number, cleaned
SHIRT='Caveman was speared by Friend'
def eq(I):
    """the crosshair and the little charge bar would wander about in a steadied picture: painted over"""
    y0,x0=684,1106;r=I[y0:798,x0:1200];g=cv2.cvtColor(r,cv2.COLOR_BGR2GRAY).astype('f4');m=np.zeros(r.shape[:2],'u1');m[700-y0:738-y0,1146-x0:1155-x0]=1;m[714-y0:724-y0,1132-x0:1170-x0]=1
    def bar(u,v,c0,c1,k):
        q=lambda a,b:float(g[a-y0:b-y0,u-x0:v-x0].mean());p,r_=q(c0,c1)-q(c0-13,c0-7),q(c0,c1)-q(c1+7,c1+13);return p*r_>0 and min(abs(p),abs(r_))>k
    if bar(1125,1144,757,762,6) or bar(1144,1176,757,762,7):m[750-y0:769-y0,1120-x0:1186-x0]=1;m[767-y0:780-y0,1145-x0:1163-x0]=1      # the charge bar is there: the whole little sword and its plus
    I=I.copy();I[y0:798,x0:1200]=cv2.inpaint(r,m,3,cv2.INPAINT_TELEA);return I
@lru_cache(8)
def pic(f,mode):
    I=RAW.get(f)
    if mode=='dead':return ui(I,'Caveman was speared by Friend')
    if mode=='dead!':return ui(I,'Caveman was speared by Friend',1)
    if mode=='splat':return ui(I,'Caveman fell for it')
    if mode=='caught':                                                                  # the evidence: no red veil, no name in the air, no letters
        r=I[500:700,470:1600];g=cv2.cvtColor(r,cv2.COLOR_BGR2GRAY).astype('f4');m=(g-cv2.GaussianBlur(g,(0,0),30)>9).astype('u1');m[112:,310:1050]=0;m=cv2.dilate(m,np.ones((13,13),'u1'));m[116:,315:1046]=0
        I=I.copy();I[500:700,470:1600]=cv2.inpaint(r,m,7,cv2.INPAINT_TELEA);r=I.astype('f4');r[...,0]*=1.48;r[...,1]*=1.38;r[...,2]*=1.12;I=np.clip(r,0,255).astype('u1');c=I[780:832,1160:1206];m=np.zeros(c.shape[:2],'u1');m[4:-4,4:-4]=1;I[780:832,1160:1206]=cv2.inpaint(c,m,5,cv2.INPAINT_TELEA);return ui(I,'',0,False)      # its menu again in English; no mouse pointer
    return eq(untag(I,f))
def mv(I,dx,dy,deg):
    M=cv2.getRotationMatrix2D((1152,720),-deg,1.);M[0,2]+=dx;M[1,2]+=dy;return cv2.warpAffine(I,M,(CW,CH),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
def shot(x,mode,r=1.):
    """recording at a fractional frame. Between two pictures: both are pushed to where the camera would be, then mixed. Fast pieces: two moments mixed, like an open shutter"""
    k=int(x+1e-6);u=x-k
    if r>=1.9 and mode=='':
        A_,B_=pic(k,mode),pic(k+max(1,int(round(r*.4))),mode);return cv2.addWeighted(A_,.5,B_,.5,0)
    if mode or u<.06:return pic(k,mode)
    if u>.94:return pic(k+1,mode)
    d=D_[min(k+1,len(D_)-1)]
    if np.hypot(d[0],d[1])>230:return pic(k+(u>.5),mode)
    return cv2.addWeighted(mv(pic(k,mode),*(d*u)),1-u,mv(pic(k+1,mode),*(-d*(1-u))),u,0)
PUNCH=[(A('spear'),.05),(A('splat'),.05),(at('door',350.5),.025),(at('sheep',498.0),.02)]
DAY=(1.04,1.06,1.10);CAVE=(1.42,1.05,1.12);HOME=(1.22,1.05,1.12);NIGHT=(1.75,1.08,1.16)
def look(n):
    if n in('out','sheep','sheep2','vill','steal','dusk'):return NIGHT
    if n=='dark':return (1.95,1.02,1.05)
    if n in('coal1','coal2'):return (1.55,1.05,1.12)
    if n in('mouth','deep','fire','dig1','dig2','dig3','dig4','dig5','room1','room2','wall','door','plank','recess','copper'):return CAVE
    return HOME if n in('kit1','kit2','kit3','chest','stun','home','cook','nobed','home2','ready','eat','bed','lookB','lookF','lookM','look2','gape') else DAY
YY,XX=np.mgrid[0:H,0:W].astype('f4')
def mine(i,X,k=None):
    """my picture at film frame i ; k = clip number (a cross fade also asks for the clip before or after)"""
    k=seg(i) if k is None else k;n,a,b,K=ME[k];j=int(min(max(i,round(a*FPS)),round(b*FPS)-1));cx,cy,z=rest(k,j,i)
    for t,v in PUNCH:
        d=i-T_(t)
        if 0<=d<16:z*=1+v*np.exp(-d/4.5)
    mode='caught' if n=='caught' else 'dead' if n in('spear','dead') else 'splat' if n=='splat' else ''
    if n=='dead' and j>=T_(b)-6:mode='dead!'
    x=fpos(j);s=float(np.interp(j/FPS,*zip(*K)));r=speed(j);I=shot(x,mode,r)
    vis,R,top,bot=box(k,j,X);z=max(z,R/1922,H/(bot-top));c=COR[j];x0=cx-vis/z-c[0];y0=cy-540/z-c[1];x0=min(max(x0,3),1926-R/z) if R/z<1922 else (1929-R/z)/2;y0=min(max(y0,top),bot-H/z)
    M=np.array([[z,0,-x0*z],[0,z,-y0*z]],'f4')
    if abs(c[2])>.05:                                                                     # level: turned back round the middle of the picture
        g=np.radians(-c[2]);m0,m1=vis,540.;Q=np.array([[np.cos(g),np.sin(g),0],[-np.sin(g),np.cos(g),0],[0,0,1]]);Q[0,2]=m0-Q[0,0]*m0-Q[0,1]*m1;Q[1,2]=m1-Q[1,0]*m0-Q[1,1]*m1;zz=1+abs(g)*.9;Y=np.array([[zz,0,m0*(1-zz)],[0,zz,m1*(1-zz)],[0,0,1]]);M=(Y@Q@np.vstack([M,[0,0,1]]))[:2].astype('f4')
    o=cv2.warpAffine(I,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    q=max(int(round(a*FPS)),j-1);v=((where(x)+c)-(where(fpos(q))+COR[q]))[:2];l=float(np.hypot(*v))*z      # what is left of a quick turn of the head: a little soft; a jump stays a jump
    if r and 42<l<230:o=streak(o,v,min(34,(l-42)*.4+8))
    g=look(n)
    if n=='caught':g=(1.14,1.12,1.05)
    if n=='fire':q=sm((s-153.05)/.25);g=(1.95-.45*q,1.05,1.05+.10*q)                       # dark until the torch burns
    if n=='boss':o=boss(o,i-T_(a))
    o=fx.grade(o,*g)
    if n=='caught':o=caught(o,j-T_(a),M)
    if n in('stun','gape'):                                                               # stunned: my colours drain away
        q=sm((i-T_(a)-8)/30);gr=cv2.cvtColor(cv2.cvtColor(o,cv2.COLOR_BGR2GRAY),cv2.COLOR_GRAY2BGR);o=cv2.addWeighted(o,1-q*.8,gr,q*.8,0)
    return o
def streak(o,v,L):
    s=cv2.resize(o,(W//2,H//2),interpolation=cv2.INTER_AREA);a=np.arctan2(v[1],v[0]);n=int(max(5,L/2/3));acc=np.zeros(s.shape,'f4')
    for t in np.linspace(-.5,.5,n):acc+=cv2.warpAffine(s,np.array([[1,0,np.cos(a)*t*L/2],[0,1,np.sin(a)*t*L/2]],'f4'),(s.shape[1],s.shape[0]),borderMode=cv2.BORDER_REPLICATE)
    return cv2.resize(np.clip(acc/n,0,255).astype('u1'),(W,H))
def boss(o,d):
    """freeze: everything but him goes quiet"""
    q=sm(d/9);g=cv2.cvtColor(cv2.cvtColor(o,cv2.COLOR_BGR2GRAY),cv2.COLOR_GRAY2BGR);m=np.clip(np.hypot((XX-1010)/430,(YY-560)/640)-.62,0,1)[...,None]*q;return np.clip(o*(1-m*.55)*(1-m*.7)+g*(m*.7)*(1-m*.55),0,255).astype('u1')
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
FOC={'F_R':[(0,1000),(4,1000),(5.2,1080),(8,1150),(15,1080),(17,1150),(20,1130),(23.5,1080)],'F_R2':[(0,1000),(9,1000),(12,1080),(18,1150),(32,1080),(37,1150),(45,1080)],'F_L':[(0,1000),(4,900),(6.5,1050),(9,1150),(12.5,1100),(15,1000)],'F_H':[(0,960),(9,960)],'F_H2':[(0,960),(12,960)]}
FG={'F_R':(1.42,1.06,1.10),'F_L':(1.50,1.08,1.10),'F_H':(1.36,1.08,1.12),'F_H2':(1.36,1.08,1.12),'F_R2':(1.42,1.06,1.10)}
LAST={'F_R2':1324,'F_L':449,'F_H2':359}
def his(i,X):
    q=friend(i)
    if not q:return None
    n,f=q;d=(V if n[-1]=='2' else S+'commentary/')+n+'/';f=max(0,min(f,LAST[n]))
    p=d+f'{f:05d}.jpg'
    if not os.path.exists(p):                                                           # not filmed yet: the older, shorter film stands in
        n0=n[:3];f=int(f*{'F_R2':.52,'F_H2':.59}.get(n,1));p=S+f'commentary/{n0}/{max(0,min(f,{"F_R":704,"F_L":449,"F_H":194}[n0])):05d}.jpg'
    I=cv2.imread(p)
    vis=(min(W,max(0,X))+W)/2;cx=np.interp(f/30,*zip(*FOC[n]));w=W-max(0,X-48);z=1.0 if n[:3]=='F_H' else 1.04;L=max(0,X-48);x0=cx-(vis-L)/z;x0=min(max(x0,0),W-w/z);y0=(H-H/z)*(.62)
    M=np.array([[z,0,L-x0*z],[0,z,-y0*z]],'f4');o=cv2.warpAffine(I,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);return fx.grade(o,*FG[n])
YY,XX=np.mgrid[0:H,0:W].astype('f4')
def panels(i,k=None):
    X=splitx(i);A=mine(i,X,k) if X>-40 else None;B=his(i,X) if X<W+45 else None
    if B is None:return A
    if A is None:return B
    d=XX-(X+38-76*YY/H);a=np.clip(d+.5,0,1)[...,None];o=A*(1-a)+B*a;e=np.abs(d);v=X-splitx(i-1);sp=clamp(abs(v)/60)
    sh=np.clip(1-(e-7)/(26+30*sp),0,1)[...,None]*.55;o=o*(1-sh);l=np.clip(7.5-e,0,1)[...,None];c=np.array((235,245,250),'f4')*(1-sp)+np.array((120,215,255),'f4')*sp
    return np.clip(o*(1-l)+c*l,0,255).astype('u1')
# --- cuts: plain, or a short cross fade where time is skipped. No whips, no shaking.
XF={('log','trav1'):14,('trav1','trav2'):8,('trav2','trav3'):8,('trav3','trav4'):8,('trav4','trav5'):8,('mouth','deep'):8,('dark','fire'):4,('fire','dig1'):8,('dig1','dig2'):8,('dig2','dig3'):8,('dig3','room1'):8,('room1','dig4'):8,('dig4','dig5'):8,('dig5','room2'):8,
('room2','wall'):8,('wall','view'):14,('tree','tree2'):6,('tree2','door'):12,('door2','plank'):10,('plank','recess'):8,('copper','kit1'):8,('kit1','kit2'):6,('coal1','coal2'):10,('coal2','dusk'):16,('dusk','kit3'):10,('kit3','chest'):6,('stun','out'):10,('sheep','sheep2'):10,('sheep2','home'):14,('home','cook'):6,('cook','nobed'):6,('nobed','vill'):14,('steal','home2'):14,('home2','ready'):6,('eat','bed'):8,('lookM','look2'):6,
('again','horse0'):6,('horse0','horse1'):6,('horse1','horse'):8}
EDGE=[(k,int(round(ME[k][1]*FPS)),XF.get((ME[k-1][0],ME[k][0]),0)) for k in range(1,len(ME))]
PIX=[A('again'),A('back')];WHITE_=[(A('caught'),(255,255,255),.8),(A('spear'),(200,16,10),.6),(A('splat'),(200,16,10),.6)]
def flash(I,a,c=(255,255,255)):return cv2.addWeighted(I,1-a,np.full_like(I,c[::-1]),a,0) if a>.01 else I
def picture(i):
    I=None
    for k,f,n in EDGE:
        if n and f-n//2<=i<f+n-n//2:u=fx.smooth((i-(f-n//2)+1)/(n+1));I=cv2.addWeighted(panels(i,k-1),1-u,panels(i,k),u,0);break
    if I is None:I=panels(i)
    for t,c,a in WHITE_:
        d=i-T_(t)
        if 0<=d<10:I=flash(I,a*(1-d/10)**2,c)
    for t in PIX:                                                                       # respawn: blocks
        d=i-T_(t)
        if -4<=d<6:n=(10,20,40,72,120,96,60,36,20,10)[d+4];I=cv2.resize(cv2.resize(I,(W//n+1,H//n+1),interpolation=cv2.INTER_AREA),(W,H),interpolation=cv2.INTER_NEAREST)
    d=i-T_(Z('gape')-.05)
    if i>T_(Z('gape'))-1 and 0<=d<14:I=flash(I,.22*(1-d/14)**2,(255,236,200))
    return I
# --- the two people
@lru_cache(8)
def person(n,f):
    p=V+f'{n}/{f:05d}.png'
    if not os.path.exists(p):p=S+f'shots/{n}/{f:05d}.png'                # straight from the game
    I=cv2.imread(p)
    if I is None:raise FileNotFoundError(p)                                # never leave a person out silently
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
def people(I,i):
    t=i/FPS;SP,DE,AG,FL,RZ,SA,SZ=A('spear'),Z('dead'),A('again'),at('ride',59.0),Z('ride'),A('splat'),Z('splat')
    for w,n,cx in(('me','AM2',178),('fr','AF2',1742)):
        P=person(n,min(i,END-1))
        if P is None:continue
        v,hop=talk(w,i);s=.50+.085*v;y=H+6-hop*5*v;x=cx+(10 if w=='me' else -10)*v;deg=0;red=0;sy=1.;br=.62+.38*v
        if w=='me':
            if SP<=t<DE:                                                                 # speared: keeled over, still arguing
                d=i-T_(SP);deg=88*fx.smooth(d/9);red=.55;br=.95;y+=-70*np.sin(np.pi*clamp(d/12))+(40 if d>9 else 0)+max(0,t-DE+.35)**2*4200
            elif AG<=t<AG+.4:y+=(1-pop(i,T_(AG),8))*420
            elif FL<=t<RZ:y-=46+14*np.sin(t*3.2);x+=30+8*np.sin(t*4.1);deg=6*np.sin(t*3.6);br=1
            elif SA<=t<SZ-.1:d=i-T_(SA);sy=.30+.10*np.exp(-d/3)*np.cos(d*1.2);red=.55;br=.95;s*=1.25
            elif SZ-.1<=t<SZ+.5:y+=(1-pop(i,T_(SZ-.05),8))*420
            if t<.4:y+=(1-pop(i,2,9))*420
        else:
            y+=(1-pop(i,T_(A('wood2')+.45),9))*420
        h,wd=P.shape[:2]
        if y-h*s*1.1>H:continue
        M=cv2.getRotationMatrix2D((wd/2,h*.62),deg,1.);D=np.array([[s,0,x-s*wd/2],[0,s*sy,y-s*sy*h],[0,0,1]]);M=(D@np.vstack([M,[0,0,1]]))[:2]
        r=int(560*s/.5);x0,x1=max(0,int(x-r)),min(W,int(x+r));y0=max(0,int(H-760*s-120));M2=M.copy();M2[0,2]-=x0;M2[1,2]-=y0
        if x1<=x0:continue
        o=cv2.warpAffine(P,M2,(x1-x0,H-y0),flags=cv2.INTER_AREA);a=o[...,3]/255;c=o[...,:3]*br
        if red:c=c*(1-red)+a[...,None]*np.array((40,40,235),'f4')*red
        ol=cv2.dilate(a,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(11,11)));sh=cv2.GaussianBlur(cv2.warpAffine(ol,np.array([[1,0,6],[0,1,8]],'f4'),(ol.shape[1],ol.shape[0])),(0,0),9);col=np.array((AMB if w=='me' else TEAL)[::-1],'f4')*v+np.array((22,18,16),'f4')*(1-v)
        r=I[y0:H,x0:x1].astype('f4');r*=1-.5*sh[...,None];r=r*(1-ol[...,None])+ol[...,None]*col;r=r*(1-a[...,None])+c;I=I.copy();I[y0:H,x0:x1]=np.clip(r,0,255)
    return I
def frame(i):return people(picture(i),i)
if __name__=='__main__':                                                                  # comp.py out.jpg f1 f2 ... or a:b:step -> contact sheet
    cv2.setNumThreads(1);L=[]
    for a in sys.argv[2:]:q=list(map(int,a.split(':')));L+=list(range(*q)) if len(q)>1 else q
    a=[cv2.putText(cv2.resize(frame(i),(480,270),interpolation=cv2.INTER_AREA),f'{i} {i/30:.2f} {ME[seg(i)][0]}',(6,18),0,.5,(0,0,255),1) for i in L]
    while len(a)%5:a.append(a[0]*0)
    cv2.imwrite(sys.argv[1],np.vstack([np.hstack(a[k:k+5]) for k in range(0,len(a),5)]))
