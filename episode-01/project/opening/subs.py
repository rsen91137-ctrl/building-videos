# captions, one language per film, in Minecraft's own pixel fonts, every line animated with the action
import sys,os,pickle,subprocess
sys.path.insert(0,__import__('os').path.abspath(__file__+'/../../opening'))
from ov import *
import lines as LN
LANG=os.environ.get('LANG_','zh');TX=LN.TEXT[LANG];TM=LN.times(LANG);ZH=LANG=='zh'
U=pickle.load(open(S+'opening/data/uni.pkl','rb'))
def glyph(c):
    if ord(c)<128:
        if c==' ':return np.zeros((8,4),'u1')
        g=np.pad(bits(c),((0,0),(0,1))).astype('u1');return np.kron(g,np.ones((2,2),'u1')) if ZH else g        # next to Chinese the game draws Latin at double size
    if c=='§':return glyph('#')*0                    # scrambled letter (the game's own censor effect), drawn as a changing sign
    h=U[c];w=len(h)//4;return np.array([[int(x) for x in format(int(h[j*w//4:(j+1)*w//4],16),f'0{w}b')] for j in range(16)],'u1')
def gw(c,k):return glyph(c).shape[1]+k*(1+(c in'mwMW' and not ZH))                     # width of a letter, k=1 bold
C_={}
def spr(c,s,col,bold=False,depth=.55):
    """one character as a pixel block: outline, side, lit face"""
    k=(c,s,col,bold)
    if k in C_:return C_[k]
    g=glyph(c);g=np.pad(g,((0,0),(0,1)));
    if bold and c in'mwMW' and not ZH:                # the game's way of making bold (the letter twice, one pixel apart) closes the gaps of m and w: "mine" read "nine"
        a,b_,m,d_,e=g[:,:5].T;g=np.stack([a,a,b_,m,d_,d_|e,e,e*0],1)
    elif bold:g=np.maximum(g,np.roll(g,1,1))
    zh=ord(c)>=128;b=np.repeat(np.repeat(g,s,0),s,1);d=max(2,int(round(s*(1.0 if zh else .8)*depth*1.6)));o=max(3,int(s*(.95 if zh else .75)));h,w=b.shape;b=np.pad(b,o+d);side=b.copy()
    for q in range(1,d+1):side|=np.roll(np.roll(b,q,0),q,1)
    rgb=np.array(col[::-1],'f4');M=np.zeros((*b.shape,4),'f4');M[cv2.dilate(side,np.ones((2*o+1,2*o+1),'u1'))>0]=(20,15,12,255);M[side>0]=(*(rgb*.42),255)
    sh=np.ones(b.shape[0]);sh[o+d:o+d+h]=np.linspace(1.05,.84,h);f=b>0;M[f]=np.concatenate([np.clip(rgb*sh[:,None],0,255),np.full((len(sh),1),255.)],1)[np.where(f)[0]];C_[k]=M;return M
WHITE=(250,250,250);GOLD=(255,205,60);STONE=(205,210,220);TORCH=(255,170,70);LEAF=(125,230,95);SAND=(250,212,130);RED=(255,70,60);PALE=(225,205,210)
def width(m,s=1):
    t,k=LN.parse(m);return sum(gw(c,k[j]) for j,c in enumerate(t))*s
