# where time is skipped the cut is an event of its own: the page turns, the picture is pulled out, fades out, breaks, is chopped in two, or is built up block by block.
# A = last picture before the skip (stands still), B = the new one (runs). p goes 0..1. All of them work on any width: in the split screen only my side does it.
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from tm import *;import cv2,ov
sm,clamp=fx.smooth,fx.clamp
def page(A,B,p,side=1):
    """a page of a book: comes off at the lower corner, rolls over and is gone. side 1 turns to the left, -1 to the right"""
    if side<0:return page(A[:,::-1].copy(),B[:,::-1].copy(),p)[:,::-1].copy()
    h,w=A.shape[:2];a=np.radians(24-14*p);n=np.array([np.cos(a),np.sin(a)],'f4');r=h*.115;Y,X=np.mgrid[0:h,0:w].astype('f4');r=np.float32(r);U=X*n[0]+Y*n[1];hi=w*n[0]+h*n[1];e=p*p*(3-2*p)*.55+p*.45;L=np.float32(hi+r*.2-(hi+r*1.6)*e)
    d=U-L;o=B.astype('f4');sh=np.clip(1-(d-r*.6)/(h*.16),0,1)*(d>0);o*=(1-.55*sh*sh)[...,None]                                                  # shadow on the page below
    flat=d<=0;c=np.clip(d/r,0,1);low=r*np.arcsin(c);up=r*(np.pi-np.arcsin(c));roll=(d>0)&(d<r)
    def take(I,s):                                                                      # the point of the paper that lies s behind the fold
        k=s-d;x,y=X+k*n[0],Y+k*n[1];return cv2.remap(I,x.astype('f4'),y.astype('f4'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).astype('f4'),((x>=0)&(x<w)&(y>=0)&(y<h))
    F,m=take(A,np.where(flat,d,low));k=((flat|roll)&m)[...,None];o=np.where(k,F*(1-.45*c**2*roll)[...,None],o)
    s=np.where(flat,np.pi*r-d,up);k=s-d;x,y=X+k*n[0],Y+k*n[1];m=(flat|roll)&(x>=0)&(x<w)&(y>=0)&(y<h)
    if m.any():                                                                         # its back: map paper, the picture shines through a little
        G=cv2.remap(cv2.blur(A,(9,9)),x.astype('f4'),y.astype('f4'),cv2.INTER_LINEAR).astype('f4');P=np.array((150,196,222),'f4')*(.90+.10*np.sin(np.floor(x/14)*12.9+np.floor(y/14)*78.2))[...,None];q=.72*P+.28*G
        lt=np.where(flat,1-.22*np.exp(d/(r*1.1)),.66+.42*np.sin(np.pi*np.clip(c,0,1)*.9));q*=lt[...,None]
        ms=cv2.GaussianBlur(m.astype('f4'),(0,0),h*.012);o*=(1-.38*ms*(1-m))[...,None];o=np.where(m[...,None],q,o)
    return np.clip(o,0,255).astype('u1')
def pull(A,B,p,side=-1):
    """the picture comes loose, becomes a photo and is pulled out of the stack"""
    h,w=A.shape[:2];u=sm(p/.38);v=clamp((p-.34)/.66)**2.1;s=1-.15*u;b=int(h*.016);C=cv2.copyMakeBorder(A,b,b,b,b,cv2.BORDER_CONSTANT,value=(240,244,246));cw,ch=w+2*b,h+2*b
    o=B.astype('f4')*(.50+.50*sm((p-.25)/.6));M=cv2.getRotationMatrix2D((cw/2,ch/2),-side*(-3.2*u-9*v),s);M[0,2]+=w/2-cw/2+side*v*w*1.25;M[1,2]+=h/2-ch/2-v*h*.10
    k=np.ones((ch,cw),'f4');m=cv2.warpAffine(k,M,(w,h),flags=cv2.INTER_LINEAR);I=cv2.warpAffine(C,M,(w,h),flags=cv2.INTER_LINEAR);t=cv2.resize(cv2.GaussianBlur(cv2.resize(m,(w//4,h//4)),(0,0),h*.007),(w,h));t=np.roll(np.roll(t,int(h*.016),0),int(-side*h*.012),1)
    o*=(1-.6*t*min(1,u*2))[...,None];return np.clip(o*(1-m[...,None])+I.astype('f4')*m[...,None],0,255).astype('u1')
def fade(A,B,p):
    """out to black and in again: time has passed"""
    k=1-sm(p/.46) if p<.5 else sm((p-.52)/.48);return np.clip((A if p<.5 else B).astype('f4')*k,0,255).astype('u1')
def shatter(A,B,p,hit=(.5,.45),seed=5):
    """three blows, then the screen falls out in blocks"""
    q=.30
    if p<q:return ov.crack(A,min(9,int(p/q*3.0)*3+3),hit)
    return ov.shatter(ov.crack(A,9,hit),B,(p-q)/(1-q)*1.12,hit,max(5,round(16*A.shape[1]/1920)),9,seed)
def chop(A,B,p,deg=80,c=(.5,.5)):return ov.cut(A,B,p,deg,c,.0,1.05,4.)
def build(A,B,p,seed=3):return fx.blocks(A,B,p,16,9,(1,.45),.34,seed)
# name -> (function, frames before the cut, frames after it, what it takes)
KIND={'page':(page,4,13,dict(side=1)),'pageR':(page,4,13,dict(side=-1)),'pull':(pull,5,11,dict(side=-1)),'pullR':(pull,5,11,dict(side=1)),'fade':(fade,8,9,{}),'shatter':(shatter,7,13,{}),
'chop':(chop,3,9,dict(deg=78)),'chop2':(chop,3,9,dict(deg=104)),'chop3':(chop,3,9,dict(deg=28)),'build':(build,5,11,{})}
def run(kind,A,B,i,c):
    """picture i while the cut at frame c is under way"""
    f,a,b,k=KIND[kind];return f(A,B,(i-(c-a)+1)/(a+b+1),**k)
if __name__=='__main__':                                                                  # trans.py out.jpg A.png B.png : every kind, 6 steps
    A,B=[cv2.imread(x) for x in sys.argv[2:4]];R=[]
    for n,(f,a,b,k) in KIND.items():R.append(np.hstack([cv2.putText(cv2.resize(run(n,A,B,i,a),(480,270),interpolation=cv2.INTER_AREA),f'{n} {i}/{a+b}',(6,20),0,.6,(0,0,255),2) for i in np.linspace(0,a+b-1,6).round().astype(int)]))
    cv2.imwrite(sys.argv[1],np.vstack(R))
