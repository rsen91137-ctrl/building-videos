"""what is written on the picture of act 4: small, in the game's own font, where the recording is empty (upper left, upper middle). Every kind has one job.
python3 lay.py OUT.jpg [PICTURE] : a sheet of them. tex/ = small pictures out of the game's own jar (not in the repository)"""
import sys,os;sys.path[:0]=[os.path.abspath(__file__+'/../../opening')]
import numpy as np,cv2,ov
from functools import lru_cache
W,H=1920,1080;Z=os.path.dirname(os.path.abspath(__file__))+'/';NN=cv2.INTER_NEAREST;AM,TE=(255,178,84),(110,235,225);WHITE=(255,255,255);GREY=(170,170,170);YEL=(255,255,85);GRN=(85,255,85);RED=(255,85,85)
clamp=lambda x,a=0.,b=1.:max(a,min(b,x));sm=lambda x:clamp(x)**2*(3-2*clamp(x))
def back(u,k=1.7):u=clamp(u)-1;return u*u*((k+1)*u+k)+1
def over(I,A,x,y,al=1.,sc=1.):
    """A (BGRA) with its upper left corner at x,y ; sc grows from the middle"""
    if al<=.003:return I
    h,w=A.shape[:2];return ov.put(I,A.astype('f4'),x+w/2,y+h/2,sc,0,al)
