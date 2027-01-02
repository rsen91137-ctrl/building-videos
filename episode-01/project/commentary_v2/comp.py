# picture without captions: my recording as it was played (hotbar, hearts, map; never moved, never enlarged), the friend's films, the moving line, the two people in the corners
import sys,os,json,subprocess;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from src import *;import json,ov,trans,hud,cards,nosub;from functools import lru_cache
W,H=1920,1080;clamp,sm=fx.clamp,fx.smooth;SC,TOP=1/1.2,144;T_=lambda t:int(round(t*FPS))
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
    I=I.copy();r=I[195:400,800:1500];g=cv2.cvtColor(r,cv2.COLOR_BGR2GRAY).astype('f4');m=(g-cv2.GaussianBlur(g,(0,0),14)>9 if title else np.abs(g-cv2.GaussianBlur(g,(0,0),14))>8).astype('u1');m=cv2.dilate(m,np.ones((9,9) if title else (11,11),'u1'));I[195:400,800:1500]=cv2.inpaint(r,m,5,cv2.INPAINT_TELEA)
    for k,(y,t) in enumerate(((620,'Respawn'),(706,'Title Screen'))):
        a,b=791,1512;I[y:y+70,a:b]=(66,64,62) if not(k==0 and press) else (120,110,96);cv2.rectangle(I,(a,y),(b-1,y+69),(0,0,0) if not(k==0 and press) else (255,255,255),4);cv2.line(I,(a+4,y+6),(b-6,y+6),(120,118,116) if not press or k else (190,180,160),4);cv2.line(I,(a+4,y+63),(b-6,y+63),(40,38,36),6);I=ov.put(I.astype('u1'),flat(t,5,(240,240,240)),1151/1.2,(y+35)/1.2)
    if not title:return I
    k=I.shape[1]/W;I=ov.put(I,flat('You Died!',12,(255,255,255)),1151/k,298/k);return ov.put(I,flat(msg,5,(255,255,255)),1151/k,396/k)
# --- pictures of the recording by true number, cleaned
SHIRT='Caveman was speared by Friend'
@lru_cache(8)
def pic(f,mode):return hud.down(pic_(hud.chat(nosub.put(RAW.get(f),f),f),f,mode))
def pic_(I,f,mode):
    if mode=='dead':return ui(I,'Caveman was speared by Friend')
    if mode=='dead!':return ui(I,'Caveman was speared by Friend',1)
    if mode=='splat':return ui(I,'Caveman fell for it')
    if mode=='caught':                                                                  # the evidence: no red veil, no name in the air, no letters
        r=I[500:700,470:1600];g=cv2.cvtColor(r,cv2.COLOR_BGR2GRAY).astype('f4');m=(g-cv2.GaussianBlur(g,(0,0),30)>9).astype('u1');m[112:,310:1050]=0;m=cv2.dilate(m,np.ones((13,13),'u1'));m[116:,315:1046]=0
        I=I.copy();I[500:700,470:1600]=cv2.inpaint(r,m,7,cv2.INPAINT_TELEA);r=I.astype('f4');r[...,0]*=1.48;r[...,1]*=1.38;r[...,2]*=1.12;I=np.clip(r,0,255).astype('u1');c=I[780:832,1160:1206];m=np.zeros(c.shape[:2],'u1');m[4:-4,4:-4]=1;I[780:832,1160:1206]=cv2.inpaint(c,m,5,cv2.INPAINT_TELEA);return ui(I,'',0,False)      # its menu again in English; no mouse pointer
    return untag(I,f)
def shot(x,mode):
    """recording at a frame; between two frames (only in the two moments of slow motion) both are mixed"""
    k=int(x+1e-6);u=x-k
    if u<.06:return pic(k,mode)
    return cv2.addWeighted(pic(k,mode),1-u,pic(k+1,mode),u,0)
