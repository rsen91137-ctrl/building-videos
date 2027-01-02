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
CX,CY,CW,CH,CB=0,524,1360,436,(0,560,1327,920)                                             # the chat: part that is watched, and the panel itself (a light bar at its left edge)
def chat(I):
    """the list of messages over the line in which a command is typed ; the line itself stays"""
    C=I[CY:CY+CH,CX:CX+CW].copy();q=np.ones((CH,CW),'f4');B=np.zeros((CH,CW),bool);b=I[610:905,2:6].min(2);on=b.mean()>185 and b.std()<22
    if on:
        x0,y0,x1,y1=CB;y0-=CY;y1-=CY;V=C[y0:y1,x0:x1];T=(cv2.morphologyEx(V.max(2),cv2.MORPH_TOPHAT,np.ones((17,17),np.uint8))>34).astype(np.uint8);S=np.zeros_like(T);S[4:,4:]=T[:-4,:-4];m=cv2.dilate(T|S,np.ones((5,5),np.uint8))>0;m[:,:14]=True
        m|=cv2.dilate((V[...,2].astype(int)-V[...,1]>58).astype(np.uint8),np.ones((13,13),np.uint8))>0          # red letters: their colour runs out farther
        C[y0:y1,x0:x1]=cv2.cvtColor(np.clip(light(V,m,.5)+(0,128,128),0,255).astype(np.uint8),cv2.COLOR_YCrCb2BGR);q[y0:y1,x0:x1]=np.where(m,.02,.3);B[y0-4:y1+4,x0:x1+4]=True;M=B.copy();M[y0+4:y1-4,x0:x1-4]=False;q[y0:y1,x0:x1][~m]=.08
        g=lambda u:cv2.GaussianBlur(u,(0,0),2.6);w=(~M).astype('f4');Z=g(C*w[...,None])/np.maximum(g(w),1e-4)[...,None];C=np.where(M[...,None],np.clip(Z,0,255).astype(np.uint8),C);q[M]=.02
    return C,q,B,int(on)
