# The showcase put together: films of film.sh -> one picture per frame, in order, with grading, the mosaic of the opening coming clear, the cinema's own film, place names.
#   cut.py info | sheet OUT.jpg H f1 f2 a:b:step .. | render H OUTDIR [parts]     H = 360/540/1080: the size of the takes used
import os,sys,subprocess,zipfile,io,json;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from shots import *;from ov import text,put,fx,cv2
FPS=30;ORD=sorted(SH,key=lambda n:SH[n]['b0']);FR0={n:0 if SH[n]['b0']==0 else int(round(BT(SH[n]['b0'])*FPS)) for n in ORD};END=int(round(BT(345)*FPS));FR1={a:FR0[b] for a,b in zip(ORD,ORD[1:])};FR1[ORD[-1]]=END
bf=lambda b:BT(b)*FPS                                                                   # beat -> frame of the film
clamp,smooth=fx.clamp,fx.smooth
# ---------------------------------------------------------------- pictures
class Take:
    def __init__(s,n,h):s.p=D+f'showcase/takes_{h}/{n}.mp4';s.c=cv2.VideoCapture(s.p);s.n=int(s.c.get(7));s.fps=s.c.get(5);s.i=-1;s.I=None
    def at(s,t):
        """picture t seconds after the cut"""
        k=int(np.clip(round((t+H)*s.r),0,s.n-1))
        if k<s.i:s.c=cv2.VideoCapture(s.p);s.i=-1
        while s.i<k:ok,I=s.c.read();s.i+=1;s.I=I if ok else s.I
        return s.I.copy()
TK={}
def take(n,h):
    if (n,h) not in TK:
        for k in list(TK):TK.pop(k) if len(TK)>2 else None
        q=Take(n,h);q.r=max(1,round(q.fps));TK[n,h]=q
    return TK[n,h]
# gamma <1 lifts the dark, sat, warm (+ red - blue), gain, black point ; looked at shot by shot
G=dict(json.load(open(D+'showcase/grade.json'))) if os.path.exists(D+'showcase/grade.json') else {}
def grade(I,n,t=0):
    g,s,w,k,b=G.get(n,(1,1,0,1,0));x=np.arange(256)/255.;c=np.clip((k*x**g-b)/(1-b),0,None);c=np.where(c<.06,c*c/.12+.03*np.minimum(1,c/.06),c) if b else c;c=np.where(c>.8,.8+.2*np.tanh((c-.8)/.2),c)      # soft shoulder, flames keep their colour
    I=cv2.LUT(I,np.stack([np.clip(c*(1-w),0,1),c,np.clip(c*(1+w),0,1)],1)[None]*255).astype('f4') if True else I
    if s!=1:y=I@np.array([.114,.587,.299],'f4');I=y[...,None]+(I-y[...,None])*s
    return np.clip(I,0,255).astype('u1')
def mosaic(I,n):
    if n<=1:return I
    h,w=I.shape[:2];a=cv2.resize(I,(max(1,round(w/n)),max(1,round(h/n))),interpolation=cv2.INTER_AREA);return cv2.resize(a,(w,h),interpolation=cv2.INTER_NEAREST)
STEP=[(0,120),(1,80),(2,54),(3,36),(4,20),(5,10),(6,4),(7,1)]                             # blocks of the mosaic (px of a 1920 frame) at each beat
# ---------------------------------------------------------------- the film in the film: my cave on his screen
HUT=D+'showcase/hut/';SCR=np.array([(32,43,-9),(32,43,10),(32,32,10),(32,32,-9)],float)
def view(n,t):
    K=np.array([[float(c) for c in l.split()] for l in open(D+f'shots/{n}.key')]);return np.array([np.interp(t+H,K[:,0],K[:,c]) for c in range(1,7)])
def project(P,c,w,h):
    f,r=ahead(c[3],c[4]),right(c[3]);u=np.cross(r,f);d=P-c[:3];z=d@f;k=h/2/np.tan(np.radians(c[5])/2);return np.stack([w/2+d@r/z*k,h/2-d@u/z*k],1)
