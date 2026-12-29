# part two of the opening: respawn -> sofa -> two punches -> HIS CAVE -> MY CAVE -> title. LANG_=zh|en
import sys,os,pickle,subprocess,multiprocessing as mp
sys.path.insert(0,__import__('os').path.abspath(__file__+'/../../opening'))
from subs import *
import subs,open1
smooth=fx.smooth
LANG=subs.LANG;ZH=LANG=='zh'
G2=(255*(np.arange(256)/255)**(1/1.24)).astype('u1')
def rd(p):
    if not os.path.exists(p):p=p[:-3]+'jpg'          # unpacked from media/ instead of filmed
    i=cv2.imread(p)
    if i is None:raise FileNotFoundError(p)
    return i
NF=dict(s1=86,s2=46,s3=82,s4=47,s5=57,s6=35,s7=18,s8=39,s9=72,bro=51,tL=72,tR=72)
def R(n,k):return cv2.LUT(rd(S+f'shots/{n}/{int(np.clip(round(k),0,NF[n]-1)):05d}.png'),G2)
HUT=S+'opening/hut/';HT0,HTD=137.55,2.45
def grab():
    os.makedirs(HUT,exist_ok=True);subprocess.run(['ffmpeg','-v','error','-y','-ss',str(HT0),'-t',str(HTD),'-i',__import__('os').path.abspath(__file__+'/../../../../episode-01/ME_cave_hut_1080p_no_music.mp4'),'-vf','fps=30,crop=1536:864:40:56,scale=1920:1080:flags=lanczos',HUT+'%03d.png'],check=True)
def hut(k):
    n=len(os.listdir(HUT));I=rd(HUT+f'{int(np.clip(round(k),0,n-1))+1:03d}.png');s=1.25;cx,cy=1148,528;q=30;r=I[cy-q:cy+q+1,cx-q:cx+q+1];m=np.zeros(r.shape[:2],'u1');m[q-5:q+6,q-20:q+21]=1;m[q-20:q+21,q-5:q+6]=1;r[:]=cv2.inpaint(r,m,3,cv2.INPAINT_TELEA);return cv2.LUT(I,(255*(np.arange(256)/255)**(1/1.12)).astype('u1'))
# ---------------------------------------------------------------- timeline: name, first source frame, length
HIT1,FR1,HIT2,FR2=35,3,1,4
SEG=[('s1',2 if ZH else 42,82 if ZH else 42),('s2',3,39),('s3',0,80),('s4',0,44),('s5',2,50),('bro',0,50),('s6',0,31),('s7',0,16),('s8',6,34),('s9',5,67),('hut',0,68),('title',0,66)]
Q0=505;AT={};t=Q0
for n,a,l in SEG:AT[n]=(t,a,l);t+=l
END=t;B=lambda n:AT[n][0]
P1=B('s5')+HIT1-2+1;P2=B('s8')                       # frames of the two punches
def speed(img,a,c,seed=0):
    """white action lines from the edge towards the blow"""
    g=np.random.default_rng(seed);M=np.zeros(img.shape[:2],'u1');x,y=c[0]*W,c[1]*H
    for q in range(46):
        t=g.uniform(0,2*np.pi);r0=g.uniform(420,760);w_=g.uniform(.004,.016);p=[(x+r0*np.cos(t),y+r0*np.sin(t)*.7)]+[(x+2300*np.cos(t+e),y+2300*np.sin(t+e)) for e in(-w_,w_)];cv2.fillPoly(M,[np.array(p,int)],255,cv2.LINE_AA)
    return np.clip(img*(1-M[...,None]/255*a)+M[...,None]*a,0,255).astype('u1')
BT=dict(his=text('HIS CAVE',21,(255,205,60)),my=text('MY CAVE',17,(205,210,220)),ME=text('ME',24,(255,170,120)),FR=text('FRIEND',24,(70,225,210)),VS=text('VS',34,(255,70,60)))
def seg(i):
    for n,(t,a,l) in AT.items():
        if t<=i<t+l:return n,i-t,a
    return ('title',i-B('title'),0) if i>=END else ('s1',0,SEG[0][1])
