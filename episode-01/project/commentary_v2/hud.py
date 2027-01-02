# the recording's own display, kept. Two things are seen to: the map sits in the strip that 16:9 cannot show, so it moves down with the edge ; the chat line with the players' names is written again with their film names
from src import *
import ov
TOP=144;MX0,MX1,MY1=1925,2293,381                                                          # map with its frame (raw pixels); a pop-up may lie over its top: 1728..2304, 0..114
CHAT=[(1156,1211,1430,1449,560,'Caveman was speared by Friend'),(1936,2003,2208,2233,665,'Caveman fell for it')]      # from, still behind the menu until, starts to fade, gone, width of the old letters, words
def mapped(I):
    """is the map open? its frame: dark line, bright line"""
    p=I[130:370,1916:1934].astype('f4').max(2).mean(0);d,b=p[10:12].mean(),p[13:15].mean();return b-d>14 and p[2:8].mean()-d>-12 and b>1.5*d
def popup(I):
    """left edge of a recipe pop-up at the top right, or None"""
    r=I[30:100,1728:2304].astype('f4');c=((r.min(2)>150)&(r.max(2)-r.min(2)<14)).mean(0);w=np.where(c>.35)[0]
    return 1728+int(w[0]) if len(w)>60 and w[-1]>555 else None
def down(I):
    if not mapped(I):return I
    x=popup(I);J=I.copy()
    if x is not None:toast(J,x)
    I=compass(J.copy());J=I.copy();J[TOP:TOP+MY1,MX0:MX1]=I[:MY1,MX0:MX1]
    if x is not None:x=max(1728,x-12);J[TOP:TOP+114,x:]=I[:114,x:]
    return J
CMP=None
def compass(I):
    """the four letters that go round the map, in English"""
    global CMP
    if CMP is None:z=np.load(V+'data/compass.npz');CMP={k:z[k] for k in 'NESW'}
    C=I[16:376,1931:2287]
    for k,t in CMP.items():
        r=cv2.matchTemplate(C,t,cv2.TM_CCOEFF_NORMED);_,v,_,(x,y)=cv2.minMaxLoc(r)
        if v<.55:continue
        p=C[y:y+16,x:x+16];p[:]=(172,46,58);b=np.repeat(np.repeat(ov.bits(k)[:7].astype(bool),2,0),2,1)[:14];h,w=b.shape;x0=(16-w)//2;q=p[1:1+h,x0:x0+w];q[b[:q.shape[0],:q.shape[1]]]=(255,245,240)
    return I
def toast(I,x):
    """the pop-up about a new recipe"""
    for y,t,c in((22,'New Recipe(s) Unlocked!',(80,0,80)),(62,'Check your recipe book',(0,0,0))):
        a=x+92;r=I[y:y+36,a:2292];r[:]=(221,221,221);b=np.repeat(np.repeat(ov.bits(t).astype(bool),4,0),4,1)
        if b.shape[1]>444:b=cv2.resize(b.astype('f4'),(444,b.shape[0]),interpolation=cv2.INTER_AREA)>.5
        q=r[2:2+b.shape[0],10:10+b.shape[1]];q[b[:q.shape[0],:q.shape[1]]]=c
    return I
def words(I,y,t,al,wd=560):
    """a chat row: old letters out, new ones in"""
    r=I[y:y+34,0:740];g=cv2.cvtColor(r,cv2.COLOR_BGR2GRAY).astype('f4');m=np.abs(g-cv2.medianBlur(g.astype('u1'),31).astype('f4'))>7;m[:,wd:]=0;m=cv2.dilate(m.astype('u1'),np.ones((7,7),'u1'));m[:,:10]=0;I=I.copy();q=cv2.inpaint(r,m,5,cv2.INPAINT_TELEA);k=m[...,None]>0;I[y:y+34,0:740]=np.where(k,cv2.GaussianBlur(q,(0,0),2),q)
    b=np.repeat(np.repeat(ov.bits(t).astype('f4'),4,0),4,1)[:32];b=cv2.resize(b,None,fx=.9,fy=.9,interpolation=cv2.INTER_AREA);h,w=b.shape
    for dx,c in((4,.25),(0,1.)):
        z=I[y+3+dx:y+3+dx+h,14+dx:14+dx+w].astype('f4');a=b[:z.shape[0],:,None]*al;I[y+3+dx:y+3+dx+h,14+dx:14+dx+w]=np.clip(z*(1-a)+255*c*a,0,255)
    return I
def chat(I,f):
    for a,m,z,b,wd,t in CHAT:
        if a<=f<=b:I=words(I,1262,t,(.62 if f<=m else 1.)*(0 if f<a+2 else 1-max(0,f-z)/(b-z)),wd)
    return I
def clean(I,f):return down(chat(I,f))
