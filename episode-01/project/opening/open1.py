import sys,os,pickle,subprocess,multiprocessing as mp
sys.path.insert(0,__import__('os').path.abspath(__file__+'/../../opening'))
from ov import *
SC=float(os.environ.get('SC','1'));w,h=int(W*SC),int(H*SC);OUT=S+'opening/o1c/';FPD=S+'opening/fpx/'
head,keys,(HA,HB,HC,IDEA,TOOL)=pickle.load(open(S+'opening/data/host.pkl','rb'))
def rd(p):
    if not os.path.exists(p):p=p[:-3]+'jpg'          # unpacked from media/ instead of filmed
    i=cv2.imread(p)
    if i is None:raise FileNotFoundError(p)
    return i if i.shape[1]==w else cv2.resize(i,(w,h),interpolation=cv2.INTER_AREA)
host=lambda i:rd(S+f'shots/host/{int(np.clip(round(i),0,188)):05d}.png')
R=lambda n,i,m:rd(S+f'shots/{n}/{int(np.clip(round(i),0,m-1)):05d}.png')
# recorded clips: name -> (file, start s, length s, crop x,y,w)
FP={'c1':('cave',2.72,.62,0,170,1920),'c2':('cave',4.2,.6,0,170,1920),'c4':('cave',11.0,1.7,60,180,1850),'j1':('jungle',3.4,.7,0,200,1920),'j2':('jungle',9.18,.62,0,200,1920),'v1':('village',3.2,.7,0,200,1850),'v2':('village',13.4,.95,190,150,1690),'v5':('village',15.1,1.38,472,170,1360)}
def grab():
    os.makedirs(FPD,exist_ok=True)
    for k,(f,t,d,x,y,cw) in FP.items():
        subprocess.run(['ffmpeg','-v','error','-y','-ss',str(t),'-t',str(d),'-i',S+f'clip/{f}.mp4','-vf',f'fps=30,crop={cw}:{cw*9//16//2*2}:{x}:{y},scale=1920:1080:flags=lanczos',FPD+k+'_%03d.png'],check=True)
def fp(k,t):
    n=len([1 for f in os.listdir(FPD) if f.startswith(k+'_')]);i=int(np.clip(round(t*30),0,n-1));I=cv2.imread(FPD+f'{k}_{i+1:03d}.png');f,_,_,x,y,cw=FP[k];s=1920/cw
    if k=='v5':   # game ID on the death screen
        a=[int((v-o)*s) for v,o in((800,x),(1504,x),(296,y),(342,y))];r=I[a[2]:a[3],a[0]:a[1]];m=(r.min(2)>150).astype('u1');m=cv2.dilate(m,np.ones((5,5),'u1'),iterations=2);m=np.maximum(m,np.roll(np.roll(m,5,0),5,1));r[:]=cv2.inpaint(r,m,5,cv2.INPAINT_TELEA)
        b=bits('Caveman was slain by Iron Golem');q=4*s;bb=cv2.resize(b.astype('u1'),(int(b.shape[1]*q),int(8*q)),interpolation=cv2.INTER_NEAREST)>0;cx,cy=int((1152-x)*s),int((319-y)*s);y0,x0=cy-bb.shape[0]//2,cx-bb.shape[1]//2
        for o,c in((int(q),(62,62,62)),(0,(255,255,255))):I[y0+o:y0+o+bb.shape[0],x0+o:x0+o+bb.shape[1]][bb]=c
    elif k!='c4':  # crosshair
        cx,cy=int((1152-x)*s),int((720-y)*s);q=int(80*s);v=int(10*s);l=int(30*s);r=I[cy-q:cy+q+1,cx-q:cx+q+1];m=np.zeros(r.shape[:2],'u1');m[q-v:q+v+1,q-l:q+l+1]=1;m[q-l:q+l+1,q-v:q+v+1]=1
        if k[0]=='v':m[q+int(22*s):q+int(72*s),q-int(42*s):q+int(42*s)]=1   # attack indicator
        r[:]=cv2.inpaint(r,m,3,cv2.INPAINT_TELEA)
    g={'c':1.22,'j':1.25,'v':1.0}[k[0]] if k!='v5' else 1.
    if g!=1:I=cv2.LUT(I,(255*(np.arange(256)/255)**(1/g)).astype('u1'))
    return I if w==1920 else cv2.resize(I,(w,h),interpolation=cv2.INTER_AREA)