def chain(F,keep=.985,guess=True):
    """goes through the pictures (in either direction) and carries along what was seen openly. keep: how long it is believed (near 1 where the camera stands still); guess=False: an invented pixel has no say against one that was seen"""
    D=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_FAST);h=lambda a:cv2.resize(a,(w_//2,h_//2),interpolation=cv2.INTER_AREA);h_,w_=F[0][0].shape[:2];YX=np.mgrid[0:h_,0:w_].astype('f4');P=None;O=[];bl=lambda a:cv2.boxFilter(a,-1,(13,13))
    for C,q,B,n in F:
        G=cv2.cvtColor(C,cv2.COLOR_BGR2GRAY)
        if P is not None and n:
            f=cv2.resize(D.calc(h(G),h(Gp),None),(w_,h_))*2;mx,my=YX[1]+f[...,0],YX[0]+f[...,1];Wp=cv2.remap(P,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT);Qw=cv2.remap(Q,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)*keep
            k=q+.001 if guess else np.where(q<.05,.0002,q);u=lambda a:cv2.cvtColor(cv2.GaussianBlur(a,(7,7),0),cv2.COLOR_BGR2YCrCb).astype('f4');e=np.abs(u(Wp)-u(C));e=np.maximum(e[...,0],2.*np.maximum(e[...,1],e[...,2])-4);d=bl(e*k)/(bl(k)+(0 if guess else .004));a=np.exp(-(d/12)**2);a=a*Qw/(a*Qw+q)*B;C=(C*(1-a[...,None])+Wp*a[...,None]+.5).astype(np.uint8);q=np.where(B,np.maximum(q*(1-a),a*Qw),1).astype('f4')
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
    for L,x,y,how in((F,X0,Y0,()),(E,CX,CY,(.999,False))):                                 # the chat: afterwards the same view lies there without it
        if not any(z[3] for z in L):continue
        A=chain(L,*how);Z=chain(L[::-1],*how)[::-1]
        for j,((c,q),(c2,q2),(_,_,B,n)) in enumerate(list(zip(A,Z,L))[::k]):
            if n:w=(q2**2/(q**2+q2**2+1e-9))[...,None];o[j].append((x,y,B,(c*(1-w)+c2*w+.5).astype(np.uint8)))
    return o
def put(I,z):
    """in place"""
    for x,y,B,c in z:I[y:y+B.shape[0],x:x+B.shape[1]][B]=c[B]
    return I
T0=1344.4+684/30;_K={}                                                                         # act 4: the list with the commands stands from 22:47.3 to 22:52 ; the pictures of the film fall on 1344.4 + k/30
YH=103.                                                                                    # height of the horizon in those pictures: where the edges of the long carpet meet
def slide(t):
    """the camera only moves, it does not turn: a point of the floor goes from p to p + (its depth below the horizon) * t"""
    M=np.eye(3);M[:,1]+=t;M[:,2]-=np.array(t)*YH;return M
def track(P,C,ok,t):
    """t with which the open picture P lies on C (grey, half size) ; what stands on the floor is left out by itself"""
    Z=np.diag([2.,2.,1.]);Zi=np.diag([.5,.5,1.]);h,w=C.shape;u=np.array([.004,.004,4e-6])
    for s in(9.,4.,1.6):
        bP,bC=cv2.GaussianBlur(P,(0,0),s),cv2.GaussianBlur(C*ok,(0,0),s)/np.maximum(cv2.GaussianBlur(ok,(0,0),s),.05);v=ok>0;g=lambda q:cv2.warpPerspective(bP,(Zi@slide(q)@Z).astype('f8'),(w,h),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_CONSTANT,borderValue=-1e4)
        for _ in range(12):
            r=(g(t)-bC);k=v&(r>-5e3);J=np.stack([((g(t+u*e)-g(t-u*e))/2)[k] for e in np.eye(3)],1);r=r[k];c=max(4.,2.2*np.median(np.abs(r)));J=np.clip(J,-50,50);q=np.clip(1-(r/c)**2,0,1)**2;d=np.linalg.lstsq((J*q[:,None]).T@J+1e-3*np.eye(3),-(J*q[:,None]).T@r,rcond=None)[0];t=t+u*np.clip(d,-40,40)
            if np.abs(d).max()<.02:break
    return t,float((np.abs(r)<6).mean())
def floor(f,l=5.2):
    """the list out of 22:47.3-22:52 by the floor itself: when the list is gone the same view lies open for a moment. That picture is laid under each earlier one; where somebody stands on it, what is seen through the panel stays. -> for every picture (x,y,B,C) or None"""
    p=subprocess.Popen(['ffmpeg','-v','error','-ss',f'{T0:.4f}','-i',f,'-t',f'{l:.4f}','-vf','fps=30','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE);L=[]
    while True:
        b=p.stdout.read(1920*1080*3)
        if len(b)<1920*1080*3:break
        L.append(np.frombuffer(b,np.uint8).reshape(1080,1920,3))
    x0,y0,x1,y1=CB;on=[(lambda b:b.mean()>185 and b.std()<22)(I[y0+50:y1-15,2:6].min(2)) for I in L];last=max(k for k,o in enumerate(on) if o);P=L[last+2];O=[None]*len(L);R=[];J={};hf=lambda a:cv2.resize(a,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA);gr=lambda a:cv2.cvtColor(a,cv2.COLOR_BGR2GRAY).astype('f4')
    bad=np.zeros((1080,1920),np.uint8);bad[905:,590:1332]=1;bad[515:565,935:985]=1;bad[:,1480:]=1;t=np.zeros(3);v=np.zeros(3);Pg=hf(gr(P));yy=np.arange(1080)[:,None];Q={}
    def seen(I,m):                                                                          # the picture with the panel's shade taken off ; where it can be trusted
        V=I[y0:y1,x0:x1];C=I.astype('f4');C[y0:y1,x0:x1]=np.clip((V-.35)/.5,0,255);ok=np.ones((1080,1920),'f4');ok[y0:y1,x0:x1]=~m;ok[y0-5:y0+5,:x1+5]=0;ok[y1-5:,:]=0;ok[y0:y1,x1-5:x1+5]=0;ok[:330]=0;ok[:y0+70,:330]=0;ok[500:585,920:1000]=0;ok[700:,1480:]=0;return C,ok
    for k in range(last,-1,-1):
        if not on[k]:continue
        I=L[k];V=I[y0:y1,x0:x1];T=(cv2.morphologyEx(V.max(2),cv2.MORPH_TOPHAT,np.ones((17,17),np.uint8))>34).astype(np.uint8);S=np.zeros_like(T);S[4:,4:]=T[:-4,:-4];m=cv2.dilate(T|S,np.ones((5,5),np.uint8))>0;m[:,:14]=True
        red=np.zeros_like(m);red[:84]=cv2.dilate((V[:84,:,2].astype(int)-V[:84,:,1]>50).astype(np.uint8),np.ones((11,11),np.uint8))>0
        C,ok=seen(I,m)
        n,fit=track(Pg,hf(C).dot(np.array([.114,.587,.299],'f4')),(hf(ok)>.99).astype('f4'),t+v)
        if fit>.45 and np.abs(n-t-v)[:2].max()<.07:v=.6*(n-t);t=n;Q[k]=(t,fit)                            # otherwise he fills the picture: the way goes on between the sure ones
        else:v=v*.8;t=t+v
        J[k]=(m,red)
    for k in sorted(J,reverse=True):
        I=L[k];V=I[y0:y1,x0:x1];m,red=J.pop(k);C,ok=seen(I,m);G=sorted(Q);w=np.array([max(0.,1-abs(g-k)/3.5)*Q[g][1]**2+1e-9*(1+abs(g-k))**-2. for g in G]);t=np.array([np.interp(k,G,[Q[g][0][j] for g in G]) for j in range(3)]) if w.max()<.1 else (w[:,None]*np.array([Q[g][0] for g in G])).sum(0)/w.sum();t=Q[k][0] if k in Q and Q[k][1]>.8 else t;fit=1.
        M=slide(t);wp=lambda a,q:cv2.warpPerspective(a,M,(1920,1080),flags=q|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE);W=wp(P,cv2.INTER_LINEAR);no=cv2.dilate(wp(bad,cv2.INTER_NEAREST),np.ones((7,7),np.uint8))>0
        yc=lambda a:cv2.cvtColor(np.clip(cv2.GaussianBlur(a.astype('f4'),(0,0),1.5),0,255).astype(np.uint8),cv2.COLOR_BGR2YCrCb).astype('f4');D=np.abs(yc(W)-yc(C));r0=np.zeros((1080,1920),'f4');r0[y0:y1,x0:x1][red]=1
        e=np.maximum(D[...,0],(2.2*np.maximum(D[...,1],D[...,2])-6)*(1-r0));bl=lambda a,n=17:cv2.boxFilter(a.astype('f4'),-1,(n,n));d=bl(e*ok)/(bl(ok)+.05);s=d<13
        s[:,:600]|=(yy>np.clip(660-1.1*np.arange(600)[None],0,1080)) if fit>.5 else False                        # nobody stands on the left: there the floor is the floor, above the line is the wall
        s=cv2.morphologyEx((s&~no).astype(np.uint8),cv2.MORPH_OPEN,np.ones((9,9),np.uint8));a=cv2.GaussianBlur(s.astype('f4'),(0,0),3)[...,None]
        c=I.copy();c[y0:y1,x0:x1]=cv2.cvtColor(np.clip(light(V,m|red,.5)+(0,128,128),0,255).astype(np.uint8),cv2.COLOR_YCrCb2BGR) if s[y0:y1,x0:x1].mean()<.995 else W[y0:y1,x0:x1]
        B=np.zeros((1080,1920),bool);B[y0-3:y1+3,x0:x1+3]=True;O[k]=(0,0,B,(W*a+c*(1-a)+.5).astype(np.uint8));R.append((k,round(fit,2),np.round(t,4).tolist(),round(float(a[y0:y1,x0:x1].mean()),2)))
    print(R[::9]);return O
def chat_files(f,D):
    import os;os.makedirs(D,exist_ok=True);L=floor(f)
    for k,z in enumerate(L):
        if z:x,y,B,c=z;cv2.imwrite(f'{D}/{k:03d}.jpg',c,[1,93]);ys,xs=np.where(B);open(f'{D}/{k:03d}.txt','w').write(f'{x} {y} {xs.min()} {ys.min()} {xs.max()+1} {ys.max()+1}')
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