def splitx(i):return -60+share(i)*2040
YY,XX=np.mgrid[0:H,0:W].astype('f4')
DAY=(1.04,1.06,1.10);CAVE=(1.42,1.05,1.12);HOME=(1.22,1.05,1.12);NIGHT=(1.50,1.08,1.16)
NIGHT_=('dusk','out','out2','sheep','sheep2','vill','steal');CAVE_=('mouth','deep','fire','dig1','dig3','room1','b1','b2','b3','b4','b5','b6','room2','wall','wall2','door','door2','plank','recess');HOME_=('kit1','kit2','kit3','chest','stun','stun2','home','cook','nobed','eat','bed','lookB','lookF','lookM','look2','gape')
def look(n):
    if n in('coal1','coal2'):return (1.55,1.05,1.12)
    return NIGHT if n in NIGHT_ else CAVE if n in CAVE_ else HOME if n in HOME_ else DAY
def mine(i,X,k=None):
    """my picture at film frame i, X = where the line is ; k = clip number (a cut that takes time also asks for the clip before or after).
    The whole width of the recording, 1:1.2, only a strip of sky is left out (16:10 -> 16:9). In the split screen its middle, crosshair and hotbar, stays in the middle of my side."""
    k=seg(i) if k is None else k;n,a,b,K=ME[k];j=min(max(i,first(a)),first(b)-1);d=j-first(a);mode='caught' if n=='caught' else 'dead' if n in('spear','dead') else 'splat' if n=='splat' else ''
    if n in INS:return scene(n,d)
    if n=='dead' and j>=first(b)-6:mode='dead!'
    o=look_(shot(fpos(j),mode),n,j,a)
    o=calm(o,int(fpos(j)))
    if n=='boss':o=boss(o,d)
    if n=='caught':o=caught(o,d,np.array([[SC,0,0],[0,SC,-TOP*SC]]))
    if n=='flip':o=cards.flipped(o,d-T_(1.85))
    if n=='photo':o=cards.photo(o,d)
    if n=='ride':o=cards.toast(o,j-T_(at('ride',62.05)),72)
    if n=='gape':                                                                        # stunned: my colours drain away
        q=sm((d-8)/22);gr=cv2.cvtColor(cv2.cvtColor(o,cv2.COLOR_BGR2GRAY),cv2.COLOR_GRAY2BGR);o=cv2.addWeighted(o,1-q*.8,gr,q*.8,0)
    return side(o,X)
# --- scenes of their own
HEARD={'own1':(56,108),'own2':(112,140),'own3':(98,140),'couch':(66,112)}                 # the man says something: when (frames of the clip). Nobody ever translates it
def scene(n,d):
    f,f0=INS[n]
    if f in('eyes','load','late'):I=getattr(cards,f)(d)
    elif f=='map':t=ME[[m[0] for m in ME].index(n)-1];I=cards.map_(d,look_(shot(fpos(first(t[2])-1),''),t[0],0,0))
    else:
        I=cv2.imread(V+f'{f}/{f0+d:05d}.jpg')
        if I is None:raise FileNotFoundError((f,f0+d))
        if I.shape[1]!=W:I=cv2.resize(I,(W,H))
        if f in FG:I=fx.grade(I,*FG[f])
        if f=='G1':m=(np.abs(I.astype('i4')-np.array((23,134,77))).max(2)<34)[...,None];I=np.where(m,np.array((72,214,40),'u1'),I)      # lime concrete -> the green of a green screen
    if n in HEARD:
        a,b=HEARD[n]
        if a<=d<b:I=cards.heard(I,'Villager mumbles',al=min(1,(d-a+1)/3,(b-d)/6))
    return I
CALM=np.load(S+'work/calm.npz')                                                          # calm.py: the bare arm, held down where it would flicker
def calm(o,f):
    if str(f) not in CALM.files:return o
    g=CALM[str(f)]
    return o if g.min()>250 else (o*(cv2.resize(g,(W,H),interpolation=cv2.INTER_LINEAR).astype('f4')/255)[...,None]).astype('u1')