@lru_cache(None)
def tex(n,k=4,frame=0):
    a=cv2.imread(Z+f'tex/{n}.png',-1)
    if a.ndim==2:a=cv2.cvtColor(a,cv2.COLOR_GRAY2BGRA)
    if a.dtype==np.uint16:a=(a//257).astype('u1')
    if a.shape[2]==3:a=np.dstack([a,np.full(a.shape[:2],255,'u1')])
    w=a.shape[1]
    if a.shape[0]>w and n.startswith('fire'):a=a[w*frame:w*frame+w]
    return cv2.resize(a,None,fx=k,fy=k,interpolation=NN)
@lru_cache(None)
def steve(k=4):
    s=cv2.imread(Z+'tex/steve.png',-1);a=s[8:16,8:16].copy();b=s[8:16,40:48];m=b[...,3:]>0;a=np.where(m,b,a);a[...,3]=255;a=np.pad(a,((0,0),(0,0),(0,0)));return cv2.resize(a,None,fx=2*k,fy=2*k,interpolation=NN)
@lru_cache(512)
def wr(t,s=3,c=WHITE,shade=True):
    """one row in the game's font with its own hard shadow"""
    b=np.repeat(np.repeat(ov.bits(t),s,0),s,1);h,w=b.shape;I=np.zeros((h+s,w+s,4),'u1')
    if shade:q=np.zeros((h+s,w+s),bool);q[s:,s:]=b;I[q]=(*[int(v*.25) for v in c[::-1]],255)
    I[:h,:w][b]=(*c[::-1],255);return I
wid=lambda t,s:ov.bits(t).shape[1]*s
def paste(P,A,x,y):
    h,w=A.shape[:2];r=P[y:y+h,x:x+w];a=A[:r.shape[0],:r.shape[1],3:]/255.;q=r[...,3:]/255.;o=a+q*(1-a);r[...,:3]=(A[:r.shape[0],:r.shape[1],:3]*a+r[...,:3]*q*(1-a))/np.maximum(o,1e-4);r[...,3:]=255*o
@lru_cache(64)
def tip(w,h,k=3):
    """the box of the game's own item description: nearly black, a thin violet frame that gets darker"""
    I=np.zeros((h,w,4),'u1');I[:,k:-k]=(16,0,16,236);I[k:-k]=(16,0,16,236);y=np.linspace(0,1,h)[:,None];c=np.array((255,0,80))*(1-y)+np.array((127,0,40))*y;c=(c*.72+np.array((16,0,16))*.28)
    for x in(k,w-2*k):I[k:-k,x:x+k,:3]=c[k:-k,None]
    I[k:2*k,k:-k,:3]=c[k];I[-2*k:-k,k:-k,:3]=c[-k-1];return I
X0,Y0=44,44
def slide(d,n,a=8,b=8):
    """comes in from the left, goes out the same way: share of the way, 0 away .. 1 there"""
    return sm(d/a)*(1-sm((d-n+b)/b))
# --- what a thing is made of
@lru_cache(64)
def _card(icon,title,rows):
    R=[(title,WHITE,3)]+[(r,GREY,2) for r in rows];w=max(wid(t,s) for t,_,s in R);h=sum(8*s+8 for _,_,s in R)+4;A=tip(w+150,max(h+30,110)).copy();P=np.zeros_like(A);i=tex(icon,5) if icon!='steve' else steve(5)
    paste(A,i,24,(A.shape[0]-i.shape[0])//2);y=(A.shape[0]-h)//2+3
    for t,c,s in R:paste(A,wr(t,s,c),122,y);y+=8*s+10
    return A
def card(I,d,n,icon,title,rows):
    if not 0<=d<n:return I
    A=_card(icon,title,tuple(rows));u=slide(d,n);return over(I,A,X0-(1-u)*(A.shape[1]+X0+10),Y0,1)
# --- HEADS BURNED
def tally(I,d,n,rows,hop=99):
    """rows = ((picture, words, number), ...) ; hop = pictures since the number moved"""
    if not 0<=d<n:return I
    u=slide(d,n);y=Y0
    for ic,t,v in rows:
        A=steve(3) if ic=='steve' else tex(ic,3);x=X0-(1-u)*520;I=over(I,A,x,y);I=over(I,wr(t,3),x+62,y+12);z=1+.35*max(0,1-hop/5)*(rows[-1][1]==t);I=over(I,wr(str(v),4,YEL),x+62+wid(t,3)+20,y+8,1,z);y+=62
    return I
# --- the score of a fight
def score(I,d,n,me,fr,lit=None,age=99):
    """two lamps as on a fencing floor: the side that hits lights up"""
    if not 0<=d<n:return I
    u=slide(d,n);y=26-(1-u)*130;cx=W/2;k=max(0,1-age/9)
    for s,(who,v,c) in((-1,('ME',me,AM)),(1,('HIM',fr,TE))):
        on=k if lit==who else 0;B=np.zeros((74,210,4),'u1');B[...,3]=205;B[...,:3]=(22,20,19);col=np.array(c[::-1]);B[-10:,:,:3]=(col*(.30+.70*on)).astype('u1');I=over(I,B,cx+(6 if s>0 else -216),y)
        a=wr(who,3,c);b=wr(str(v),6);I=over(I,a,cx+(24 if s>0 else -24-a.shape[1]),y+20);I=over(I,b,cx+(198-b.shape[1] if s>0 else -198),y+9,1,1+.22*on)
    return I
# --- the debug screen: what the stick changed
def debug(I,d,n,flip=14):
    if not 0<=d<n:return I
    on=d>=flip;R=[('Targeted Block: 48, 40, 15',WHITE,''),('minecraft:waxed_lightning_rod',WHITE,''),('facing: ',WHITE,'down'),('powered: ',WHITE,'true' if on else 'false'),('waterlogged: ',WHITE,'false')];s=4;y=300
    for j,(t,c,v) in enumerate(R):
        if d<j*1.5:break
        w=wid(t+v,s) if v else wid(t,s);x=W-60-w;B=np.zeros((8*s+8,w+14,4),'u1');B[...,:3]=80;B[...,3]=150;I=over(I,B,x-7,y-4);I=over(I,wr(t,s,c,False) if v=='' else wr(t,s,c,False),x,y)
        if v:k=(GRN if v=='true' else RED if v=='false' else WHITE);z=1+.5*max(0,1-(d-flip)/6) if on and t.startswith('pow') else 1;I=over(I,wr(v,s,k,False),x+wid(t,s)+s,y,1,z)
        y+=8*s+8
    return I
# --- five against 255
def bars(I,d,n,t2=40,t3=70):
    """the best there is in the game: 5. This one: out of the picture"""
    if not 0<=d<n:return I
    k=sm(d/6)*(1-sm((d-n+6)/6));B=np.zeros((H,560,4),'u1');B[...,:3]=(20,16,16);B[...,3]=170;x0=70;I=over(I,B,x0-(1-k)*700,0,1);x=x0-(1-k)*700;base=880;px=15
    for j,(t,v,c,a) in enumerate((('MAX',5,GREY,4),('THIS ONE',255,RED,t2))):
        if d<a:continue
        h=v*px*(sm((d-a)/8) if j==0 else sm((d-a)/22));X=x+80+j*230;h=int(min(h,base+20));P=np.zeros((max(1,h),150,4),'u1');P[...,:3]=c[::-1];P[...,3]=255;P[:,:12,:3]=np.minimum(255,P[:,:12,:3].astype(int)+40);P[:,-12:,:3]=(P[:,-12:,:3]*.7).astype('u1');I=over(I,P,X,base-h);w=wr(t,3);I=over(I,w,X+75-w.shape[1]/2,base+18)
        if j==0 or d>=t3:b=wr(str(v),6,WHITE);I=over(I,b,X+75-b.shape[1]/2,base-h-66 if j==0 else 420,1,back((d-(a+6 if j==0 else t3))/6))
    return I
# --- names over heads
def tags(I,d,n,T):
    """T = ((words, x, y, first picture), ...) like the name over a player"""
    for t,x,y,a in T:
        if a<=d<n:w=wid(t,3);B=np.zeros((40,w+20,4),'u1');B[...,3]=120;k=back((d-a)/6,2.5);I=ov.put(I,B.astype('f4'),x,y,k);I=ov.put(I,wr(t,3,WHITE,False).astype('f4'),x+1,y+2,k)
    return I
# --- a small line with a picture before it: clock, number of guests, floor, thousand buttons
def line(I,d,n,icon,t,v,c=YEL,z=1.,x=X0,y=Y0):
    if not 0<=d<n:return I
    u=slide(d,n);x=x-(1-u)*700
    if icon:I=over(I,steve(3) if icon=='steve' else tex(icon,3),x,y)
    x+=62 if icon else 0;I=over(I,wr(t,3),x,y+12);return over(I,wr(v,4,c),x+wid(t,3)+20,y+8,1,z)
def lift(I,d,n,y_,up=True):
    """the number over the door of the lift"""
    if not 0<=d<n:return I
    u=slide(d,n,6,6);B=np.zeros((92,250,4),'u1');B[...,:3]=(18,16,16);B[...,3]=225;B[:6]=B[-6:]=(110,110,110,255);B[:,:6]=B[:,-6:]=(110,110,110,255);Y=18-(1-u)*130;I=over(I,B,W/2-125,Y);o=(60,150,255)
    t=f'{y_:+d}'.replace('+','');a=wr(t,7,o[::-1],False);I=over(I,a,W/2+95-a.shape[1],Y+20)
    k=int(d//5)%3;P=np.zeros((7,7),bool)
    for r in range(4):P[r,3-r:4+r]=1
    P[4:,2:5]=1;A=np.zeros((7,7,4),'u1');A[P]=(*o,255);return over(I,cv2.resize(A,None,fx=7,fy=7,interpolation=NN),W/2-98,Y+20-2*k)
def show(I,d,n,a='COOKING WITH ME',b='Today: heads'):
    """he thinks he is on television"""
    if not 0<=d<n:return I
    u=slide(d,n,10,8);w=max(wid(a,5),wid(b,3))+70;B=np.zeros((74,w,4),'u1');B[...,:3]=(40,70,200);B[...,3]=235;C=np.zeros((46,int(w*.72),4),'u1');C[...,:3]=(245,245,245);C[...,3]=240;y=806;x=70-(1-u)*(w+90);I=over(I,B,x,y);I=over(I,wr(a,5),x+34,y+16)
    v=sm((d-8)/8)*(1-sm((d-n+10)/8));I=over(I,C,70-(1-v)*(w+90),y+74);return over(I,wr(b,3,(40,40,40),False),70-(1-v)*(w+90)+34,y+86)
def place(I,d,n,t,x,y,s=3,c=WHITE):
    """a name that lies in the picture, quiet: comes and goes"""
    if not 0<=d<n:return I
    a=min(sm(d/12),1-sm((d-n+12)/12));A=ov.text(t,s,c);return ov.put(I,A,x,y,1,0,a)
# --- the last page: the game's own statistics
def stats(d,R):
    I=np.zeros((H,W,3),'u1');s=5;y=250
    for j,(t,v,a) in enumerate(R):
        if d<a:break
        u=clamp((d-a)/max(6,min(20,v)));A=wr(t,s);I=over(I,A,420,y,sm((d-a)/4));b=wr(str(int(round(v*u))),s,YEL);I=over(I,b,1500-b.shape[1],y,sm((d-a)/4),1+.3*max(0,1-abs(d-a-max(6,min(20,v)))/4));y+=112
    return I
def fitbox(A):return A
def sheet(out,src=None):
    B=cv2.resize(cv2.imread(src),(W,H)) if src else np.full((H,W,3),110,'u1');L=[card(B,30,90,'tripwire_hook','Lamp',('Oak Fence','4 Tripwire Hooks')),tally(B,30,90,(('steve','HEADS BURNED',28),),2),score(B,30,90,3,5,'ME',1),debug(B,40,90),bars(B,85,140),tags(B,40,90,(('Doug',500,500,2),('other Doug',900,420,10),('Karen',1300,470,18))),line(B,30,90,'clock_00','SINCE YOU ORDERED','27:47'),lift(B,30,90,-9),show(B,40,120),stats(90,(('Heads Burned',51,0),('Signs Burned',1,10),('Customers',9,20),('Salad Bites',10,30),('Landlords',2,40)))]
    L+=[B*0]*(-len(L)%3);S=[cv2.resize(x,(800,450),interpolation=cv2.INTER_AREA) for x in L];cv2.imwrite(out,np.vstack([np.hstack(S[i:i+3]) for i in range(0,len(S),3)]),[1,90])
if __name__=='__main__':sheet(*sys.argv[1:3])
