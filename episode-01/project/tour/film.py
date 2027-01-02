"""python3 film.py A B OUT.mp4 : pictures A..B-1 of act 4, finished. python3 film.py stills OUT.jpg sec [sec ...] : a sheet of single ones.   TOUR = the recording (1920x1080, 60 fps) ; the film runs at 30
The recording stays as it is: hotbar, hearts, cross, hand, map, no moving of the picture. On top: microphones and words, and the small boards of marks.py"""
import sys,os,subprocess;_d=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[_d,_d+'/../commentary_v2',_d+'/../opening']
import numpy as np,cv2
from functools import lru_cache
import scene,mic,lay,marks
from scene import F
W,H=1920,1080;RAW=os.environ['TOUR'];P=_d+'/../';TK=P+'showcase/takes_1080/';ACT2=os.environ.get('ACT2',P+'res/me_vs_friend_commentary_en_v5_voice.mp4');ACT2_AT=float(os.environ.get('ACT2_AT','2.5'));cv2.setNumThreads(1)
C=scene.clips();L=scene.lines();N=C[-1]['i1']
# --- pictures of one clip
N26=sum(c['part']==26 for c in C)                                                                # the last three are black: his last word, the numbers, the sign-off
def src(c):return (RAW,c['a'],c.get('speed',1)) if c['k'] in 'vf' else (TK+c['name']+'.mp4',c['a'],c.get('speed',1)) if c['k']=='i' else (ACT2,ACT2_AT if c['a'] is None else c['a'],1)
def pipe(c,m,n):
    """n pictures of clip c from its picture m on"""
    f,a,sp=src(c);a+=m/F*sp
    return subprocess.Popen(['ffmpeg','-v','error','-threads','2','-ss',f'{a:.4f}','-i',f,'-an','-vf',f'setpts=(PTS-STARTPTS)/{sp},fps={F}','-frames:v',str(n),'-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE,bufsize=W*H*3)
def rd(q):
    b=q.stdout.read(W*H*3);return np.frombuffer(b,'u1').reshape(H,W,3) if len(b)==W*H*3 else None
CHAT=_d+'/chat/'
def dress(I,c,m):
    """what belongs to the picture itself: brightness, the list of commands taken out, the look of a memory"""
    if c['k']=='v' and c['part']==19:
        import clean;I=clean.put_at(I,c['a']+m/F*c['speed'],CHAT) if hasattr(clean,'put_at') else I
    g=c.get('gamma',1)
    if g!=1:                                                                                # lighter, and the colours as strong as before
        k=1+.55*(g-1);w=np.array([.114,.587,.299]);I=cv2.transform(cv2.LUT(I,(255*(np.arange(256)/255)**(1/g)+.5).astype('u1')),k*np.eye(3)+(1-k)*np.tile(w,(3,1)))
    if c['k']=='x':I=memory(I,m)
    return I
Y_,X_=np.mgrid[0:H,0:W].astype('f4');VG=np.clip(1.15-.75*(((X_-W/2)/(W*.62))**2+((Y_-H/2)/(H*.62))**2),.25,1)[...,None]
def memory(I,m):
    """an earlier part of the film, remembered: paler, brown, dark round the edge"""
    g=cv2.cvtColor(I,cv2.COLOR_BGR2GRAY).astype('f4')[...,None];I=(.35*I+.65*g*np.array((.78,.95,1.10),'f4'))*VG;return np.clip(I,0,255).astype('u1')
@lru_cache(6)
def still(j,m):
    """one picture of clip j ; m<0 counts from its end"""
    c=C[j]
    if c['k']=='b':return np.zeros((H,W,3),'u1')
    n=c['i1']-c['i0'];m=m if m>=0 else n+m;k=0 if c['k']=='f' else m
    for b in range(4):
        q=pipe(c,max(0,k-b),1);I=rd(q);q.stdout.close();q.wait()
        if I is not None:return dress(I.copy(),c,m)
    raise SystemExit(f'no picture {m} in clip {c}')
# --- the few cuts that are more than a cut: name -> pictures before, after
def tvoff(A,B,p):
    """the advertisement is switched off: a line, a point, black, and the real thing"""
    if p>=.72:return B
    o=np.zeros_like(A);u=min(1,p/.34)
    if p<.34:h=max(6,int(H*(1-lay.sm(u))));y=(H-h)//2;I=cv2.resize(A,(W,h),interpolation=cv2.INTER_AREA).astype('f4');o[y:y+h]=np.clip(I+(235-I)*lay.sm(u)*.8,0,255).astype('u1')
    elif p<.56:w=max(8,int(W*(1-lay.sm((p-.34)/.2))));o[H//2-3:H//2+3,(W-w)//2:(W+w)//2]=225
    return o
def doors(A,B,p):
    """the doors of a lift: shut over the old picture, open on the new one"""
    u=lay.sm(p/.42) if p<.5 else 1-lay.sm((p-.58)/.42);I=(A if p<.5 else B).copy();w=int(round(W/2*u))
    if w>0:D=door();I[:,:w]=D[:,W//2-w:W//2];I[:,W-w:]=D[:,W//2:W//2+w]
    return I
@lru_cache(1)
def door():
    g=np.random.default_rng(3);n=60;t=(g.integers(-7,8,(H//n+1,W//n+1)).astype('f4'));D=np.kron(t,np.ones((n,n),'f4'))[:H,:W]+168;D=np.dstack([D+6,D+2,D]);x=np.arange(W);D*=(1-.20*np.abs(np.sin(np.pi*(x%240)/240))**8)[None,:,None];D[:,W//2-10:W//2+10]*=.45;D[:40]*=.6;D[-40:]*=.6
    for a in(W//2-300,W//2+60):D[330:750,a:a+240]*=.72;D[342:738,a+12:a+228]*=1.18
    return np.clip(D,0,255).astype('u1')
def rewind(A,B,p):
    """the tape runs back: the picture slips and tears"""
    I=A if p<.5 else B;k=np.sin(np.pi*min(1,max(0,p)));o=np.roll(I,int(H*.5*k*k*(1 if p<.5 else -1)),0).astype('f4');g=np.random.default_rng(int(p*40))
    for _ in range(int(9*k)):y=g.integers(0,H-60);h=int(g.integers(8,46));o[y:y+h]=np.roll(o[y:y+h],int(g.integers(-160,160)),1)*.85+18
    return np.clip(o,0,255).astype('u1')
def sleep(A,B,p):
    """he falls asleep: the game itself goes dark that way"""
    k=1-lay.sm(p/.9);return (A.astype('f4')*k).astype('u1')
def tr_(name):
    if name in TR:return TR[name]
    import trans;f,a,b,k=trans.KIND[name];return (lambda A,B,p:f(A,B,p,**k)),a,b
TR={'tvoff':(tvoff,4,12),'doors':(doors,12,13),'rewind':(rewind,4,5),'sleep':(sleep,20,1)}
CUTS={j:tr_(c['tr']) for j,c in enumerate(C) if c['tr']}
def sayings():
    import say;o=[]
    for l in L:
        x=scene.sound(l['id']);n=int(round(l['len']*F))
        if x is None:lv,w=np.full(n,.5),np.linspace(0,1,n+1)[1:]
        else:lv,w=mic.loud(x),scene.words(x)
        o.append((l,int(round(l['at']*F)),lv,w))
    return o
TYPE=(scene.rec(19,1367.3),4.7)
SAY=sayings();MARKS=marks.build_marks();HA=('heh-heh','heheh')
def finish(I,i):
    """boards, then microphones with the words"""
    for a,n,f in MARKS:
        if a<=i<a+n:I=f(I,i-a)
    t=i/F;c=next(c for c in C if c['i0']<=i<c['i1'])
    if c['part']==26 and c['no']>=N26-2:return I
    st={'me':(0.,'',1.,0.,99,2),'fr':(0.,'',1.,0.,99,2)}
    for l,a,lv,w in SAY:
        n=len(lv);hold=10
        if a<=i<a+n+hold:
            d=i-a;s=l['text'];big=sum(ch.isupper() for ch in s)>.55*max(1,sum(ch.isalpha() for ch in s)) and len(s)>6;lol=s.lower().startswith(HA)
            st[l['who']]=(lv[d] if d<n else 0.,s,w[min(d,len(w)-1)] if d<n else 1.,1. if lol and d<n and lv[d]>.25 else 0.,d,3)
    u=t-TYPE[0] if TYPE else -1;mic.YM['me']=1022-int(62*lay.sm((u+.2)/.25)*(1-lay.sm((u-TYPE[1])/.25))) if TYPE and -.3<u<TYPE[1]+.3 else 1022   # the line in which he types stands there
    for who,(lv,s,w,b,d,z) in st.items():I=mic.draw(I,i,who,lv,s,w,b,d,z)
    return I
def frames(A,B):
    i=A
    while i<B:
        j=next(k for k,c in enumerate(C) if c['i0']<=i<c['i1']);c=C[j];e=min(B,c['i1']);q=pipe(c,i-c['i0'],e-i) if c['k'] in 'vix' else None;last=None
        for f in range(i,e):
            m=f-c['i0']
            if c['k']=='b':I=black(c,m)
            elif c['k']=='f':I=still(j,0)
            else:
                b=rd(q);last=dress(b.copy(),c,m) if b is not None else last
                if last is None:last=still(j,-1)
                I=last
            if j in CUTS and m<CUTS[j][2]:g,a,b=CUTS[j];I=g(still(j-1,-1),I,(m+a+1)/(a+b+1))
            elif j+1 in CUTS and f>=c['i1']-CUTS[j+1][1]:g,a,b=CUTS[j+1];I=g(I if C[j+1]['tr']=='sleep' else still(j,-1),still(j+1,0),(f-c['i1']+a+1)/(a+b+1))
            yield f,finish(I,f)
        if q:q.stdout.close();q.wait()
        i=e
def black(c,m):
    if c['part']==26 and c['no']==N26-2:return lay.stats(m,(('Heads Burned',51,6),('Signs Burned',1,34),('Customers',9,62),('Salad Bites',10,90),('Landlords',2,118)))
    return np.zeros((H,W,3),'u1')
def main(A,B,out,w=W,crf=18,preset='medium'):
    h=w*9//16;e=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{w}x{h}','-r',str(F),'-i','-','-an','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-threads','1','-preset',preset,'-crf',str(crf),'-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-f','mp4',out+'.part'],stdin=subprocess.PIPE)
    for i,I in frames(A,min(B,N)):e.stdin.write((I if w==W else cv2.resize(I,(w,h),interpolation=cv2.INTER_AREA)).tobytes())
    e.stdin.close();assert e.wait()==0;os.rename(out+'.part',out);print(out,'ok',flush=True)
if __name__=='__main__':
    if sys.argv[1]=='stills':
        from concurrent.futures import ThreadPoolExecutor
        R=[];T=[float(x) for x in sys.argv[3:]]
        for t in T:_,I=next(frames(int(t*F),int(t*F)+1));I=cv2.resize(I,(960,540),interpolation=cv2.INTER_AREA);cv2.putText(I,f'{t:.1f}',(850,530),0,.7,(0,255,255),2);R.append(I)
        while len(R)%2:R.append(R[0]*0)
        cv2.imwrite(sys.argv[2],np.vstack([np.hstack(R[k:k+2]) for k in range(0,len(R),2)]),[1,88])
    elif sys.argv[1]=='n':print(N)
    else:main(int(sys.argv[1]),int(sys.argv[2]),sys.argv[3],int(os.environ.get('WIDTH',W)),int(os.environ.get('CRF',18)),os.environ.get('PRESET','medium'))
