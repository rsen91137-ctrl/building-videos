# the English opening, second cut. Same films as the first (open1.py, open2.py), new order of time, new lines, plain cuts.
#   LANG_=en python3 opening/open3.py info | sheet OUT.jpg f1 f2 a:b:step ... | FROM TO        ; ../opening/make3.sh does everything
# What changed and why: the big word names the place, the line under it is the joke (never the same thing twice) ; only the three tools cut the picture (pick breaks it, axe chops it, sword slices it) and the
# respawn turns it to blocks, all other cuts are plain ; the prize is named (the loser sleeps outside: that is how the film ends) ; his cave is only shown as a mosaic, so that its reveal in the film stays one.
import sys,os;os.environ['LANG_']='en';sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import open2 as O,open1 as P,subs
from subs import *
ME_,FR_=(255,170,70),(70,225,210);smooth=fx.smooth;FPS=30
P.FP.update(j9=('jungle',3.2,1.35,0,200,1920));P.FP['c4']=('cave',11.0,1.75,60,180,1850)
HUT=S+'opening/hut3/';HT0,HTD=137.72,2.95;O.HUT=HUT;O.NF['tR2']=100
def grab():
    keep={k:P.FP[k] for k in('j9','c4')};old=P.FP;P.FP=keep;P.grab();P.FP=old
    os.makedirs(HUT,exist_ok=True);subprocess.run(['ffmpeg','-v','error','-y','-ss',str(HT0),'-t',str(HTD),'-i',S+'../ME_cave_hut_1080p_no_music.mp4','-vf','fps=30',HUT+'%03d.png'],check=True)
# ---------------------------------------------------------------- timeline, 120 beats a minute: 15 frames are a beat, the hits lie on beats
SEG=[('ask',60),('idea',45),('sh',13),('c1',8),('c3',22),('c4',32),('jh',22),('jc',10),('j1',28),('j4',45),('vh',22),('vc',10),('v1',3),('v3',22),('v2',29),('v4',34),('v5',41),
('s1',45),('s2',38),('s3',36),('s4',48),('s5',50),('bro',44),('s6',31),('s7',14),('s8',38),('his',60),('my',84),('title',90)]
A0=dict(s1=41,s2=1,s3=33,s4=0,s5=2,bro=0,s6=0,s7=0,s8=6);AT={};t=0
for n,l in SEG:AT[n]=(t,A0.get(n,0),l);t+=l
END=t;B=lambda n:AT[n][0];Z=lambda n:AT[n][0]+AT[n][2];O.AT={n:v for n,v in AT.items() if n in A0};O.B=B;O.END=10**9
P1=B('s5')+O.HIT1-2+1;P2=B('s8')
def seg(i):
    for n,(t,a,l) in AT.items():
        if t<=i<t+l:return n,i-t
    return SEG[-1][0],SEG[-1][1]-1