def pic(i):
    n,k,a=seg(i)
    if n=='s5':
        h=HIT1-a+1;f=k if k<h else h if k<h+FR1 else k-FR1;I=R(n,a+f);c=(.60,.42)
        if h<=k<h+5:I=speed(zoomto(I,1.07-.01*(k-h),c),(1,.9,.6,.35,.15)[k-h],c,k//2)
        if k>=h:I=shake(flash(I,.3*max(0,1-(k-h)/3)),(k-h)/30,34,.4)
        return I
    if n=='s8':
        f=k+HIT2 if k<2 else 2+HIT2 if k<2+FR2 else k-FR2+HIT2;I=R(n,a+f);c=(.72,.30)
        if k<2:                                          # impact frames: ink and paper
# the one who is hit stays sharp, the room turns into two-colour blocks
            g=cv2.resize(cv2.cvtColor(I,cv2.COLOR_BGR2GRAY),(64,36),interpolation=cv2.INTER_AREA);t=np.percentile(g,60);b=cv2.resize((g>t).astype('u1'),(W,H),interpolation=cv2.INTER_NEAREST)[...,None]
            z=(slice(170,660),slice(1080,1460));q=I[z];mz=np.full(q.shape[:2],cv2.GC_BGD,'u1');v=cv2.cvtColor(q,cv2.COLOR_BGR2HSV);mz[40:450,55:300]=cv2.GC_PR_BGD;sure=(((v[...,0]<9)|(v[...,0]>170))&(v[...,1]>110)&(v[...,2]>90));sure[:40]=0;sure[450:]=0;sure[:,:55]=0;sure[:,300:]=0;mz[sure]=cv2.GC_PR_FGD;mz[cv2.erode(sure.astype('u1'),np.ones((9,9),'u1'))>0]=cv2.GC_FGD
            cv2.setRNGSeed(1);cv2.grabCut(q,mz,None,np.zeros((1,65)),np.zeros((1,65)),4,cv2.GC_INIT_WITH_MASK);mz=((mz==1)|(mz==3)).astype('u1');mz=cv2.morphologyEx(cv2.morphologyEx(mz,cv2.MORPH_OPEN,np.ones((9,9),'u1')),cv2.MORPH_CLOSE,np.ones((13,13),'u1'));nn,lb,stt,_=cv2.connectedComponentsWithStats(mz);mz=(lb==1+np.argmax(stt[1:,4])).astype('u1') if nn>1 else mz;m=np.zeros((H,W,1),'u1')
            m[z]=mz[...,None];dark,red=np.array([22,14,16],'f4'),np.array([40,34,205],'f4');o=(dark*(1-b)+red*b) if k==0 else (red*(1-b)*.35+np.array([215,228,245],'f4')*b+dark*(1-b)*.65);o=speed(o.astype('u1'),.95,c,3);rim=cv2.dilate(m,np.ones((13,13),'u1'))[...,None] if m.any() else m;o=np.where(rim>0,np.array([250,250,250],'u1'),o).astype('u1');return np.where(m>0,I,o)
        if k<9:I=speed(zoomto(I,1.09-.01*k,c),max(0,1-(k-2)/7),c,k//2)
        return shake(I,(k-2)/30,44,.5)
    if n=='s9':
        I=R(n,a+k);w=k-20
        if w>=0:I=shake(put(I,BT['his'],960,915,1+.7*(1-smooth(w/5)) if w<5 else 1+.012*np.sin(w*.15),-2,min(1,(w+1)/2)),(w-3)/30,26)
        return I
    if n=='hut':
        I=hut(k);w=k-14
        if w>=0:                                         # the sign drops in, then one nail gives way
            y=300-420*(1-min(1,(w+1)/6))**1;u=max(0,w-16)/30;d=11*(1-np.exp(-u*6)*np.cos(u*15)) if w>16 else 0;I=put(I,BT['my'],700+d*2,y+d*5,1,d)
        return shake(I,(w-5)/30,9,.25)
    if n=='title':return title(k)
    I=R(n,a+k)
    if n=='bro':                                         # take the green sea light off his face, then creep in on it after the yell
        w=np.clip((.60-np.arange(W)/W)/.14,0,1).astype('f4')[None,:,None];q=I.astype('f4');w=w*cv2.GaussianBlur(np.clip(((q[...,1]-q[...,2])/np.maximum(q[...,2],8)+.16)/.09,0,1),(0,0),2.5)[...,None];w[640:]*=np.linspace(1,0,H-640,dtype='f4')[:,None,None]**.5;J=255*(np.clip(I.astype('f4')*np.array([1.0,.93,1.26],'f4')/255,0,1)**.86);I=(I*(1-w)+J*w).clip(0,255).astype('u1')
        I=zoomto(I,1+.11*smooth((k-28)/20),BF);I=shake(I,(k-3)/30,9,.35) if k>=3 else I
    if n=='s4':I=zoomto(I,1+.05*smooth(k/44),(.45,.45))
    if n=='s7' and k>=13:I=rblur(shake(I,(k-13)/30,30),.08*(k-12)/3,(.5,.5))
    return I
BF=(.40,.42)
def title(k):
    e=smooth(min(1,k/6))**.8 if k<6 else 1;L=R('tL',k+4);Rr=R('tR',k+4);z=1+.035*k/66;L=zoomto(L,z,(.27,.5));Rr=zoomto(Rr,z,(.73,.5))
    yy,xx=np.mgrid[0:H,0:W].astype('f4');D=(xx-960)+(yy-540)*.26;m=np.clip(D+.5,0,1)[...,None];dx=int(1250*(1-e))
    if dx:L=cv2.warpAffine(L,np.float32([[1,0,-dx],[0,1,0]]),(W,H),borderMode=cv2.BORDER_REPLICATE);Rr=cv2.warpAffine(Rr,np.float32([[1,0,dx],[0,1,0]]),(W,H),borderMode=cv2.BORDER_REPLICATE)
    o=L*(1-m)+Rr*m;g=np.exp(-(D/60)**2);o*=(1-.35*g*(abs(D)>7))[...,None];o=np.where((abs(D)<7)[...,None],np.array([250,250,250],'f4'),o);I=np.clip(o,0,255).astype('u1')
    if k>=6:I=flash(I,.4*max(0,1-(k-6)/4))
    for n,x,y,t in(('ME',480,905,10),('FR',1440,905,16)):
        u=pop(k,t,6)
        if u>0:I=put(I,BT[n],x,y+(1-min(1,u))*90,max(.01,u),-2)
    w=k-24
    if w>=0:I=put(I,BT['VS'],960,520,(1+2.2*(1-smooth(w/5))) if w<5 else 1+.03*np.sin((w-5)*.25),-6,min(1,(w+1)/3))
    I=shake(I,(k-6)/30,30);return shake(I,(k-28)/30,40,.4) if k>=28 else I
# ---------------------------------------------------------------- transitions
CT={B('s2'):('whip','right'),B('s3'):('whip','left'),B('s4'):('dive',(.60,.42),(.5,.45)),B('bro'):('in',),B('s6'):('in',),B('s7'):('dive',(.50,.42),(.5,.5)),B('s5'):('in',)}
def base2(i):
    for c,(k,*a) in CT.items():
        if k in('whip','dive') and c-4<=i<c+4:
            A,Bb=pic(min(i,c-1)),pic(max(i,c));p=(i-c+4.5)/8;return fx.whip(A,Bb,p,8,a[0]) if k=='whip' else fx.zoom(A,Bb,p,8,a[0],a[1])
        if k=='in' and c<=i<c+3:return zoomto(rblur(pic(i),.05*(1-(i-c)/3)),1.05-.016*(i-c))
    c=B('title')
    if c<=i<c+6:                                         # his half and mine slam in over the hut
        k=i-c;T=title(k);A=pic(c-1);e=smooth(min(1,k/6))**.8;dx=1250*(1-e);yy,xx=np.mgrid[0:H,0:W].astype('f4');D=(xx-960)+(yy-540)*.26;m=((D<-dx)|(D>dx)).astype('f4')[...,None];return (A*(1-m)+T*m).astype('u1')
    return pic(i)
# ---------------------------------------------------------------- captions
T2={'zh':[('哈喽，各位观众朋友们[大家好！]','s1',6,44,'s1',78,'pop','whipR',GOLD),('这是我的[朋友]。','s2',5,17,'s2',36,'turn','whipL',LEAF),('今天我们来[比一比]，','s3',5,22,'s3',34,'clash','up',TORCH),('谁才是真正的[山顶洞人]。','s3',36,56,'s3',77,'stone','fade',GOLD),
   ('说实话，他肯定[比不过我]。','s4',5,27,'s5',HIT1-1,'ego','punch',GOLD),('不是哥们，你[§§]干嘛呢？！','bro',2,24,'bro',47,'yell','fade',RED),('……我说真的。','s6',4,20,'s8',0,'type','punch',PALE),('你[还来]？！','s8',5,10,'s8',27,'scream','fall',RED),('……我家，比较[温馨]。','hut',30,50,'hut',68,'type','fade',TORCH)],
 'en':[('Today,','s1',10,10,'s1',38,'stamp','whipR',GOLD),('me and my [buddy]','s2',4,14,'s2',36,'turn','whipL',LEAF),('are finding out','s3',5,17,'s3',28,'clash','up',TORCH),("who's the better [caveman].",'s3',31,48,'s3',77,'stone','fade',GOLD),
   ("Honestly? He's got [no chance].",'s4',5,28,'s5',HIT1-1,'ego','punch',GOLD),('Bro! What the [§§§§] are you doing?!','bro',2,24,'bro',47,'yell','fade',RED),('...I stand by that.','s6',4,19,'s8',0,'type','punch',PALE),('Oh, [COME ON!!]','s8',5,10,'s8',27,'scream','fall',RED),("...Mine's [cozy].",'hut',30,46,'hut',68,'type','fade',TORCH)]}[LANG]
CAP=[]
for m,s0,a,b,s1,z,ein,eout,col in T2:
    s=fit(m,1560,CB);L=line(m,s,960,YC,col,PALE if col is PALE else WHITE);t,_=LN.parse(m);tm=LN.spread(LN.units(t,LANG) if ein!='type' else list(range(len(t))),B(s0)+a,B(s0)+b);CAP.append(dict(txt=t,L=L,s=s,t=tm,w=wc(L,m),z=B(s1)+z,ein=ein,eout=eout,u=LN.units(t,LANG)))
BLANK=os.environ.get('BLANK')=='1'          # no lines at all: picture and sound only
if BLANK:CAP=[]
OUTN=dict(fall=14,whipR=5,whipL=5,up=5,fade=4,punch=14)
def caps(img,i):
    subs.FRAME[0]=i
    for n,c in enumerate(CAP):
        if i<min(c['t']) or i>=c['z']+OUTN[c['eout']]:continue
        L,w,ein,eout,z=c['L'],c['w'],c['ein'],c['eout'],c['z'];mid=960
        def st(j):
            t=c['t'][j]
            if i<t:return None
            p=pop(i,t);q=i-t;x,y=L[j][1],L[j][2];dx=dy=dg=0;sc=1;al=1;a=RND[j+n*17]
            if ein=='pop':dx=w[j]*(p-1);dy=(1-min(1,p))*50-15*np.sin(np.pi*clamp(q/8));sc=p
            elif ein=='stamp':s_=1+1.4*(1-smooth(q/4));dx=(x-mid)*(s_-1);sc=s_;al=min(1,(q+1)/2);dg=2*np.sin(i*.3)*(q>5)
            elif ein=='turn':                              # the key word comes in the wrong way round, like his head
                dx=w[j]*(p-1);dy=(1-min(1,p))*40;sc=p
                if L[j][4]:
                    f=B('s2')+22;r=fx.back(clamp((i-f)/8),2.2) if i>=f else 0;K=[l[1] for l in L if l[4]];cx=(min(K)+max(K))/2;th=np.pi*(1-r);dx+=(x-cx)*(np.cos(th)-1);dy+=(x-cx)*np.sin(th);dg=-180*(1-r)
            elif ein=='clash':
                sd=-1 if x<mid else 1;u=clamp((i-min(c['t'])+1)/7);dx=sd*(1-u*u)*1300;k=i-min(c['t'])-7
                if k>=0:dy=-abs(a[0])*50*np.sin(np.pi*clamp(k/8));dg=a[1]*16*np.exp(-k/4)
            elif ein=='stone':
                u=clamp((q+1)/5);dy=-240*(1-u*u) if u<1 else -14*np.sin(np.pi*clamp((q-4)/5));al=min(1,(q+1)/2)
            elif ein=='ego':                               # the bigger the claim, the bigger the letters
                g=1+.13*smooth((i-max(c['t']))/40);sc=p*g;dx=w[j]*(p-1)+(x-mid)*(g-1);dy=(1-min(1,p))*50+5*np.sin(i*.25+j*.7);dg=3*np.sin(i*.25+j*.7)
            elif ein=='yell':
                s_=1+.9*(1-smooth(q/4));e=np.exp(-q/7);b_=1+.05*np.sin(i*.9);r1=RND[(j*7+i)%150];dx=w[j]*(s_-1)+r1[0]*(3+9*e);dy=r1[1]*(3+9*e);sc=s_*b_;al=min(1,(q+1)/2);dg=r1[2]*(3+5*e)
            elif ein=='scream':
                s_=1+1.2*(1-smooth(q/4));r1=RND[(j*7+i)%150];dx=(x-mid)*(s_-1)+r1[0]*8;dy=r1[1]*8;sc=s_*1.08;al=min(1,(q+1)/2);dg=r1[2]*7
            elif ein=='type':
                r1=RND[(j*3+i//2)%80];dx,dy=r1[0]*2.4,r1[1]*2.4;sc=1+.35*(1-clamp((q+1)/3))
            if ein=='clash' or ein=='stamp':t0=min(c['t'])
            if i>=z:
                u=(i-z+1)/OUTN[eout]
                if eout[:4]=='whip':dx+=(1 if eout[-1]=='R' else -1)*1500*u*u;al*=1-u*.8
                elif eout=='up':dy-=70*u;al*=1-u
                elif eout=='fade':al*=1-u
                elif eout=='fall':e=subs.fall(i,z,j,n*3);dx+=e[0];dy+=e[1];sc*=e[2];dg+=e[3];al*=e[4]
                elif eout=='punch':v=.55+.9*abs(a[2]);dx+=1500*v*u**.8;dy+=-420*u*(.4+abs(a[0]))+620*u*u;dg+=a[1]*420*u;sc*=1+.5*u;al*=1-clamp((u-.7)/.3)
            return dx,dy,sc,dg,al
        if ein=='clash':
            t0=min(c['t']);keep=c['t'];c['t']=[t0]*len(keep);img=draw(img,L,c['s'],st);c['t']=keep
        else:img=draw(img,L,c['s'],st)
    return img
# ---------------------------------------------------------------- the join: click on Respawn, the picture turns to blocks and back
def pix(I,n):
    if n<=1:return I
    a,b=max(2,W//n),max(2,H//n);return cv2.resize(cv2.resize(I,(a,b),interpolation=cv2.INTER_AREA),(W,H),interpolation=cv2.INTER_NEAREST)
def death(i):
    I=shake(flash(open1.fp('v5',(min(i,501)-450)/30*.36),.7*max(0,1-(i-450)/5),(190,20,20)),(i-450)/30,22,.3)
    if i>=491:                                           # Respawn lights up, then is pressed
        f=open1.FP['v5'];y0,y1,x0,x1=BTN;r=I[y0:y1,x0:x1].astype('f4');r=r*(1.45 if i<497 else .9)+(28 if i<497 else 0);I[y0:y1,x0:x1]=np.clip(r,0,255);cv2.rectangle(I,(x0,y0),(x1-1,y1-1),(255,255,255),4)
    return I
BTN=(636,738,452,1469)
def frame(i):
    if i<500:
        I=death(i) if i>=491 else rd(S+f'opening/o1c/{i:05d}.jpg')
        if not BLANK:I=subs.caption(I,i)
    elif i<510:
        if i<505:I=pix(caption5(death(i),i),(8,16,32,64,120)[i-500])
        else:I=pix(caps(pic(i),i),(120,64,32,16,8)[i-505])
        I=flash(I,(.05,.12,.25,.45,.7,.6,.35,.18,.08,.02)[i-500])
    else:I=caps(base2(i),i)
    return I
def caption5(I,i):return I if BLANK else subs.L5(I,i)
DST=S+f'opening/o2_{LANG}{"_blank" if BLANK else ""}/'
def job(i):cv2.setNumThreads(1);cv2.imwrite(DST+f'{i:05d}.png',frame(i),[cv2.IMWRITE_PNG_COMPRESSION,1]);return i
if __name__=='__main__':
    if sys.argv[1]=='grab':grab();sys.exit()
    if sys.argv[1]=='info':print(LANG,END,END/30,AT,P1,P2);sys.exit()
    os.makedirs(DST,exist_ok=True);J=[int(x) for x in sys.argv[2:]] if sys.argv[1]=='-' else range(*map(int,sys.argv[1:4]))
    with mp.Pool(int(os.environ.get('NP','3'))) as p:list(p.imap_unordered(job,J,chunksize=4))
