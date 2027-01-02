"""takes the game's own (Chinese) writing out of my recording and gives back what was behind it. The boxes are not solid: the caption box of the sounds lets 19.4 % of the light through, the chat 50.5 %;
divided by that, the picture behind is there again ; only under the letters themselves something has to be invented, and as the camera moves the pictures before know most of it.
    piece(film, from, seconds) -> for every frame where the box was and what belongs there"""
import numpy as np,cv2,subprocess
R1,BOT,ROW,AL=1916,960,40,.194                                                               # right and lower edge of the sound box, height of a line, light it lets through
X0,Y0=1330,516                                                                              # the part of the picture that is looked at: right of X0, from Y0 to Y0+H
W,H=1920-X0,488
K11=np.ones((13,13),np.uint8)
def setup(**k):
    """another recording: R1 BOT ROW X0 Y0 W H (and AL) of its box, in its own pixels"""
    globals().update(k)
NR=10                                                                                       # most lines that are looked for
def rows(I):
    """lines in the sound box: at the right edge a box is suddenly five times darker ; where it is dark anyway, by the letters"""
    a=I[BOT-NR*ROW:BOT,R1-5:R1-1].astype('f4').mean((1,2));b=I[BOT-NR*ROW:BOT,R1+1:R1+4].astype('f4').mean((1,2));n=0;miss=0
    for k in range(NR):
        s=slice((NR-1-k)*ROW+4,(NR-k)*ROW-4);q=np.median(a[s]);w=np.median(b[s]);yes=w>9 and q<.5*w+1.5
        if not yes and w<34 and q<.25*w+2.5:
            V=I[BOT-(k+1)*ROW:BOT-k*ROW,R1-416:R1-4].max(2);T=cv2.morphologyEx(V,cv2.MORPH_TOPHAT,K11);yes=(T>14).sum()>90 and np.percentile(V[:,-190:],50)<46
        if yes:n=k+1;miss=0
        else:
            miss+=1
            if miss>1:break
    return n
def left(I,n):
    """left edge of the box"""
    y0=BOT-n*ROW;P=I[y0:BOT,X0:R1].astype('f4').max(2)+1.5;s=np.cumsum(np.pad(P,((0,0),(1,0))),1);m=lambda a,b:(s[:,b]-s[:,a])/(b-a)
    x=np.arange(8,P.shape[1]-90);A=(s[:,x-2]-s[:,x-7])/5;B=(s[:,x+6]-s[:,x+1])/5;r=np.percentile(B/A,82,0);lum=np.median(A,0);j=int(np.argmin(np.where(lum>7,r,9)))      # a real edge runs through all lines, one of a letter does not
    V=I[y0:BOT,X0:R1].max(2);T=(cv2.morphologyEx(V,cv2.MORPH_TOPHAT,K11)>12)
    if r[j]<.5 and lum[j]>7:return X0+int(x[j])
    col=np.where(T.sum(0)>1)[0];                                                            # too dark for an edge: from the letters (an arrow stands 4 px from the edge, a line without one 40)
    if not len(col):return R1-184
    q=int(col.min());g=col[(col>q+17)];arrow=len(g)>0 and g.min()-q>22;return X0+max(0,q-(4 if arrow else 40))
def glyphs(V,th=9):
    T=(cv2.morphologyEx(V,cv2.MORPH_TOPHAT,K11)>th).astype(np.uint8);S=np.zeros_like(T);S[4:,4:]=T[:-4,:-4];return cv2.morphologyEx(cv2.dilate(T|S,np.ones((5,5),np.uint8)),cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))>0
bx=lambda a,r:cv2.blur(a,(2*r+1,2*r+1),borderType=cv2.BORDER_REFLECT)
def guided(g,p,w,r,eps):
    """p made to follow the edges of g, looking only where w > 0"""
    n=bx(w,r)+1e-4;mg,mp=bx(g*w,r)/n,bx(p*w,r)/n;v=bx(g*g*w,r)/n-mg*mg;c=bx(g*p*w,r)/n-mg*mp;a=c/(v+eps);b=mp-a*mg;n2=bx(w+1e-3,r);return bx(a*(w+1e-3),r)/n2*g+bx(b*(w+1e-3),r)/n2
def light(V,m,al):
    """what was behind a box that lets `al` of the light through ; m = letters. -> Y, Cr, Cb as floats"""
    Y=cv2.cvtColor(V,cv2.COLOR_BGR2YCrCb).astype('f4');w=(~m).astype('f4');y=np.clip((Y[...,0]-.35)/al,0,255);g=lambda a,k:cv2.GaussianBlur(a,(0,0),k)
    f=np.full_like(y,y[w>0].mean() if w.any() else 0)
    for k in(40.,16.,6.,2.4,1.):b=g(w,k);f=np.where(b>.1,g(y*w,k)/np.maximum(b,1e-3),f)
    d=y-f;o=np.empty_like(Y);o[...,0]=np.where(m,f,f+np.sign(d)*np.maximum(np.abs(d)-5,0))
    wc=(cv2.erode((~m).astype(np.uint8),np.ones((7,7),np.uint8))+.02).astype('f4')
    for c in(1,2):o[...,c]=guided(o[...,0],np.clip((Y[...,c]-128)/al,-70,70),wc,20,90.)
    return o