def screen(I,n,t):
    h,w=I.shape[:2];q=project(SCR,view(n,t),w,h).astype('f4');k=int(np.clip(round(t*30)+6,1,len(os.listdir(HUT))));F=cv2.imread(HUT+f'{k:03d}.jpg');fh,fw=F.shape[:2];m=fh*(1-19/11*9/16*1.0)/2 if 19/11<16/9 else 0
    cw=fh*19/11;x0=(fw-cw)/2;M=cv2.getPerspectiveTransform(np.array([(x0,0),(x0+cw,0),(x0+cw,fh),(x0,fh)],'f4'),q)
    if (q[1,0]-q[0,0])/w<.6:F=cv2.resize(cv2.resize(F,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA),(fw,fh))
    S_=cv2.warpPerspective(F,M,(w,h),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT).astype('f4');J=I.astype('f4')
    o=np.maximum(J[...,0],J[...,2]);P_=np.zeros((h,w),'u1');c=q.mean(0);cv2.fillConvexPoly(P_,(c+(q-c)*1.02).astype('i4'),1);a=cv2.GaussianBlur((np.clip((J[...,1]/(o+3)-1.07)/.12,0,1)*P_).astype('f4'),(0,0),.7)[...,None]      # the lime of the screen by its hue, so lamps and shadows on it do not show
    J[...,1]=np.minimum(J[...,1],np.maximum(J[...,0],J[...,2])*1.02)                      # no green left on the heads' edges
    glow=cv2.GaussianBlur(cv2.resize(S_,(w//8,h//8),interpolation=cv2.INTER_AREA),(0,0),h/8/14);glow=cv2.resize(glow,(w,h));far=clamp((t-B(4))/2.)
    return np.clip(J*(1-a)+S_*a*(1-.06*far)+glow*(1-a)*.34,0,255).astype('u1')
# ---------------------------------------------------------------- place names: the thing of the place pops up, the name is typed beside it
NAME=dict(well=('candle','HIS FRONT DOOR'),liv1=('sea_lantern','LIVING ROOM'),lib=('book','LIBRARY'),ench=('enchanted_book','ENCHANTING ROOM'),fence1=('iron_sword','FENCING HALL'),bath1=('water_bucket','BATH'),bam=('bamboo','BAMBOO STAIRS'),bed1=('clock_00','BEDROOM'),kit1=('cooked_beef','KITCHEN'),
    mich1=('cookie','MICHAEL\'S HOME'),rest1=('cake','RESTAURANT'),film1=('spyglass','CINEMA'),deep2=('tropical_fish','HIS BACKYARD'),lift=('bubble_coral','ELEVATOR'),lake1=('heart_of_the_sea','WATER PYRAMID'))
WHEN=dict(film1=B(8.2),well=B(3.5))
_z=None
def icon(n):
    global _z
    if _z is None:_z=zipfile.ZipFile(os.path.realpath(D+'mc')+'/client.jar')
    for p in('item','block'):
        try:b=np.frombuffer(_z.read(f'assets/minecraft/textures/{p}/{n}.png'),'u1');break
        except KeyError:b=None
    if b is None:return None
    a=cv2.imdecode(b,-1)
    if a.ndim==2:a=cv2.cvtColor(a,cv2.COLOR_GRAY2BGRA)
    if a.shape[2]==3:a=np.dstack([a,np.full(a.shape[:2],255,'u1')])
    a=a[:a.shape[1]];a=np.pad(a,((1,1),(1,1),(0,0)));e=cv2.dilate((a[...,3]>40).astype('u1'),np.ones((3,3),'u1'));o=np.zeros((*a.shape[:2],4),'f4');o[e>0]=(20,15,12,255);o[a[...,3]>40]=a[a[...,3]>40];o[...,3][a[...,3]>40]=255
    return np.repeat(np.repeat(o,4,0),4,1)
SP={}
LONG=dict(fence1='fence2')                                                               # the first shot is too short to read its label: it stays over the cut
def label(I,n,t):
    for a,b in LONG.items():
        if n==b:n=a;t+=(SH[b]['b0']-SH[a]['b0'])*T
    if n not in NAME:return I
    t-=WHEN.get(n,.45);L=SH[LONG.get(n,n)]['b1']*T-SH[n]['b0']*T-WHEN.get(n,.45);out=min(2.9,L-.25)
    if t<0 or t>out:return I
    ic,tx=NAME[n];x,y,s=100,968,5;al=clamp((out-t)/.3)
    if ic not in SP:SP[ic]=icon(ic)
    if SP[ic] is not None:I=put(I,SP[ic],x+32,y-10*(1-fx.back(clamp(t/.25)))-(1-al)*0,fx.back(clamp(t/.25)),0,al);x+=86
    k=int((t-.16)*30)+1                                                                 # one letter a frame, each jumps in
    for j,c in enumerate(tx):
        if c==' ':x+=4*s;continue
        if c not in SP:SP[c]=text(c,s)
        w=SP[c].shape[1]-2*(max(3,int(s*.55))+int(round(.9*s)));a=clamp((k-j)/5)
        if a>0:I=put(I,SP[c],x+w/2,y+14*(1-fx.back(a)),1,0,al*min(1,a*2))
        x+=w+s
    return I
# ---------------------------------------------------------------- the last word: like the game's name tags, over the head of the one who says it
SAY=dict(dawn3=[(1.3,6.4,(-42.1,71.35,95.0),"Mine's cozier."),(3.1,6.4,(-43.2,71.35,92.9),'. . .')])
def say(I,n,t):
    for t0,t1,p,tx in SAY.get(n,()):
        if not t0<=t<t1:continue
        h,w=I.shape[:2];x,y=project(np.array([p]),view(n,t),w,h)[0]*1920/w;k=int((t-t0)*18)+1;s=4;sp=[SP.setdefault(('t',c),text(c,s,depth=0)) for c in tx];W_=[4*s if c==' ' else a.shape[1]-2*max(3,int(s*.55)) for c,a in zip(tx,sp)];tw=sum(W_)+s*(len(tx)-1);u=fx.back(clamp((t-t0)/.2));z=1920/w
        bx=np.array([x-tw/2-14,y-26,x+tw/2+14,y+26]);bx[[0,2]]=x+(bx[[0,2]]-x)*max(u,.05);a,b,c,d=(bx/z).astype(int);I[b:d,a:c]=(I[b:d,a:c]*.45).astype('u1');X=x-tw/2
        for j,(c,q,wd) in enumerate(zip(tx,sp,W_)):
            if c!=' ' and j<k:I=put(I,q,X+wd/2,y+2)
            X+=wd+s
    return I
# ---------------------------------------------------------------- one frame
def raw(n,t,h):
    I=take(n,h).at(t);I=grade(I,n,t);return screen(I,n,t) if n=='film1' else I
DISS={('off4','deep1'):12,('lake3','up'):10}                                             # the only two soft joins: falling asleep, waking up
WET=('deep4','lift',13)                                                                  # out of the water: its surface runs down the picture
def waterline(A,B_,u,f):
    """A under water below the line, B in the air above it"""
    h,w=A.shape[:2];x=np.linspace(0,1,w);y=(-.10+1.2*smooth(u))*h+h*.018*np.sin(x*17+f*.55)+h*.009*np.sin(x*41-f*.8);Y=np.arange(h)[:,None];a=np.clip((Y-y)/1.5+.5,0,1)[...,None].astype('f4');d=(Y-y)/h
    k=np.clip(1-np.abs(d-.004)/.006,0,1)[...,None]*.75+np.clip(1-np.abs(d-.03)/.03,0,1)[...,None]*.22*(d>0)[...,None];m=(x*w+6*np.sin(Y/h*60+f*.7)*w/640).astype('f4')
    Aw=cv2.remap(A,np.broadcast_to(m,(h,w)).astype('f4'),np.broadcast_to(Y,(h,w)).astype('f4'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    I=Aw*a+B_*(1-a);return np.clip(I*(1-k)+np.array([255,250,225],'f4')*k,0,255).astype('u1')
def frame(f,h):
    i=max(k for k,n in enumerate(ORD) if FR0[n]<=f);n=ORD[i];t=f/FPS-BT(SH[n]['b0']);I=raw(n,t,h)
    for (a,b),d in DISS.items():
        if b==n and f-FR0[b]<d//2 or a==n and FR1[a]-f<=d//2:
            u=(f-FR0[b]+d/2+.5)/d;o=b if n==a else a;q=raw(o,f/FPS-BT(SH[o]['b0']),h);A,B_=(I,q) if n==a else (q,I);I=cv2.addWeighted(A,1-smooth(u),B_,smooth(u),0)
    a,b,d=WET
    if b==n and f-FR0[b]<d//2+1 or a==n and FR1[a]-f<=d//2:
        u=(f-FR0[b]+d/2+.5)/d;o=b if n==a else a;q=raw(o,f/FPS-BT(SH[o]['b0']),h);I=waterline(*((I,q) if n==a else (q,I)),u,f)
    if n=='out1':
        b=(f/FPS-PH+.5/FPS)/T;m=[v for k,v in STEP if k<=max(0,b)][-1];I=mosaic(I,m*I.shape[1]/1920)
    I=say(label(I,n,t),n,t)
    a=clamp((BT(345)-.4-f/FPS)/3.0) if n==ORD[-1] else 1
    return (I*smooth(a)).astype('u1') if a<1 else I
def part(a):
    f0,f1,h,o=a;cv2.setNumThreads(1);w=h*16//9
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{w}x{h}','-r','30','-i','-','-c:v','libx264','-preset','fast','-crf','10','-pix_fmt','yuv444p','-threads','1',o],stdin=subprocess.PIPE)
    for f in range(f0,f1):p.stdin.write(frame(f,h).tobytes())
    p.stdin.close();p.wait();return o
if __name__=='__main__':
    m=sys.argv[1]
    if m=='info':
        for n in ORD:print(f'{n:7s} beat {SH[n]["b0"]:3d}-{SH[n]["b1"]:3d}  {FR0[n]/30:6.2f}-{FR1[n]/30:6.2f}  {(FR1[n]-FR0[n])/30:5.2f} s  {NAME.get(n,("",""))[1]}')
        for v in NAME.values():print(v[0],icon(v[0]) is not None,end='  ')
        print('\nfilm',END,'frames',END/30)
    if m=='sheet':
        h=int(sys.argv[3]);F=[]
        for a in sys.argv[4:]:F+=list(range(*map(int,a.split(':')))) if ':' in a else [int(a)]
        I=[cv2.putText(cv2.resize(frame(f,h),(480,270),interpolation=cv2.INTER_AREA),str(f),(4,16),0,.5,(90,255,255),1) for f in F]
        while len(I)%4:I.append(I[0]*0)
        cv2.imwrite(sys.argv[2],np.vstack([np.hstack(I[i:i+4]) for i in range(0,len(I),4)]))
    if m=='render':
        from multiprocessing import Pool
        h,o=int(sys.argv[2]),sys.argv[3].rstrip('/')+'/';os.makedirs(o,exist_ok=True);J=[]
        for n in ORD:J.append((FR0[n],FR1[n],h,o+f'{FR0[n]:05d}.mp4'))
        if len(sys.argv)>4:J=[j for j in J if any(FR0[n]==j[0] for n in sys.argv[4:])]
        with Pool(int(os.environ.get('JOBS',4))) as p:p.map(part,sorted(J,key=lambda j:j[0]-j[1]),1)
        open(o+'l.txt','w').write(''.join(f"file '{x}'\n" for x in sorted(os.listdir(o)) if x[0].isdigit()))