def proj(i,off):
    _,x,y,z,yaw,pit,fov=keys[int(np.clip(i,0,188))];p=np.array(head[int(np.clip(i,0,188))][3:6])+off-np.array([x,y,z]);a,b=np.radians(yaw),np.radians(pit);F=np.array([-np.sin(a)*np.cos(b),-np.sin(b),np.cos(a)*np.cos(b)]);Rr=np.array([-np.cos(a),0,-np.sin(a)]);U=np.cross(Rr,F);f=540/np.tan(np.radians(fov)/2);d=p@F;return 960+f*(p@Rr)/d,540-f*(p@U)/d
hostA=lambda i:float(np.interp(i,[0,75,90,120],[0,IDEA*30,TOOL*30,122.]))
back=lambda u:0 if u<=0 else fx.back(min(1,u))
QS=[text('?',s,(255,205,60)) for s in(19,26,17)];BIG=dict(cave=text('CAVE?',25,(228,232,238)),jungle=text('JUNGLE?',21,(120,225,90)),village=text('VILLAGE?',19,(245,205,130)))
L1=[text(t,10) for t in('WHERE WOULD YOU','BUILD YOUR BASE?')]
SUB=[(12,72,sub('如果在生存模式里，你会把家建在哪？')),(92,163,sub('挖个山洞？')),(214,285,sub('爬上丛林大树？')),(332,396,sub('还是……直接住村民家？')),(456,480,sub('……当我没说。'))]
def hostfx(i):
    """0-120: Steve comes up, thinks, has the idea, shows the pickaxe"""
    f=hostA(i);I=host(f)
    for k,(t0,off,deg) in enumerate(((21,(-.95,2.35),-13),(32,(.12,2.72),4),(43,(1.15,2.3),15))):
        if t0<=i<80:
            hx,hy=proj(f,np.array([0,1.8,0]));px=195;u=back((i-t0)/7);out=1-fx.smooth((i-74)/5);b=np.sin((i-t0)*.16+k)*8
            I=put(I,QS[k],hx+off[0]*px*.72,hy-(off[1]-1.8)*285+b-60+(1-min(1,u))*70,max(.01,u)*out*(1+.03*np.sin(i*.2+k)),deg+3*np.sin(i*.13+k*2),1)
    for k,t0 in enumerate(()):
        if t0<=i<78:u=back((i-t0)/7);o=fx.smooth((i-72)/5);I=put(I,L1[k],1440+o*900,300+k*125,max(.01,.7+.3*u),-2,min(1,(i-t0+1)/4))
    if i>=75:I=flash(I,.55*max(0,1-(i-75)/6),(255,236,170));I=zoomto(I,1+.05*fx.smooth((i-75)/4)-.05*fx.smooth((i-86)/6),(.3,.5))
    return word(I,'cave',i-91) if i>=90 else I
def word(I,k,age):
    if age>=0:I=put(I,BIG[k],1330,400,1+.55*(1-fx.smooth(age/4)) if age<4 else 1+.02*np.sin(age*.2),-3,min(1,(age+1)/2))
    return shake(I,age/30,30)