def seam(C,o,box,g=6):
    """the piece fitted to its surroundings: what differs along its edges is taken off, less and less towards the middle"""
    x0,y0,x1,y1=box;h,w=o.shape[:2];E=[]
    def line(out,inn):d=np.median(out,0)-np.median(inn,0);return cv2.GaussianBlur(d[None],(0,0),9,borderType=cv2.BORDER_REPLICATE)[0]
    if y0>=g:E.append(('t',line(C[y0-g-2:y0-2,x0:x1],o[2:2+g])))
    if C.shape[0]-y1>=g+2:E.append(('b',line(C[y1+2:y1+2+g,x0:x1],o[-g-2:-2])))
    if x0>=g+2:E.append(('l',line(C[y0:y1,x0-g-2:x0-2].transpose(1,0,2),o[:,2:2+g].transpose(1,0,2))))
    yy,xx=np.mgrid[0:h,0:w].astype('f4');N=np.zeros_like(o);D=np.zeros((h,w,1),'f4')
    for s,d in E:
        d=np.clip(d,-22,22);r=dict(t=yy,b=h-1-yy,l=xx)[s]+3;k_=(1/r**1.5)[...,None];N+=k_*(d[None] if s in 'tb' else d[:,None]);D+=k_
    return o+N/(D+.004) if E else o
def frame(I,box=None):
    """one picture -> the watched part without the box, how far each pixel can be trusted (1 seen openly, .3 through the box, .02 invented), where the box was"""
    n=rows(I) if box is None else box[0];C=I[Y0:Y0+H,X0:X0+W].copy();q=np.ones((H,W),'f4');B=np.zeros((H,W),bool)
    if n:
        xl=left(I,n) if box is None else box[1];y0=BOT-n*ROW-Y0;y1=BOT-Y0;x0=xl-X0;x1=R1-X0;V=C[y0:y1,x0:x1];m=glyphs(V.max(2));YC=cv2.cvtColor(C,cv2.COLOR_BGR2YCrCb).astype('f4');YC[...,1:]-=128
        o=seam(YC,light(V,m,AL),(x0,y0,x1,y1));o[...,1:]+=128;C[y0:y1,x0:x1]=cv2.cvtColor(np.clip(o,0,255).astype(np.uint8),cv2.COLOR_YCrCb2BGR)
        q[y0:y1,x0:x1]=np.where(m,.02,.3);e=4;f=3;B[y0-e:y1+e,x0-e:x1+e]=True;M=B.copy();M[y0+f:y1-f,x0+f:x1-f]=False
        a,b_=max(0,y0-24),min(H,y1+24);l=max(0,x0-24);Z=C[a:b_,l:].astype('f4');w=(~M[a:b_,l:]).astype('f4');g=lambda u:cv2.GaussianBlur(u,(0,0),2.6);Z=g(Z*w[...,None])/np.maximum(g(w),1e-4)[...,None];C[a:b_,l:]=np.where(M[a:b_,l:][...,None],np.clip(Z,0,255).astype(np.uint8),C[a:b_,l:]);q[M]=.02
    return C,q,B,n
CX,CY,CW,CH,CB=0,560,1360,400,(0,596,1327,920)                                             # the chat: part that is watched, and the panel itself (a light bar at its left edge)
def chat(I):
    """the list of messages over the line in which a command is typed ; the line itself stays"""
    C=I[CY:CY+CH,CX:CX+CW].copy();q=np.ones((CH,CW),'f4');B=np.zeros((CH,CW),bool);b=I[610:905,2:6].min(2);on=b.mean()>185 and b.std()<22
    if on:
        x0,y0,x1,y1=CB;y0-=CY;y1-=CY;V=C[y0:y1,x0:x1];T=(cv2.morphologyEx(V.max(2),cv2.MORPH_TOPHAT,np.ones((17,17),np.uint8))>34).astype(np.uint8);S=np.zeros_like(T);S[4:,4:]=T[:-4,:-4];m=cv2.dilate(T|S,np.ones((5,5),np.uint8))>0;m[:,:14]=True
        C[y0:y1,x0:x1]=cv2.cvtColor(np.clip(light(V,m,.5)+(0,128,128),0,255).astype(np.uint8),cv2.COLOR_YCrCb2BGR);q[y0:y1,x0:x1]=np.where(m,.02,.3);B[y0-4:y1+4,x0:x1+4]=True;M=B.copy();M[y0+4:y1-4,x0:x1-4]=False
        g=lambda u:cv2.GaussianBlur(u,(0,0),2.6);w=(~M).astype('f4');Z=g(C*w[...,None])/np.maximum(g(w),1e-4)[...,None];C=np.where(M[...,None],np.clip(Z,0,255).astype(np.uint8),C);q[M]=.02
    return C,q,B,int(on)
