"""the first fifteen seconds of the whole film: what is coming, mischief and building in turns, two people talking.   TOUR=.. python3 reel.py OUT.mp4 [WIDTH] ; python3 reel.py sheet OUT.jpg sec [sec ..]
120 beats a minute, every cut on a beat (15 pictures). A joke gets two beats at least, a room two; the last one falls and the film begins."""
import sys,os,subprocess,wave;_d=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[_d]
import numpy as np,cv2
import film,scene,mic,say
from film import W,H,F,TK,RAW
film.SAY.clear()                                                                            # the words of the film stay out: the reel has its own
# (beats, kind, what, from second): F = the finished film, R = the recording, Z = one picture of it, the camera goes up to the words, T = a showcase shot, B = black
SEG=[(4,'F',None,144.95),(2,'F',None,24.2),(1,'R','tab',0),(1,'R','tab',1),(1,'R','tab',2),(1,'R','tab',3),(2,'T','bam',2.6),(3,'Z',None,1835.9),(4,'R',None,1837.02),(2,'T','bath2',1.6),(3,'T','rod',2.27),(6,'F',None,556.86),(.6,'B',None,0)]
HIT=[t-.06 for t in(635.0,635.3,635.75,636.45)]                                            # the four blows at the table, a little before each
T0=np.r_[0,np.cumsum([int(s[0]*15) for s in SEG])].astype(int);N=int(T0[-1])
S=[(k,x,HIT[int(a)] if x=='tab' else a) for _,k,x,a in SEG]
# second, who, line of act 4, from, to (seconds in the spoken line), faster, the words
SAY=[(.02,'me','06_06_me',0,None,1.10,'Heheheheh! Best day of my life!'),(3.0,'fr','09_09_fr',0,None,1,'Get.'),(3.5,'fr','09_10_fr',0,None,1,'Off.'),(4.0,'fr','09_11_fr',0,None,1,'My.'),(4.5,'fr','09_12_fr',0,None,1,'Table.'),
 (6.0,'me','21_07_me',.69,2.42,1.16,'Two hundred and fifty-five.'),(8.32,'me','21_12_me',.78,None,1,"Okay. It's a lot."),(10.72,'me','16_06_me',0,None,1.2,'You STOPPED lightning?!'),(12.0,'me','23_02_me',0,None,1.10,'I could build this in, like, a weekENNNNND-')]
def spoken():
    o=[]
    for t,w,i,a,b,f,s in SAY:
        x=scene.sound(i)[int(a*48000):None if b is None else int(b*48000)].copy();m=480;x[:m]*=np.linspace(0,1,m);x[-m:]*=np.linspace(1,0,m);x=say.faster(x,f) if f!=1 else x;o.append((t,w,x,s))
    return o
SP=spoken();LV=[(int(round(t*F)),w,mic.loud(x),scene.words(x),s) for t,w,x,s in SP]
def over(I,i):
    """the microphones with the words"""
    st={'me':(0.,'',1.,0.,99),'fr':(0.,'',1.,0.,99)};nxt={w:[a for a,q,*_ in LV if q==w]+[10**6] for w in st}
    for a,w,lv,wd,s in LV:
        n=len(lv);d=i-a;e=min(n+9,next(x for x in nxt[w] if x>a)-a)
        if 0<=d<e:st[w]=(lv[d] if d<n else 0.,s,wd[min(d,len(wd)-1)] if d<n else 1.,1. if s.startswith('Heheh') and d<22 else 0.,d)
    for w,(l,s,k,b,d) in st.items():I=mic.draw(I,i,w,l,s,k,b,d,3)
    return I
NIGHT=(255*(np.arange(256)/255)**(1/1.2)+.5).astype('u1')                                    # the fall, for small screens
def pictures(A=0,B=N):
    for j,(k,x,a) in enumerate(S):
        u,v=max(A,T0[j]),min(B,T0[j+1])
        if u>=v:continue
        if k=='F':f0=int(round(a*F));g=(I for _,I in film.frames(f0+u-T0[j],f0+v-T0[j]))
        elif k=='B':g=(np.zeros((H,W,3),'u1') for _ in range(u,v))
        elif k=='Z':I0=next(raw(x,'R',a,0,1));g=(near(I0,m) for m in range(u-T0[j],v-T0[j]))
        else:g=raw(x,k,a,u-T0[j],v-T0[j])
        for i,I in zip(range(u,v),g):yield i,over(I if j<len(S)-2 else cv2.LUT(I,NIGHT),i) if k in 'FRZ' or x=='rod' else I
def near(I,m):
    """the axe and what is written on it: up to it, then on, slowly"""
    p=film.lay.sm((m-5)/11);z=1+.72*p+.0035*max(0,m-16);w,h=W/z,H/z;cx=W/2+(1500-W/2)*p;cy=H/2+(840-H/2)*p;x=min(max(cx-w/2,0),W-w);y=min(max(cy-h/2,0),H-h)
    return cv2.warpAffine(I,np.array([[z,0,-x*z],[0,z,-y*z]],'f4'),(W,H),flags=cv2.INTER_CUBIC)
