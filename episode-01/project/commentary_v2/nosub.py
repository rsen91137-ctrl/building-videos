"""the recording of act 2 was made with the game in Chinese: its writing is taken out. The box that names every sound (lower right, half see-through) is divided away, the names of things over the hotbar are filled from the pictures around them (../tour/clean.py);
the pop-up "new recipe" and the four letters round the map are written again in English (hud.py does that on the way).
python3 nosub.py [PART OF] : for every picture of the recording that the film uses, ns/NUMBER_X_Y.jpg (pieces that belong into it). put(I,number) lays them in. PART/OF: a share of the work, for several at a time"""
import sys,os;HERE=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[HERE,HERE+'/../tour']
import numpy as np,cv2,glob,clean
OUT=os.environ.get('NS',HERE+'/ns/');clean.setup(R1=2300,BOT=1332,ROW=36,X0=1744,Y0=840,W=560,H=540,NR=13)
LX,LY,LW,LH=780,1166,744,104                                                                # the strip over the hearts where names of things and hints appear, centred on 1152
def used():
    """numbers of the recording's pictures that are shown, in runs without a gap"""
    from comp import ME,INS,seg,splitx,fpos,first
    from tm import END
    K=set()
    for i in range(END):
        if splitx(i)<=-41:continue
        for q in(seg(i),max(0,seg(i)-1),min(len(ME)-1,seg(i)+1)):                            # a cut that takes time also shows the clip before or after
            n,a,b,_=ME[q]
            if n in INS or not(first(a)-30<=i<=first(b)+30):continue
            x=fpos(min(max(i,first(a)),first(b)-1));k=int(x+1e-6);K.add(k)
            if x-k>=.06:K.add(k+1)
    K=sorted(K);R=[]
    for k in K:
        if R and k-R[-1][1]<=8:R[-1][1]=k
        else:R.append([k,k])
    o=[]
    for a,b in R:
        n=max(1,round((b-a)/150));e=np.linspace(a,b+1,n+1).astype(int);o+=[(int(p),int(q)-1) for p,q in zip(e,e[1:])]
    return o,set(K)
def thin(C):
    """white strokes two or three pixels wide"""
    g=C.min(2);return (cv2.morphologyEx(g,cv2.MORPH_TOPHAT,np.ones((7,7),np.uint8))>26)&(C.max(2).astype(int)-g<46)&(g>70)
def names(L):
    """the strip, picture after picture -> where letters stand (they stand still, while the world moves)"""
    T=[thin(c) for c in L];n=len(T);S=[]
    for i in range(n):
        m=None
        for j in range(i-5,i+1):                                                            # seen in six pictures running that this one is part of
            w=T[max(0,j):j+6]
            if len(w)<4:continue
            k=np.logical_and.reduce(w);m=k if m is None else m|k
        S.append(m if m is not None else T[i])
    O=[]
    for m in S:
        o=np.zeros_like(m)
        for y0,y1 in((56,96),(8,52)):                                                       # a name just over the hearts ; a hint one line higher
            b=m[y0:y1];x=np.where(b.sum(0)>0)[0]
            if b.sum()<50:continue
            x=x[np.abs(x-372)<300];
            if not len(x):continue
            a,z=np.percentile(x,[3,97])
            if abs((a+z)/2-372)<16 and b[:,int(a):int(z)+1].sum()>.8*b.sum():o[y0:y1]=b
        O.append(o)
    R=[]
    for i in range(n):
        m=O[i].copy()
        for j in range(max(0,i-12),min(n,i+3)):m|=O[j]                                      # it fades out: a while longer
        R.append(m)
    return R
def label(C,m):
    """the strip without the letters m"""
    q=np.ones(m.shape,'f4');S=np.zeros_like(m);S[3:,3:]=m[:-3,:-3];S[2:,2:]|=m[:-2,:-2];k=cv2.dilate((m|S).astype(np.uint8),np.ones((5,5),np.uint8))>0;C=C.copy()
    if k.any():
        w=(~k).astype('f4');c=C.astype('f4');f=np.zeros_like(c)
        for s in(16.,6.,2.6,1.3):b=cv2.GaussianBlur(w,(0,0),s);f=np.where(b[...,None]>.12,cv2.GaussianBlur(c*w[...,None],(0,0),s)/np.maximum(b,1e-3)[...,None],f)
        C[k]=f[k].clip(0,255).astype(np.uint8);q[k]=.02
    return C,q,k,int(k.any())
def both(L):
    if not any(z[3] for z in L):return [None]*len(L)
    A=clean.chain(L);Z=clean.chain(L[::-1])[::-1];o=[]
    for (c,q),(d,r),(_,_,B,n) in zip(A,Z,L):
        w=(r**2/(q**2+r**2+1e-9))[...,None];o.append((c*(1-w)+d*w+.5).astype(np.uint8) if n else None)
    return o