def base(i):
    """clean picture for output frame i (30 per second)"""
    if i<117:return hostfx(i)
    if i<123:return shake(crack(hostfx(117),min(9,(i-117)*2),(.36,.45)),(i-117)/30,16,.25)
    if i<136:B=fp('c1',(i-123)/30);return shatter(crack(hostfx(117),9,(.36,.45)),B,(i-122)/14)
    if i<166:return R('c3',i-134,36)
    if i<181:return fp('c2',(i-166)/30)
    if i<210:u=(i-181)/29;return zoomto(shake(fp('c4',(i-181)/30*1.6),(i-181)/30,14,.2),1.02+.07*u,(.5,.45))
    if i<236:return word(host(123+(i-210)*28/30),'jungle',i-211)
    if i<246:return cut(word(host(147),'jungle',30),fp('j1',(i-236)/30),(i-235)/11,82,(.36,.5))
    if i<256:return fp('j1',(i-236)/30)
    if i<285:return R('j5',i-255,32)
    if i<300:return fp('j2',(i-285)/30)
    if i<330:
        I=R('j4',i-300,30);a=i-312
        return put(I,QS[1],930-240*min(1,a/17),470+150*min(1,a/17)-6*np.sin(a*.3),max(.01,back(a/6))*.62,-8) if a>=0 else I
    if i<356:return word(host(154+(i-330)*32/28),'village',i-331)
    if i<366:return cut(word(host(186),'village',30),fp('v1',(i-356)/30),(i-355)/11,-38,(.45,.5),.5,.75,0)
    if i<376:return fp('v1',(i-356)/30)
    if i<398:return shake(R('v3',i-368,30),(i-389)/30,18,.25)
    if i<421:
        u=(i-398)/23;I=zoomto(fp('v2',(i-398)/30*.75),1+.04*(i-398)/11,(.45,.4)) if i<409 else zoomto(fp('v2',.62+(i-409)/30*.6),1.12+.42*fx.smooth((i-409)/9),(.45,.2));k=.35*fx.smooth(u*3);g=cv2.cvtColor(cv2.cvtColor(I,cv2.COLOR_BGR2GRAY),cv2.COLOR_GRAY2BGR);return np.clip(I*(1-k)+g*k,0,255).astype('u1')
    if i<450:
        j=i-421;s=j if j<4 else 4 if j<7 else j-3;I=R('v4',s+2,33);return shake(flash(I,.8*max(0,1-(j-4)/4) if j>=4 else 0),(i-425)/30,40,.45)
    if i<502:return shake(flash(fp('v5',(i-450)/30*.36),.7*max(0,1-(i-450)/5),(190,20,20)),(i-450)/30,22,.3)
CUTS={136:('in',(.5,.5)),166:('dive',(.42,.42)),181:('flash',),210:('flash',),256:('whip',),285:('dive',(.45,.5)),300:('flash',),330:('flash',),376:('whip',)}
def frame(i):
    I=None
    for c,(k,*a) in CUTS.items():
        if k in('whip','dive') and c-4<=i<c+4:
            A=base(min(i,c-1));B=base(max(i,c));p=(i-c+4.5)/8
            I=fx.whip(A,B,p,8,'left') if k=='whip' else fx.zoom(A,B,p,8,a[0],(.5,.5));break
        if k=='flash' and c<=i<c+4:I=zoomto(flash(base(i),(.5,.3,.14,.05)[i-c]),1.05-.012*(i-c));break
        if k=='in' and c<=i<c+2:I=rblur(base(i),.05,(.5,.5));break
    if I is None:I=base(i)
    return I
def job(i):cv2.setNumThreads(1);cv2.imwrite(OUT+f'{i:05d}.jpg',frame(i),[cv2.IMWRITE_JPEG_QUALITY,97]);return i
if __name__=='__main__':
    os.makedirs(OUT,exist_ok=True)
    if sys.argv[1]=='grab':grab();sys.exit()
    a,b,st=map(int,sys.argv[1:4])
    with mp.Pool(int(os.environ.get('NP','3'))) as p:list(p.imap_unordered(job,range(a,b,st),chunksize=4))