def raw(x,k,a,m0,m1):
    c=dict(k='i',name=x,a=a) if k=='T' else dict(k='v',a=a,speed=1);q=film.pipe(c,m0,m1-m0);last=None
    for m in range(m0,m1):
        b=film.rd(q);last=b.copy() if b is not None else last;I=last
        if k=='T' and m<7:z=1+.05*(1-m/7)**2;w,h=int(W/z),int(H/z);I=cv2.resize(I[(H-h)//2:(H+h)//2,(W-w)//2:(W+w)//2],(W,H),interpolation=cv2.INTER_LINEAR)   # lands on the beat
        yield I
    q.stdout.close();q.wait()
def sound(out):
    """tune, blows, the game's own sounds of these seconds, the voices"""
    s=open(_d+'/sound.py').read();g={'__file__':_d+'/sound.py','__name__':'reel'};a=s[:s.index('# --- the recording')];assert "LEN=CL[-1]['i1']/30" in a
    exec(a.replace("LEN=CL[-1]['i1']/30",f'LEN={N/30}'),g);exec(s[s.index('def box('):s.index('B=(M*.60')],g)
    R,mc,add,fxs,note,walk,tip,GA=[g[k] for k in('R','mc','add','fxs','note','walk','tip','GA')];import ears;beat=lambda b:b/2
    for j,(k,x,a) in enumerate(S):
        if k in 'BZ':continue
        t=T0[j]/30;d=(T0[j+1]-T0[j])/30
        if k=='F':c=next(c for c in film.C if c['at']<=a<c['at']+c['len']);a=c['a']+a-c['at'] if c['k']=='v' else None
        if k=='T' or a is None:continue
        y=ears.heard(a,d)*2.2;m=480;y[:m]*=np.linspace(0,1,m)[:,None];y[-m:]*=np.linspace(1,0,m)[:,None];add(y,t,1.,bus=GA)
    walk(0,5.98,(6,11,3,13),.75,drum=2,dens=2);tip(6.,7.4,.9)                                          # it runs, listens, falls silent for the axe, runs on, and is gone when he falls
    for j in range(4):note('bd',3+.5*j,12,.9);note('bass',3+.5*j,(1,1,1,-4)[j],.6);fxs('thud',3+.5*j,.45)
    for t,n in((2.,13),(5.,18),(9.5,13)):note('bell',t,n,.3);note('bell',t,n+5,.2);fxs('whoosh',t,.22,d=.25,peak=.7)
    fxs('impact',8.0,1.);add(mc('random/break',.7),8.0,.5)
    walk(9.5,13.3,(6,11),.75,drum=2,dens=2);fxs('impact',10.7,.8);add(mc('random/break',.6),10.7,.4);fxs('rumble',10.75,.5)
    u=np.arange(int(1.55*R))/R;f=1500*(160/1500)**(u/1.55);y=np.sin(2*np.pi*np.cumsum(f)/R)*np.minimum(1,u/.05)*.10;add(np.stack([y,y],1).astype('f4'),13.42,1.);fxs('impact',15.0,1.1);fxs('thud',15.0,1.);add(mc('damage/fallbig'),15.0,1.)
    n=int(N/30*R);X=[(t,x,-.16 if w=='me' else .16) for t,w,x,_ in SP];V=say.bus(X,n);M,MU=g['M'],g['MU'];comp=g['comp']
    B=(M*.60+GA+MU*.85)[:n];B*=10**(-19/20)/np.sqrt((B**2).mean());B=comp(B,-21,2.2,.12);dk=say.duck(V[:,0]+V[:,1],-6)[:,None];x=B*dk*.85+V;x*=10**(-17.2/20)/np.sqrt((x**2).mean());x=np.tanh(x*1.05)*.92
    w=wave.open(out,'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(R);w.writeframes((np.clip(x,-1,1)*32767).astype('<i2').tobytes());w.close()
if __name__=='__main__':
    if sys.argv[1]=='sheet':
        R=[]
        for t in sys.argv[3:]:i=int(float(t)*F);I=next(pictures(i,i+1))[1];I=cv2.resize(I,(960,540),interpolation=cv2.INTER_AREA);cv2.putText(I,t,(450,30),0,.8,(0,255,255),2);R.append(I)
        R+=[R[0]*0]*(-len(R)%3);cv2.imwrite(sys.argv[2],np.vstack([np.hstack(R[k:k+3]) for k in range(0,len(R),3)]),[1,86]);sys.exit()
    o=sys.argv[1];w=int(sys.argv[2]) if len(sys.argv)>2 else 1920;h=w*9//16;sound(o+'.wav');print('sound',N/30,'s ; blows',np.round(HIT,2),flush=True)
    if os.environ.get('ONLY')=='sound':sys.exit()
    e=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{w}x{h}','-r',str(F),'-i','-','-i',o+'.wav','-vf','scale=out_color_matrix=bt709:out_range=tv','-af','aresample=192000,alimiter=limit=0.68:attack=2:release=60:level=false,aresample=48000','-c:v','libx264','-preset','medium','-crf','16','-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:a','aac','-b:a','320k','-movflags','+faststart',o],stdin=subprocess.PIPE)
    for i,I in pictures():e.stdin.write((I if w==W else cv2.resize(I,(w,h),interpolation=cv2.INTER_AREA)).tobytes())
    e.stdin.close();assert e.wait()==0;print(o,'ok')