def chain(F):
    """goes through the pictures (in either direction) and carries along what was seen openly"""
    D=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_FAST);h=lambda a:cv2.resize(a,(w_//2,h_//2),interpolation=cv2.INTER_AREA);h_,w_=F[0][0].shape[:2];YX=np.mgrid[0:h_,0:w_].astype('f4');P=None;O=[];bl=lambda a:cv2.boxFilter(a,-1,(13,13))
    for C,q,B,n in F:
        G=cv2.cvtColor(C,cv2.COLOR_BGR2GRAY)
        if P is not None and n:
            f=cv2.resize(D.calc(h(G),h(Gp),None),(w_,h_))*2;mx,my=YX[1]+f[...,0],YX[0]+f[...,1];Wp=cv2.remap(P,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT);Qw=cv2.remap(Q,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)*.985
            k=q+.001;u=lambda a:cv2.cvtColor(cv2.GaussianBlur(a,(7,7),0),cv2.COLOR_BGR2YCrCb).astype('f4');e=np.abs(u(Wp)-u(C));e=np.maximum(e[...,0],2.*np.maximum(e[...,1],e[...,2])-4);d=bl(e*k)/bl(k);a=np.exp(-(d/12)**2);a=a*Qw/(a*Qw+q)*B;C=(C*(1-a[...,None])+Wp*a[...,None]+.5).astype(np.uint8);q=np.where(B,np.maximum(q*(1-a),a*Qw),1).astype('f4')
        P,Q,Gp=C,q,cv2.cvtColor(C,cv2.COLOR_BGR2GRAY);O.append((C,q))
    return O
def piece(f,a,l,fps=30,twice=True,box=True):
    """seconds a .. a+l of film f -> for every frame what has to be put in (put). twice: looks at 60 pictures a second, so that less moves between two"""
    k=2 if twice else 1;p=subprocess.Popen(['ffmpeg','-v','error','-ss',f'{a:.4f}','-i',f,'-t',f'{l:.4f}','-vf',f'fps={fps*k}','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE);F=[];E=[]
    while True:
        b=p.stdout.read(1920*1080*3)
        if len(b)<1920*1080*3:break
        I=np.frombuffer(b,np.uint8).reshape(1080,1920,3);F.append(frame(I) if box else (None,None,None,0));E.append(chat(I))
    o=[[] for _ in F[::k]]
    for L,x,y in((F,X0,Y0),(E,CX,CY)):
        if not any(z[3] for z in L):continue
        A=chain(L);Z=chain(L[::-1])[::-1]
        for j,((c,q),(c2,q2),(_,_,B,n)) in enumerate(list(zip(A,Z,L))[::k]):
            if n:w=(q2**2/(q**2+q2**2+1e-9))[...,None];o[j].append((x,y,B,(c*(1-w)+c2*w+.5).astype(np.uint8)))
    return o
def put(I,z):
    """in place"""
    for x,y,B,c in z:I[y:y+B.shape[0],x:x+B.shape[1]][B]=c[B]
    return I
T0=1344.4+684/30;_K={}                                                                         # act 4: the list with the commands stands from 22:47.3 to 22:52 ; the pictures of the film fall on 1344.4 + k/30
def chat_files(f,D):
    import os;os.makedirs(D,exist_ok=True);L=piece(f,T0,5.2,30,True,False)
    for k,z in enumerate(L):
        for x,y,B,c in z:cv2.imwrite(f'{D}/{k:03d}.jpg',c,[1,93]);ys,xs=np.where(B);open(f'{D}/{k:03d}.txt','w').write(f'{x} {y} {xs.min()} {ys.min()} {xs.max()+1} {ys.max()+1}')
    print(sum(bool(z) for z in L),'of',len(L),'pictures had the list')
def put_at(I,t,D):
    import os;k=int(round((t-T0)*30));p=f'{D}/{k:03d}'
    if not 0<=k<156 or not os.path.exists(p+'.jpg'):return I
    x,y,a,b,c,d=map(int,open(p+'.txt').read().split());I=I.copy();I[y+b:y+d,x+a:x+c]=cv2.imread(p+'.jpg')[b:d,a:c];return I
if __name__=='__main__' and len(__import__('sys').argv)==3:chat_files(*__import__('sys').argv[1:])      # clean.py RECORDING DIR
elif __name__=='__main__':                                                                     # clean.py IN FROM SECONDS OUT : the piece without the writing
    import sys,time
    f,a,l,o=sys.argv[1:5];a,l=float(a),float(l);t=time.time();L=piece(f,a,l);t=time.time()-t
    p=subprocess.Popen(['ffmpeg','-v','error','-ss',f'{a:.4f}','-i',f,'-t',f'{l:.4f}','-vf','fps=30','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE);w=cv2.VideoWriter(o,cv2.VideoWriter_fourcc(*'mp4v'),30,(1920,1080))
    for z in L:w.write(put(np.frombuffer(p.stdout.read(1920*1080*3),np.uint8).reshape(1080,1920,3).copy(),z))
    w.release();print(len(L),'frames %.3f s each'%(t/len(L)))