def look_(I,n,j,a):
    """1080p, brighter where it was dark"""
    o=cv2.resize(I[TOP:],(W,H),interpolation=cv2.INTER_AREA);g=look(n)
    if n=='caught':g=(1.14,1.12,1.05)
    if n=='fire':q=sm((src(j)-153.05)/.25);g=(1.95-.45*q,1.05,1.05+.10*q)                    # dark until the torch burns
    o=fx.grade(o,*g)
    if n in('sheep','sheep2'):                                                             # the hurt sheep fills the picture bright red, again and again: keep the red, take the glare out
        q=o.astype('f4');p=cv2.blur(q,(9,9));r=np.clip((p[...,2]-1.6*p[...,1]-1.2*(p[...,1]-p[...,0])-12)/26,0,1);r[950:,640:1280]=r[905:945,640:1280].mean(0);r=cv2.blur(r,(5,5))[...,None];q=q*(1-.50*r)
        if n=='sheep' and 76<=j-first(a)<124:e=float(cv2.cvtColor(cv2.resize(q,(64,36),interpolation=cv2.INTER_AREA)[:30,:52],cv2.COLOR_BGR2GRAY).mean());q=np.minimum(q*np.clip((74/e)**(.45*sm((j-first(a)-76)/8.)*sm((124-j+first(a))/8.)),.78,1.25),255)          # and as steady as a camera's own exposure would hold it
        o=q.astype('u1')
    return o
def side(o,X):
    d=int(round(W/2-min(max(X,40),W+0)/2))
    if d<=0 or X>=W-2:return o
    v=np.empty_like(o);v[:,:W-d]=o[:,d:];v[:,W-d:]=o[:,-1:];return v
def boss(o,d):
    """freeze: everything but him goes quiet"""
    q=sm(d/9);g=cv2.cvtColor(cv2.cvtColor(o,cv2.COLOR_BGR2GRAY),cv2.COLOR_GRAY2BGR);m=np.clip(np.hypot((XX-960)/330,(YY-440)/480)-.62,0,1)[...,None]*q;return np.clip(o*(1-m*.55)*(1-m*.7)+g*(m*.7)*(1-m*.55),0,255).astype('u1')