def fit(m,w,cap):return min(cap,int(w//width(m)))
def line(m,s,cx,cy,col,base=(250,250,250)):
    """-> [(char, x, y, colour, bold, index)] on one row"""
    t,k=LN.parse(m);x=cx-width(m,s)/2;o=[]
    for j,c in enumerate(t):
        a=gw(c,k[j])*s;o.append((c,x+a/2,cy,col if k[j] else base,k[j],j));x+=a
    return o
clamp=fx.clamp;sm=fx.smooth;rng=np.random.default_rng(3);RND=rng.uniform(-1,1,(200,3))
FRAME=[0]
def draw(img,L,s,st):
    """st(j) -> dx,dy,scale,deg,alpha,colour override"""
    for c,x,y,col,b,j in L:
        if c==' ':continue
        if c=='§':c='#$%&@*?!'[(FRAME[0]//2*5+j*3+(FRAME[0]//2)**2)%8]
        r=st(j)
        if r is None:continue
        dx,dy,sc,dg,al,ov=(*r,None)[:6]
        if al>0 and sc>.01:img=put(img,spr(c,s,ov or col,b),x+dx,y+dy,sc,dg,al)
    return img
def pop(i,t0,dur=6,over=1.):   # 0 -> 1 with overshoot
    return 0. if i<t0 else fx.back(clamp((i-t0+1)/dur),1.70158*over)
def wc(L,m):
    # x offset of every character from the middle of its own word, so that English words grow as one piece
    if ZH:return [0]*len(L)
    u=LN.units(LN.parse(m)[0],LANG);o=[]
    for j in range(len(L)):
        g=[L[q][1] for q in range(len(L)) if u[q]==u[j] and L[q][0]!=' '];o.append(L[j][1]-(min(g)+max(g))/2 if g else 0)
    return o
# ---- 1  the question: big, beside Steve; characters jump in, the idea flash blows them away
AS=[fit(m,945,c) for m,c in zip(TX['ask'],(6,7) if ZH else (10,10))];AS=AS if ZH else [min(AS)]*2
A=[line(m,s,1405,y,GOLD) for m,s,y in zip(TX['ask'],AS,(285,430) if ZH else (290,420))]
A[0]=[(c,x,y,LEAF if b and ZH else col,b,j) for c,x,y,col,b,j in A[0]]
WX=[wc(L,m) for L,m in zip(A,TX['ask'])]
def L1(img,i):
    def fly(j,x,y,k):
        u=(i-74-k*.4)/9
        if u<=0:return 0,0,1,0,1
        u=min(1.2,u);a=RND[j+k*31];return (x-690)*.9*u**1.5+a[0]*60*u,(y-560)*.8*u**1.5+a[1]*90*u-40*u,1+.5*u,a[2]*70*u,1-clamp((u-.45)/.5)
    for k,L in enumerate(A):
        wx=WX[k]
        tl,_=LN.parse(TX['ask'][k]);last=min((q[5] for q in L if q[4] and all(w[4] for w in L[q[5]:])),default=99)
        def f(j):
            t=TM['ask'][k][j];p=pop(i,t)
            if p<=0:return None
            e=fly(j,L[j][1],L[j][2],k);hop=-26*np.sin(np.pi*clamp((i-t)/8));w=9*np.sin((i-t)*.33) if k==1 and j>=last and i>t+8 and (ZH or tl[j]=='?') else 0
            return e[0]+wx[j]*(p-1),e[1]+hop*.6+(1-min(1,p))*50,p*e[2],e[3]+w,e[4]
        img=draw(img,L,AS[k],f)
    return img
YC=950
# ---- 2  cave: drops like stone blocks, jumps at each crack, crumbles when the block breaks
CB=7 if ZH else 9
s2=fit(TX['cave'],1500,CB);B=line(TX['cave'],s2,960,YC,TORCH,STONE)
def fall(i,t0,j,k=0):
    u=(i-t0-abs(RND[j+k][0])*4)/11
    if u<=0:return 0,0,1,0,1
    a=RND[j+7+k];return a[0]*80*u,-70*u+330*u*u,1-.25*min(1,u),a[2]*110*u,1-clamp((u-.6)/.4)
def L2(img,i):
    hit=sum(np.exp(-(i-t)/2.2)*(i>=t) for t in(117,119,121,123))
    def f(j):
        t=TM['cave'][j];u=clamp((i-t+1)/5)
        if i<t:return None
        d=-240*(1-u*u) if u<1 else -14*np.sin(np.pi*clamp((i-t-4)/5));e=fall(i,146,j);a=RND[j+(i%9)]
        return e[0]+a[0]*9*hit,e[1]+d+a[1]*9*hit,e[2],e[3]+a[2]*5*hit,e[4]*min(1,(i-t+1)/2)
    return draw(img,B,s2,f)
# ---- 3  jungle: grows out of the ground; the axe chops the line in two
s3=fit(TX['jungle'],1500,CB);D=line(TX['jungle'],s3,960,YC,LEAF)
WD=wc(D,TX['jungle'])
def L3(img,i):
    c=262
    if i>=c+12:return img
    def f(j):
        p=pop(i,TM['jungle'][j],7,1.6)
        if p<=0:return None
        j2=i-236;kick=18*np.exp(-j2/2.5)*np.cos(j2*2) if j2>=0 else 0
        return kick+WD[j]*(p-1),(1-min(1,p))*70,p,4*np.sin(i*.22+j*.8)*.8,1
    if i<c:return draw(img,D,s3,f)
    u=(i-c+1)/12;k=img.shape[1]/W;h,w=img.shape[:2];key=np.full_like(img,(255,0,255));I=draw(key.copy(),D,s3,f);mk=(np.abs(I.astype(int)-key).max(2)>40).astype('f4');yy,xx=np.mgrid[0:h,0:w].astype('f4');dd=(xx-960*k)+(yy-YC*k)*.35;o=img.astype('f4')
    for sg in(-1,1):
        m=mk*(dd*sg>0);T=cv2.getRotationMatrix2D((960*k+sg*150*k,YC*k),-sg*26*u*u,1);T[:,2]+=(sg*(30*u+190*u*u)*k,(-30*u+300*u*u)*k);Q=cv2.warpAffine(I,T,(w,h));q=cv2.warpAffine(m,T,(w,h))[...,None]*(1-clamp((u-.65)/.35));o=o*(1-q)+Q*q
    if u<.4:g=np.exp(-(dd/(7*k))**2)*(abs(yy-YC*k)<85*k)*(1-u/.4);o+=g[...,None]*255
    return np.clip(o,0,255).astype('u1')
# ---- 4  village: "or..." dot by dot, then the slam; red and knocked up with every hit on the villager
V=TX['village'];gap=2 if ZH else 5;s4=min(CB,int(1560//(width(V[0])+gap+width(V[1]))));w1,w2=width(V[0],s4),width(V[1],s4);x0=960-(w1+gap*s4+w2)/2
E1=line(V[0],s4,x0+w1/2,YC,SAND);EC=x0+w1+gap*s4+w2/2;E2=line(V[1],s4,EC,YC,SAND)
def L4(img,i):
    tint=lambda c:tuple(int(a*(1-r)+b*r) for a,b in zip(c,RED));H=[(i-t) for t in(370,389) if 0<=i-t<9];r=max([1-h/9 for h in H],default=0);r=round(r*4)/4;kn=sum(-46*np.sin(np.pi*clamp((h+1)/9)) for h in H)
    def wrap(f,L,k):
        def g(j):
            v=f(j)
            if v is None:return None
            e=fall(i,400,j,k);a=RND[(j+k+i)%80];return v[0]+e[0]+a[0]*8*r,v[1]+e[1]+kn*(1+.25*RND[j+k][1]),v[2]*e[2],v[3]+e[3]+RND[j+k][2]*10*(kn/-46 if kn else 0),v[4]*e[4],tint(L[j][3]) if r else None
        return g
    def p1(j):
        p=pop(i,TM['village'][0][j],5);return None if p<=0 else (0,(1-min(1,p))*30,p,0,1)
    def slam(j):
        if i<348:return None
        u=clamp((i-348+1)/5);q=np.exp(-(i-352)/3)*np.cos((i-352)*2.1)*12 if i>=352 else 0;s=1+max(.45,min(1.6,1900/w2-1))*(1-u)**2;return (E2[j][1]-EC)*(s-1),q,s,0,min(1,(i-347)/2)
    return draw(draw(img,E1,s4,wrap(p1,E1,0)),E2,s4,wrap(slam,E2,30))
# ---- 5  after the death screen: typed slowly, trembling
s5=fit(TX['end'],1100,CB);G5=line(TX['end'],s5,960,YC+8,PALE,PALE)
def L5(img,i):
    f=lambda j:None if i<TM['end'][j] else (RND[(j*3+i//2)%80][0]*2.2,RND[(j*5+i//2)%80][1]*2.2,1+.35*(1-clamp((i-TM['end'][j]+1)/3)),0,1)
    return draw(img,G5,s5,f)
LINES=[(9,88,L1),(92,162,L2),(212,275,L3),(331,416,L4),(459,502,L5)]
def caption(img,i):
    for a,b,f in LINES:
        if a<=i<b:img=f(img,i)
    return img
SRC=S+'opening/o1c/';DST=S+f'opening/o1_{LANG}/'
def job(i):
    cv2.setNumThreads(1);I=cv2.imread(SRC+f'{i:05d}.jpg');cv2.imwrite(DST+f'{i:05d}.png',caption(I,i),[cv2.IMWRITE_PNG_COMPRESSION,1]);return i
if __name__=='__main__':
    import multiprocessing as mp;os.makedirs(DST,exist_ok=True)
    L=[int(x) for x in sys.argv[2:]] if sys.argv[1]=='-' else range(*map(int,sys.argv[1:4]))
    with mp.Pool(int(os.environ.get('NP','4'))) as p:list(p.imap_unordered(job,L,chunksize=4))