asksrc=lambda k:float(np.interp(k,[0,15,60],[0,15,75]))
QA=[next(k for k in range(60) if asksrc(k)>=q) for q in(21,32,43)]                       # when the question marks pop
def mosaic(I,n=60):
    a=cv2.resize(I,(W//n,H//n),interpolation=cv2.INTER_AREA);return cv2.resize(a,(W,H),interpolation=cv2.INTER_NEAREST)
def pic(i):
    n,k=seg(i)
    if n=='ask':return P.hostfx(asksrc(k))
    if n=='idea':return P.base(75+k if k<39 else 117+k-39)
    if n=='sh':return P.base(123+k)
    if n=='c1':return P.fp('c1',(13+k)/30)
    if n=='c3':return P.R('c3',6+k,36)
    if n=='c4':return P.fp('c4',k/30*1.5)
    if n=='jh':return P.word(P.host(124+k*28/30),'jungle',k)
    if n=='jc':return P.cut(P.word(P.host(147),'jungle',30),P.fp('j9',k/30),(k+1)/11,82,(.36,.5))
    if n=='j1':return P.fp('j9',(10+k)/30)
    if n=='j4':                                                                          # the trunk is cut through and hangs there
        I=P.R('j4',min(k,29),30);a=k-11;return put(I,P.QS[1],930-240*min(1,a/17),470+150*min(1,a/17)-6*np.sin(a*.3),max(.01,P.back(a/6))*.62,-8) if a>=0 else I
    if n=='vh':return P.word(P.host(155+k*31/22),'village',k)
    if n=='vc':return P.cut(P.word(P.host(186),'village',30),P.fp('v1',k/30),(k+1)/11,-38,(.45,.5),.5,.75,0)
    if n=='v1':return P.fp('v1',(10+k)/30)
    if n=='v3':return shake(P.R('v3',8+k,30),(k-13)/30,18,.25)
    if n=='v2':                                                                          # up along him to the face, and there everything stops
        I=P.fp('v2',min(.45+k/30,.655));g=cv2.cvtColor(cv2.cvtColor(I,cv2.COLOR_BGR2GRAY),cv2.COLOR_GRAY2BGR);q=.4*smooth((k-4)/8);return np.clip(I*(1-q)+g*q,0,255).astype('u1')
    if n=='v4':return P.base(421+k) if k<29 else P.R('v4',min(32,k-1),33)
    if n=='v5':return O.death(450+k if k<28 else 489+k-28)
    if n in('s5','bro','s8'):return O.pic(i)
    if n=='s7':I=O.R('s7',k);return shake(I,(k-10)/30,30) if k>=10 else I
    if n=='his':
        I=mosaic(O.R('s9',k));w=k-3;return shake(put(I,O.BT['his'],960,470,1+.7*(1-smooth(w/5)) if w<5 else 1+.012*np.sin(w*.15),-2,min(1,(w+1)/2)),(w-3)/30,26) if w>=0 else I
    if n=='my':
        I=O.hut(k);w=k-10
        if w>=0:                                                                         # the sign drops in, then one nail gives way
            y=300-420*(1-min(1,(w+1)/6));u=max(0,w-14)/30;d=11*(1-np.exp(-u*6)*np.cos(u*15)) if w>14 else 0;I=put(I,O.BT['my'],700+d*2,y+d*5,1,d)
        return I
    if n=='title':return title(k)
    return O.R(n,A0[n]+k)
VS=36                                                                                    # frame of the title on which VS lands
def title(k):
    e=smooth(min(1,k/6))**.8 if k<6 else 1;L=O.R('tL',4+k*.78);Rr=O.R('tR2',k+2);yy,xx=np.mgrid[0:H,0:W].astype('f4');D=(xx-960)+(yy-540)*.26;m=np.clip(D+.5,0,1)[...,None];dx=int(1250*(1-e))
    if dx:L,Rr=[cv2.warpAffine(I,np.float32([[1,0,q],[0,1,0]]),(W,H),borderMode=cv2.BORDER_REPLICATE) for I,q in((L,-dx),(Rr,dx))]
    o=L*(1-m)+Rr*m;g=np.exp(-(D/60)**2);o*=(1-.35*g*(abs(D)>7))[...,None];o=np.where((abs(D)<7)[...,None],np.array([250,250,250],'f4'),o);I=np.clip(o,0,255).astype('u1')
    for n,x,t in(('ME',480,12),('FR',1440,20)):
        u=pop(k,t,6)
        if u>0:I=put(I,O.BT[n],x,905+(1-min(1,u))*90,max(.01,u),-2)
    w=k-VS+4
    if w>=0:I=put(I,O.BT['VS'],960,520,(1+2.2*(1-smooth(w/5))) if w<5 else 1+.03*np.sin((w-5)*.25),-6,min(1,(w+1)/3))
    I=shake(I,(k-6)/30,30);return shake(I,(k-VS)/30,40,.4) if k>=VS else I
# ---------------------------------------------------------------- lines: text, from (clip, first and last word), until (clip, frame), how it comes and goes, colour of the key word = who speaks (amber me, teal the friend)
T3=[('No [rent].','sh',5,13,'c3',18,'stone','fall',ME_),('No [windows].','c4',3,10,'c4',28,'pop','up',ME_),
('Great [view].','jc',5,14,'j1',24,'pop','up',ME_),("...Shouldn't that [fall]?",'j4',14,27,'j4',42,'type','fade',ME_),
('Or... a [free] house!','vh',4,16,'v3',18,'pop','fall',ME_),('...Hi.','v2',11,16,'v4',4,'type','punch',ME_),('...Not [free].','v5',7,19,'v5',35,'type','fade',ME_),
('So, today... [caves].','s1',8,22,'s1',41,'pop','up',ME_),('Best [caveman] wins.','s2',3,14,'s2',34,'clash','up',GOLD),('Loser sleeps [outside].','s3',2,13,'s3',33,'stone','fade',GOLD),
("Honestly? He's got [no chance].",'s4',5,28,'s5',O.HIT1-2,'ego','punch',ME_),('Bro! What the [§§§§] are you doing?!','bro',2,22,'bro',40,'yell','fade',RED),('...I stand by that.','s6',4,18,'s8',0,'type','punch',PALE),('Oh, [COME ON!!]','s8',5,10,'s8',29,'scream','fall',RED),
('[Spoilers].','his',25,25,'his',57,'pop','fade',FR_),("...Why isn't [mine] blurry?",'my',22,38,'my',56,'type','fade',ME_),('Nothing to [spoil].','my',61,69,'my',84,'pop','fade',FR_)]
CB=7;CAP=[]
for m,s0,a,b,s1,z,ein,eout,col in T3:
    s=fit(m,1560,CB+(2 if ein in('yell','scream') else 0));L=line(m,s,960,860 if s0=='my' else YC,col,PALE if col is PALE else WHITE);t_,_=LN.parse(m);tm=LN.spread(LN.units(t_,'en') if ein!='type' else list(range(len(t_))),B(s0)+a,B(s0)+b)
    CAP.append(dict(txt=t_,L=L,s=s,t=tm,w=wc(L,m),z=B(s1)+z,ein=ein,eout=eout,u=LN.units(t_,'en'),who='fr' if col is FR_ else 'me'))
O.CAP=CAP;O.RND=np.concatenate([O.RND]*3)                                              # more lines than the first cut had
@__import__('functools').lru_cache(2)
def face(w):
    """who speaks, when he is not in the picture. The friend's face is painted on the back of his head"""
    a=cv2.imread(S+f'../../toolkit/skin/{"me" if w=="me" else "friend"}.png',-1).astype('f4');b=a[8:16,8:16,:3] if w=='me' else a[8:16,24:32,:3]
    if w=='me':q=a[8:16,40:48];b=b*(1-q[...,3:]/255)+q[...,:3]*q[...,3:]/255
    o=np.zeros((10,10,4),'f4');o[...,3]=255;o[...,:3]=(24,20,18);o[1:9,1:9,:3]=b;return cv2.resize(o,None,fx=9,fy=9,interpolation=cv2.INTER_NEAREST)
def caption(I,i):
    if i<=B('idea')+14:I=subs.L1(I,asksrc(i) if i<60 else 75+i-60)
    I=O.caps(I,i)
    for c in CAP:
        t0,z=min(c['t']),c['z']
        if c['t'][0]>=B('his') and t0<=i<z+4:I=put(I,face(c['who']),min(l[1] for l in c['L'])-98,c['L'][0][2],pop(i,t0-1,6),0,1-clamp((i-z)/4))
    return I
J=B('s1')                                                                                # Respawn: the picture turns to blocks and back
def frame(i):
    if J-5<=i<J+5:k=i-J+5;return O.pix(caption(pic(i),i),(8,16,32,64,120,120,64,32,16,8)[k])
    I=pic(i);c=B('title')
    if c<=i<c+6:                                                                         # the two halves slam in over my cave
        k=i-c;A=pic(c-1);e=smooth(min(1,k/6))**.8;dx=1250*(1-e);yy,xx=np.mgrid[0:H,0:W].astype('f4');D=(xx-960)+(yy-540)*.26;m=((D<-dx)|(D>dx)).astype('f4')[...,None];I=(A*(1-m)+I*m).astype('u1')
    I=caption(I,i);return (I*max(0.,(END-1-i)/7)).astype('u1') if i>END-8 else I
if __name__=='__main__':
    a=sys.argv[1:]
    if a[0]=='grab':grab()
    elif a[0]=='info':
        for n,(t,_,l) in AT.items():print(f'{n:6s}{t:5d}{t/30:7.2f} s  {l:3d}  beat {t/15:.2f}')
        print(END,END/30,'s; punches',P1/15,P2/15)
    elif a[0]=='sheet':
        L=[]
        for q in a[2:]:q=list(map(int,q.split(':')));L+=list(range(*q)) if len(q)>1 else q
        def one(i):cv2.setNumThreads(1);return cv2.putText(cv2.resize(frame(i),(480,270),interpolation=cv2.INTER_AREA),f'{i} {seg(i)[0]}+{seg(i)[1]}',(6,18),0,.5,(0,0,255),1)
        from multiprocessing import Pool
        with Pool(4) as p:X=p.map(one,L,1)
        while len(X)%5:X.append(X[0]*0)
        cv2.imwrite(a[1],np.vstack([np.hstack(X[k:k+5]) for k in range(0,len(X),5)]))
    else:                                                                                # raw pictures to stdout
        cv2.setNumThreads(1)
        for i in range(int(a[0]),min(int(a[1]),END)):sys.stdout.buffer.write(frame(i).tobytes())