def caught(o,d,M):
    """evidence: a red ring is drawn round the friend, arrow pops in"""
    c=(M@np.array([790,935,1.]));rx,ry=590*M[0,0],205*M[0,0];u=sm((d-6)/12)
    if u>0:
        k=np.linspace(0,u,90);a=-2.2+2*np.pi*1.05*k;j=1+.02*np.sin(k*36)+.04*k;q=np.stack([(c[0]+rx*j*np.cos(a))/5,(c[1]+ry*j*np.sin(a))/5],1);L=np.zeros((H//5,W//5),'u1');E=L.copy()
        cv2.polylines(E,[np.round(q).astype('i4')],False,1,5);cv2.polylines(L,[np.round(q).astype('i4')],False,1,3)
        for m,col in((E,(14,10,46)),(L,(52,56,255))):o[cv2.resize(m,(W,H),interpolation=cv2.INTER_NEAREST)>0]=col
    v=pop(d,18,7)
    if v>0:o=ov.put(o,flat('FRIEND',4,TEAL),c[0]-rx*.74,c[1]-ry-6,v,-5)
    return o
# --- friend's picture
FOC={'F_R':[(0,1000),(4,1000),(5.2,1080),(8,1150),(15,1080),(17,1150),(20,1130),(23.5,1080)],'F_R2':[(0,1000),(9,1000),(12,1080),(18,1150),(32,1080),(37,1150),(45,1080)],'F_L':[(0,1000),(4,900),(6.5,1050),(9,1150),(12.5,1100),(15,1000)],'F_H':[(0,960),(9,960)],'F_H2':[(0,960),(12,960)]}
FG={'F_R':(1.42,1.06,1.10),'F_L':(1.50,1.08,1.10),'F_H':(1.36,1.08,1.12),'F_H2':(1.36,1.08,1.12),'F_R2':(1.42,1.06,1.10),'N1':(1.18,1.04,1.06),'C1':(1.18,1.04,1.06),'O3':(1.15,1.03,1.04)}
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
# --- cuts. Plain, all but five, and those five each once: a tree is chopped, a wall is built, a photo of the moment is pulled away, the night is over, my picture breaks. An effect that says nothing is left out.
CUT={('tree','tree2'):'chop',('wall','wall2'):'build',('sheep2','home'):'fade'}
WHOLE=[(first(A(n)),k) for n,k in(('out','pullR'),('hero','shatter'))]                     # the same for the whole picture, his side too
EDGE=[(k,first(ME[k][1]),CUT.get((ME[k-1][0],ME[k][0]))) for k in range(1,len(ME))]
def me(i,X):
    """my side with the cut that is under way"""
    for k,c,kind in EDGE:
        if kind:
            f,q,z,_=trans.KIND[kind]
            if c-q<=i<c+z:w=min(W,int(X)+48);o=mine(i,X,k);o[:,:w]=trans.run(kind,mine(i,X,k-1)[:,:w].copy(),o[:,:w].copy(),i,c);return o
    return mine(i,X)
def panels(i):
    for c,kind in WHOLE:
        f,q,z,_=trans.KIND[kind]
        if c-q<=i<c+z:return trans.run(kind,panels_(c-1 if i>=c else i),panels_(max(i,c)),i,c)
    return panels_(i)
def panels_(i):
    X=splitx(i);A=me(i,X) if X>-40 else None;B=his(i,X) if X<W+45 else None
    if B is None:return A
    if A is None:return B
    d=XX-(X+38-76*YY/H);a=np.clip(d+.5,0,1)[...,None];o=A*(1-a)+B*a;e=np.abs(d);v=X-splitx(i-1);sp=clamp(abs(v)/60)
    sh=np.clip(1-(e-7)/(26+30*sp),0,1)[...,None]*.55;o=o*(1-sh);l=np.clip(7.5-e,0,1)[...,None];c=np.array((235,245,250),'f4')*(1-sp)+np.array((120,215,255),'f4')*sp
    return np.clip(o*(1-l)+c*l,0,255).astype('u1')
PIX=[A('again'),A('back')];WHITE_=[(A('caught'),(255,255,255),.8),(A('spear'),(200,16,10),.6),(A('splat'),(200,16,10),.6)]
def flash(I,a,c=(255,255,255)):return cv2.addWeighted(I,1-a,np.full_like(I,c[::-1]),a,0) if a>.01 else I
def picture(i):
    I=panels(i)
    for t,c,a in WHITE_:
        d=i-T_(t)
        if 0<=d<10:I=flash(I,a*(1-d/10)**2,c)
    for t in PIX:                                                                       # respawn: blocks
        d=i-T_(t)
        if -4<=d<6:n=(10,20,40,72,120,96,60,36,20,10)[d+4];I=cv2.resize(cv2.resize(I,(W//n+1,H//n+1),interpolation=cv2.INTER_AREA),(W,H),interpolation=cv2.INTER_NEAREST)
    if i>END-16:I=(I*max(0.,(END-1-i)/15)).astype('u1')
    if A('out')<=i/FPS<Z('sheep'):I=cards.badge(I,i-T_(A('out')))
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
    """small, in the corners: about a sixth of the picture's height"""
    t=i/FPS;SP,DE,AG,FL,RZ,SA,SZ=A('spear'),Z('dead'),A('again'),at('ride',59.0),Z('ride'),A('splat'),Z('splat');q=.62
    for w,n,cx in(('me','AM2',102),('fr','AF2',1808)):
        if w[0] in ALONE.get(ME[seg(i)][0],''):continue
        P=person(n,min(i,END-1));v,hop=talk(w,i);s=.300+.025*v;y=H+4-hop*3*v;x=cx;deg=0;red=0;sy=1.;br=.70+.30*v
        if w=='me':
            if SP<=t<DE:                                                                 # speared: keeled over, still arguing
                d=i-T_(SP);deg=88*fx.smooth(d/9);red=.55;br=.95;y+=q*(-70*np.sin(np.pi*clamp(d/12))+(40 if d>9 else 0)+max(0,t-DE+.35)**2*4200)
            elif AG<=t<AG+.4:y+=(1-pop(i,T_(AG),8))*260
            elif FL<=t<RZ:y-=q*(46+14*np.sin(t*3.2));x+=q*(30+8*np.sin(t*4.1));deg=6*np.sin(t*3.6);br=1
            elif SA<=t<SZ-.1:d=i-T_(SA);sy=.30+.10*np.exp(-d/3)*np.cos(d*1.2);red=.55;br=.95;s*=1.25
            elif SZ-.1<=t<SZ+.5:y+=(1-pop(i,T_(SZ-.05),8))*260
            if t<.4:y+=(1-pop(i,2,9))*260
        else:y+=(1-pop(i,T_(A('wood2')-.2),9))*260
        h,wd=P.shape[:2]
        if y-h*s*1.1>H:continue
        M=cv2.getRotationMatrix2D((wd/2,h*.62),deg,1.);D=np.array([[s,0,x-s*wd/2],[0,s*sy,y-s*sy*h],[0,0,1]]);M=(D@np.vstack([M,[0,0,1]]))[:2]
        r=int(560*s/.5);x0,x1=max(0,int(x-r)),min(W,int(x+r));y0=max(0,int(H-760*s-90));M2=M.copy();M2[0,2]-=x0;M2[1,2]-=y0
        if x1<=x0:continue
        o=cv2.warpAffine(cv2.GaussianBlur(P,(0,0),.9),M2,(x1-x0,H-y0),flags=cv2.INTER_LINEAR);a=o[...,3]/255;c=o[...,:3]*br
        if red:c=c*(1-red)+a[...,None]*np.array((40,40,235),'f4')*red
        ol=cv2.dilate(a,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7)));sh=cv2.GaussianBlur(cv2.warpAffine(ol,np.array([[1,0,4],[0,1,5]],'f4'),(ol.shape[1],ol.shape[0])),(0,0),6);col=np.array((AMB if w=='me' else TEAL)[::-1],'f4')*v+np.array((22,18,16),'f4')*(1-v)
        r=I[y0:H,x0:x1].astype('f4');r*=1-.45*sh[...,None];r=r*(1-ol[...,None])+ol[...,None]*col;r=r*(1-a[...,None])+c;I=I.copy();I[y0:H,x0:x1]=np.clip(r,0,255)
    return I
def frame(i):return picture(i) if os.environ.get('NOPEOPLE') else people(picture(i),i)       # NOPEOPLE=1: a look at pictures and lines before the two are filmed
if __name__=='__main__':                                                                  # comp.py out.jpg f1 f2 ... or a:b:step -> contact sheet
    cv2.setNumThreads(1);L=[]
    for a in sys.argv[2:]:q=list(map(int,a.split(':')));L+=list(range(*q)) if len(q)>1 else q
    a=[cv2.putText(cv2.resize(frame(i),(480,270),interpolation=cv2.INTER_AREA),f'{i} {i/30:.2f} {ME[seg(i)][0]}',(6,18),0,.5,(0,0,255),1) for i in L]
    while len(a)%5:a.append(a[0]*0)
    cv2.imwrite(sys.argv[1],np.vstack([np.hstack(a[k:k+5]) for k in range(0,len(a),5)]))
