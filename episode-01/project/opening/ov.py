import cv2,numpy as np,sys
from PIL import Image,ImageDraw,ImageFont
S=__import__('os').path.abspath(__file__+'/../..')+'/';sys.path.insert(0,__import__('os').path.abspath(__file__+'/../../../../.claude/skills/video-effects/scripts'))
import fx
W,H=1920,1080;AS=np.array(Image.open(S+'opening/tex/ascii.png').convert('RGBA'))[...,3]>0
def bits(t):
    o=[]
    for c in t:
        g=AS[ord(c)//16*8:ord(c)//16*8+8,ord(c)%16*8:ord(c)%16*8+8]
        if c==' ':o.append(np.zeros((8,3),bool));continue
        w=np.where(g.any(0))[0].max()+1;o.append(np.pad(g[:,:w],((0,0),(0,1))))
    return np.concatenate(o,1)[:,:-1]
def text(t,s,col=(255,255,255),depth=.9):
    """Minecraft font: outline, thin extrusion, bright face. RGBA (BGR order), s px per font pixel"""
    b=np.repeat(np.repeat(bits(t),s,0),s,1).astype('u1');d=int(round(depth*s));o=max(3,int(s*.55));h,w=b.shape;b=np.pad(b,o+d);col=np.array(col[::-1],'f4');M=np.zeros((*b.shape,4),'f4');side=b.copy()
    for k in range(1,d+1):side|=np.roll(np.roll(b,k,0),k,1)
    M[cv2.dilate(side,np.ones((2*o+1,2*o+1),'u1'))>0]=(20,15,12,255);M[side>0]=(*(col*.45),255);sh=np.ones(b.shape[0]);sh[o+d:o+d+h]=np.linspace(1.04,.86,h);f=b>0;M[f]=np.concatenate([np.clip(col*sh[:,None],0,255),np.full((len(sh),1),255.)],1)[np.where(f)[0]];return M
def put(img,sp,cx,cy,sc=1.,deg=0.,al=1.):
    """sprite centred at cx,cy (pixels of a 1920 frame)"""
    if sc<=.01 or al<=0:return img
    k=img.shape[1]/W;h,w=sp.shape[:2];M=cv2.getRotationMatrix2D((w/2,h/2),deg,sc*k);R=np.hypot(w,h)*sc*k/2+2;x0,y0=int(cx*k-R),int(cy*k-R);n=int(2*R+1);M[0,2]+=cx*k-x0-w/2;M[1,2]+=cy*k-y0-h/2
    pre=sp.copy();pre[...,:3]*=pre[...,3:]/255;o=cv2.warpAffine(pre,M,(n,n),flags=cv2.INTER_AREA if sc*k<1 else cv2.INTER_LINEAR)
    X0,Y0,X1,Y1=max(0,x0),max(0,y0),min(img.shape[1],x0+n),min(img.shape[0],y0+n)
    if X1<=X0 or Y1<=Y0:return img
    o=o[Y0-y0:Y1-y0,X0-x0:X1-x0];a=o[...,3:]/255*al;img=img.copy();r=img[Y0:Y1,X0:X1];img[Y0:Y1,X0:X1]=np.clip(r*(1-a)+o[...,:3]*al,0,255).astype('u1');return img
ZH='/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc'
def sub(t):
    I=Image.new('RGBA',(W,120),(0,0,0,0));ImageDraw.Draw(I).text((W/2,60),t,font=ImageFont.truetype(ZH,54),fill='white',stroke_width=5,stroke_fill='black',anchor='mm');a=np.array(I).astype('f4');return a[...,[2,1,0,3]]
CR=[np.array(Image.open(S+f'opening/tex/crack{i}.png').convert('RGBA')).astype('f4') for i in range(10)]
def crack(img,st,c=(.5,.5),size=1.):
    h,w=img.shape[:2];n=int(h*size);t=cv2.resize(CR[st],(n,n),interpolation=cv2.INTER_NEAREST);x0,y0=int(c[0]*w-n/2),int(c[1]*h-n/2)
    xs=(np.arange(w)-x0)%n;ys=(np.arange(h)-y0)%n;T=t[ys][:,xs];m=T[...,3:]>20;return np.where(m,np.clip(img*(T[...,:3]/255*1.35),0,255),img).astype('u1')
def shake(img,age,amp=26,dur=.34,f=17,seed=0):
    if age<0 or age>=dur:return img
    e=(1-age/dur)**2*amp*img.shape[1]/W;g=np.random.default_rng(int(age*30)*7+seed);a=age*f*2*np.pi;dx,dy=np.cos(a)*e,np.sin(a*.8+1)*e*.8+g.uniform(-.2,.2)*e
    s=1+2*amp/W*(1-age/dur)+.004;h,w=img.shape[:2];M=cv2.getRotationMatrix2D((w/2,h/2),float(np.sin(a*.6)*e/18),s);M[:,2]+=(dx,dy);return cv2.warpAffine(img,M,(w,h),borderMode=cv2.BORDER_REFLECT)
def zoomto(img,s,c=(.5,.5)):
    if abs(s-1)<1e-3:return img
    h,w=img.shape[:2];x,y=c[0]*w,c[1]*h;cw,ch=w/s,h/s;X=np.clip(x-cw*c[0],0,w-cw);Y=np.clip(y-ch*c[1],0,h-ch);M=np.array([[s,0,-X*s],[0,s,-Y*s]],'f4');return cv2.warpAffine(img,M,(w,h),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
def rblur(img,k,c=(.5,.5),n=9):
    if k<=0:return img
    return np.mean([zoomto(img,1+k*i/n,c).astype('f4') for i in range(n)],0).astype('u1')
def flash(img,a,col=(255,255,255)):
    return np.clip(img*(1-a)+np.array(col[::-1],'f4')*a,0,255).astype('u1') if a>0 else img
def warp(img,M,m):
    h,w=img.shape[:2];return cv2.warpAffine(img,M,(w,h)),cv2.warpAffine(m,M,(w,h))
def shatter(A,B,p,hit=(.36,.45),nx=16,ny=9,seed=5):
    """the frame breaks into blocks that fall towards the viewer"""
    h,w=B.shape[:2];o=B.astype('f4');g=np.random.default_rng(seed);C=[]
    for j in range(ny):
        for i in range(nx):C.append((i,j,g.uniform(-1,1),g.uniform(-1,1),g.uniform(0,1)))
    C.sort(key=lambda c:-np.hypot((c[0]+.5)/nx-hit[0],((c[1]+.5)/ny-hit[1])*.56));cw,ch=w/nx,h/ny
    sh=np.zeros((h,w),'f4');dr=[]
    for i,j,a,b,r in C:
        cx,cy=(i+.5)/nx,(j+.5)/ny;d=np.hypot(cx-hit[0],(cy-hit[1])*.56);t=max(0,p-.32*d)/(1-.32*d) if d<3 else 0
        vx=(cx-hit[0])*.9+a*.10;vy=(cy-hit[1])*.45-.16+b*.08;x=(cx+vx*t)*w;y=(cy+vy*t+1.55*t*t)*h;s=1+.35*t*(1+r);R=np.degrees(a*2.2*t);dr.append((i,j,x,y,s,R,t))
    for i,j,x,y,s,R,t in dr:
        x0,y0=int(i*cw),int(j*ch);x1,y1=int((i+1)*cw+.999),int((j+1)*ch+.999);q=A[y0:y1,x0:x1].astype('f4')*(1-.25*min(1,t*2));qh,qw=q.shape[:2];r=int(np.hypot(qw,qh)*s/2+2);X0,Y0=int(x-r),int(y-r);n=2*r
        if X0>=w or Y0>=h or X0+n<=0 or Y0+n<=0:continue
        M=cv2.getRotationMatrix2D((qw/2,qh/2),R,s);M[0,2]+=x-X0-qw/2;M[1,2]+=y-Y0-qh/2;P=cv2.warpAffine(q,M,(n,n),borderMode=cv2.BORDER_REPLICATE);m=cv2.warpAffine(np.ones((qh,qw),'f4'),M,(n,n))[...,None]
        a0,b0,a1,b1=max(0,X0),max(0,Y0),min(w,X0+n),min(h,Y0+n)
        if t>0:
            k=int(6+10*t);sa,sb=max(0,X0+k),max(0,Y0+k);ea,eb=min(w,X0+k+n),min(h,Y0+k+n)
            if ea>sa and eb>sb:mm=m[sb-Y0-k:eb-Y0-k,sa-X0-k:ea-X0-k];o[sb:eb,sa:ea]*=1-.3*mm
        mm=m[b0-Y0:b1-Y0,a0-X0:a1-X0];o[b0:b1,a0:a1]=o[b0:b1,a0:a1]*(1-mm)+P[b0-Y0:b1-Y0,a0-X0:a1-X0]*mm
    return np.clip(o,0,255).astype('u1')
def cut(A,B,p,deg=80,c=(.42,.5),slide=.0,gap=1.,rot=5.):
    """blade: A splits along a line through c; halves part (gap) and slip along the edge (slide)"""
    h,w=A.shape[:2];a=np.radians(deg);n=np.array([-np.sin(a),np.cos(a)]);d=np.array([np.cos(a),np.sin(a)]);Y,X=np.mgrid[0:h,0:w].astype('f4');D=(X-c[0]*w)*n[0]+(Y-c[1]*h)*n[1];o=B.astype('f4')
    e=p*p*(3-2*p)*.35+p**3*.65;s1=np.clip(p/.16,0,1)
    if e>0:
        for sg in(1,-1):
            m=np.clip(D*sg+.5,0,1);off=n*sg*gap*e*w*.62+d*sg*slide*e*w*.5;M=cv2.getRotationMatrix2D((c[0]*w,c[1]*h),-sg*rot*e,1+.06*e);M[:,2]+=off;I,m2=warp(A,M,m);ms=cv2.GaussianBlur(m2,(0,0),14*w/1920)
            o*=(1-.45*np.roll(ms,int(10*w/1920),1)*(1-m2))[...,None];o=o*(1-m2[...,None])+I*m2[...,None]
    else:o=A.astype('f4')
    if p<.45:   # the bright edge: runs along the line, then thins out
        L=(X-c[0]*w)*d[0]+(Y-c[1]*h)*d[1];reach=np.hypot(w,h)*(-.55+1.3*s1);th=(9*(1-p/.45)+1)*w/1920;g=np.exp(-(D/th)**2)*np.clip((reach-L)/60,0,1);gl=np.exp(-(D/(th*6))**2)*.5*np.clip((reach-L)/60,0,1);o+=((g+gl)*(1-p/.45))[...,None]*np.array([255,250,240])
    return np.clip(o,0,255).astype('u1')