def save(k,x,y,B,c):
    r=np.where(B.any(1))[0];s=np.where(B.any(0))[0];a,b,e,f=r[0],r[-1]+1,s[0],s[-1]+1;cv2.imwrite(OUT+f'{k:05d}_{x+e}_{y+a}.jpg',c[a:b,e:f],[cv2.IMWRITE_JPEG_QUALITY,97])
_f=((np.arange(1440)+.5)/1440)[:,None,None];RB=(0x60+0x40*_f)/255;RC=np.concatenate([0x30*_f,0x30*_f,0x50+0x30*_f],2)     # the red over everything when I am dead: how much of it, and which red
def dead(I):c=I[1340:1420,905:1400].reshape(-1,3).mean(0);return c[2]-c[0]>40 and c[1]-c[0]<20
def boxes(Q,T):
    """(lines, left edge) picture after picture: a box stands for seconds, so a gap of a few pictures is a mistake, if there are letters in it. T: how many dots of letters in each line"""
    o=[]
    for i,(m,x) in enumerate(Q):
        N=[Q[j] for j in range(max(0,i-8),min(len(Q),i+9))];L=max([q[0] for q in Q[max(0,i-8):i+1]]);R=max([q[0] for q in Q[i:i+9]]);n=m
        while n<min(L,R) and T[i][n]>420:n+=1
        if n!=m:z=[q for q in N if q[0]>=n];x=int(np.median([q[1] for q in z]))
        o.append((n,x))
    for i in range(len(o)):                                                                # the edge itself: the same as in most of the pictures with as many lines around it
        z=[o[j][1] for j in range(max(0,i-4),min(len(o),i+5)) if o[j][0]==o[i][0]];m=int(np.median(z))
        if o[i][0] and abs(o[i][1]-m)>3:o[i]=(o[i][0],m)
    return o
def run(a,b,K,RAW):
    F=[];L=[];N=range(max(0,a-8),b+9);J=[];RED=[]
    for k in N:
        I=RAW.get(k);RED.append(dead(I));L.append(I[LY:LY+LH,LX:LX+LW].copy());I=I[:,clean.X0-60:clean.R1+4] if not RED[-1] else np.clip((I[:,clean.X0-60:clean.R1+4]-RC*RB)/(1-RB)+.5,0,255).astype(np.uint8);J.append(I.copy())
    full=lambda c:np.pad(c,((0,0),(clean.X0-60,0),(0,0)));Q=[]
    T=[]
    for I in map(full,J):
        n=clean.rows(I);Q.append((n,clean.left(I,n) if n else clean.R1-184));V=I[clean.BOT-clean.NR*clean.ROW:clean.BOT,clean.R1-416:clean.R1-4].max(2);t_=(cv2.morphologyEx(V,cv2.MORPH_TOPHAT,clean.K11)>14)&(cv2.erode(V,np.ones((9,9),np.uint8))<54)
        T.append([int(t_[(clean.NR-1-j)*clean.ROW:(clean.NR-j)*clean.ROW].sum()) for j in range(clean.NR)])
    for I,q in zip(map(full,J),boxes(Q,T)):F.append(clean.frame(I,q))
    del J
    M=names(L);G=[label(c,m) for c,m in zip(L,M)];t=[0,0]
    for S,x,y,j in((F,clean.X0,clean.Y0,0),(G,LX,LY,1)):
        for k,z,c in zip(N,S,both(S)):
            if c is not None and k in K and a<=k<=b:
                if j==0 and RED[k-N[0]]:u=slice(y,y+c.shape[0]);c=(c*(1-RB[u])+RC[u]*RB[u]+.5).astype(np.uint8)
                save(k,x,y,z[2],c);t[j]+=1
    return t
_files=None
def put(I,k):
    global _files
    if _files is None:
        _files={}
        for p in glob.glob(OUT+'*.jpg'):q=os.path.basename(p)[:-4].split('_');_files.setdefault(int(q[0]),[]).append((int(q[1]),int(q[2]),p))
    if k not in _files:return I
    I=I.copy()
    for x,y,p in _files[k]:c=cv2.imread(p);I[y:y+c.shape[0],x:x+c.shape[1]]=c
    return I
if __name__=='__main__':
    import time;from src import Raw
    os.makedirs(OUT,exist_ok=True);p,n=(int(sys.argv[1]),int(sys.argv[2])) if len(sys.argv)>2 else (0,1);R,K=used();R=R[p::n];r=Raw()
    only=[int(v) for v in sys.argv[3:]]                                                      # only runs that hold these pictures
    for a,b in R:
        if only and not any(a<=v<=b for v in only):continue
        for k in range(a,b+1):[os.remove(p) for p in glob.glob(OUT+f'{k:05d}_*.jpg')]
        t=time.time();c=run(a,b,K,r);print(a,b,'box',c[0],'names',c[1],'of',b-a+1,'%.0f s'%(time.time()-t),flush=True)
