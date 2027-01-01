# Sound of the showcase: Haggstrom from its first to its last note, uncut, and under it only what the picture really does (steps, fire, water, candles).
#   snd.py OUT.wav [--no-music]
import os,sys,json,subprocess;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import cut as C;from shots import *
R=48000;LEN=C.END/30;N=int((LEN+1)*R);FX=np.zeros((N,2),'f4');MU=np.zeros((N,2),'f4');A=os.path.realpath(D+'mc')+'/assets/';IX=json.load(open(A+'indexes/34.json'))['objects'];rng=np.random.default_rng(7);_c={}
def dec(a):return np.frombuffer(subprocess.run(['ffmpeg','-v','error',*a,'-f','f32le','-ac','2','-ar',str(R),'-'],capture_output=True,check=True).stdout,'f4').reshape(-1,2).copy()
def mc(n,sp=1.):
    if n not in _c:
        p=D+'opening/snd/'+n.replace('/','_')+'.ogg';h=IX[f'minecraft/sounds/{n}.ogg']['hash']
        if not os.path.exists(p):subprocess.run(['curl','-sSf','--max-time','20','-o',p,f'https://resources.download.minecraft.net/{h[:2]}/{h}'],check=True)      # the game's own files, kept out of the repository
        _c[n]=dec(['-i',p])
    x=_c[n]
    if sp!=1:t=np.arange(0,len(x)-1,sp);i=t.astype(int);a=(t-i)[:,None];x=x[i]*(1-a)+x[i+1]*a
    return x
def lp(x,f):
    X=np.fft.rfft(x,axis=0);q=np.fft.rfftfreq(len(x),1/R);return np.fft.irfft(X/(1+(q/f)**4)[:,None]**.5,len(x),axis=0).astype('f4')
def add(x,t,g=1.,pan=0.,bus=None,cut=None):
    bus=FX if bus is None else bus;x=x*g*np.array([min(1,1-pan),min(1,1+pan)],'f4');x=lp(x,cut) if cut else x;i=int(t*R)
    if i<0:x=x[-i:];i=0
    x=x[:max(0,N-i)];bus[i:i+len(x)]+=x
def bed(n,t0,t1,g,fi=.4,fo=.4,cut=None,sp=1.):
    """a sound that lasts: repeated with soft joins, faded in and out"""
    x=mc(n,sp);L=int((t1-t0)*R);o=np.zeros((L,2),'f4');f=min(len(x)//3,R//3);w=np.ones(len(x));w[:f]=np.linspace(0,1,f);w[-f:]=np.linspace(1,0,f);p=0;y=x*w[:,None]
    while p<L:k=min(len(y),L-p);o[p:p+k]+=y[:k];p+=len(y)-f
    e=np.ones(L);a,b=int(fi*R),int(fo*R);e[:a]*=np.linspace(0,1,a);e[L-b:]*=np.linspace(1,0,b);add(o*e[:,None],t0,g,cut=cut)
T0=lambda n,t=0:BT(SH[n]['b0'])+t
T1=lambda n,t=0:BT(SH[n]['b1'])+t
# steps of everybody who walks: one each 1.55 blocks, as loud as he is near
GROUND=dict(hall='sand',gate='sand',liv1='stone',liv2='stone',lib='stone',kit2='sand',bed2='wood',off1='stone',up='sand')
for n,s in SH.items():
    if n not in GROUND:continue
    L=(s['b1']-s['b0'])*T
    for g in s['fig']:
        if not callable(g.pos):continue
        ts=np.arange(-.3,L,1/60);P=np.array([g.pos(t) for t in ts]);d=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0)[:,[0,2]].T))]
        for k in range(1,int(d[-1]/1.55)+1):
            i=int(np.searchsorted(d,k*1.55));c=C.view(n,ts[i]) if os.path.exists(D+f'shots/{n}.key') else None
            if c is None:continue
            v=P[i]-c[:3];r=np.linalg.norm(v);pan=float(np.clip(v@right(c[3])/max(r,1),-.8,.8));t=T0(n,ts[i])
            if ts[i]>=0:add(mc(f'step/{GROUND[n]}{rng.integers(1,5)}',rng.uniform(.92,1.05)),t,.42*min(1,3.2/max(r,1.5)),pan)
def puff(t,g=.16):add(mc('random/fizz',rng.uniform(1.25,1.5)),t,g*.55,cut=5000)           # a candle goes out
for k in range(8):                                                                          # the mosaic comes clear: a soft wooden tick under each note
    add(mc('random/click',1.5+.06*k),PH+k*T,.07)
for b in range(4):add(mc('fire/ignite',1.1+.05*b),T0('well',B(b)),.26);add(mc(f'block/candle/ambient{b+1}'),T0('well',B(b)+.1),.5)
for a,b,g in(('liv3','liv3',.5),('mich1','mich1',.5)):bed('fire/fire',T0(a),T1(b),g*.5,.15,.15)
for k in range(6):add(mc(f'block/campfire/crackle{k%6+1}'),T0('mich2',.3+.65*k),.3)
bed('block/enchantment_table/enchant1' if 'minecraft/sounds/block/enchantment_table/enchant1.ogg' in IX else 'block/beacon/ambient',T0('ench'),T1('ench'),.18,.1,.3)
add(mc('item/book/open_flip1') if 'minecraft/sounds/item/book/open_flip1.ogg' in IX else mc('block/chiseled_bookshelf/insert1'),T0('ench',.5),.35)
for t,g in((.25,.5),(1.,.5)):add(mc('entity/player/attack/sweep2',1.1),T0('fence1',t),g*.3)
for t,n,g in((.30,'entity/player/attack/sweep1',.45),(.45,'entity/player/attack/weak1',.4),(.72,'block/anvil/land' if 'minecraft/sounds/block/anvil/land.ogg' in IX else 'random/anvil_land',.10),(1.2,'entity/player/attack/crit1',.6),(1.22,'damage/hit1',.5)):add(mc(n,1.25 if 'anvil' in n else 1.),T0('fence2',t),g*.34)
bed('ambient/underwater/underwater_ambience',T0('bath1'),T1('bath2'),.10,.3,.3,cut=1200)
for k,t in enumerate((.5,1.7,2.9,4.6,6.1,7.2)):add(mc(f'liquid/swim{k%4+5}',.9),T0('bath1',t),.10,(-1)**k*.3)
bed('fire/fire',T0('kit1'),T1('kit1'),.2,.1,.1)
for t in(.5,1.3,2.1,2.9):add(mc(f'random/eat{rng.integers(1,4)}'),T0('kit1',t)-.02,.0)
for n,o in(('rest2',0),('rest4',0)):
    for k in range(4):add(mc(f'random/eat{k%3+1}',rng.uniform(.9,1.05)),T0(n,.4+.62*k),.16,(-1)**k*.3)
# the cinema: my recording with its own sound, close at first, then out of his loudspeakers
a=dec(['-ss','137.4','-t','2.7','-i',D+'../ME_cave_hut_1080p_no_music.mp4']);b_=dec(['-ss','126.2','-t','5','-i',D+'../ME_cave_hut_1080p_no_music.mp4']);x=np.concatenate([a,b_]);m=int(.2*R);L=int((T1('film2')-T0('film1'))*R);x=x[m:m+L];u=np.clip((np.arange(len(x))/R-B(4))/1.6,0,1)[:,None]
pk=max(.05,float(np.percentile(np.abs(x),99.7)));x=x/pk*.17;e=np.ones(len(x));e[:600]=np.linspace(0,1,600);e[-9600:]=np.linspace(1,0,9600);far=lp(x,1700);add((x*(1-u)+far*.55*u)*e[:,None],T0('film1'),1.)
for k in range(4):add(mc('step/cloth1' if 'minecraft/sounds/step/cloth1.ogg' in IX else 'step/wood1'),T0('film1',4.1+.5*k),.4,.3)
# night: lamp after lamp
for n,bs in(('off1',(1,2,3,4)),('off2',(.5,1.5,2.5,3.5,4.5)),('off3',(1.5,2.5,3.5)),('off4',(5,))):
    for b in bs:puff(T0(n,B(b)),.22)
bed('ambient/underwater/underwater_ambience',T0('off4',B(6)),T0('deep1',B(15)),.16,3,.3,cut=500)
for k in range(5):add(mc('random/breath',.72),T0('off4',1.2+2.6*k),.055 if k<4 else .04,cut=1500)
# through the glass
t=T0('deep2');add(mc('ambient/underwater/enter1'),t-.25,.26);bed('ambient/underwater/underwater_ambience',t-.3,T1('deep4',.2),.42,.3,.4)
for k,(n,g) in enumerate((('bubbles1',.5),('bass_whale1',.35),('bubbles3',.4),('animal1',.3),('bubbles5',.4))):add(mc('ambient/underwater/additions/'+n),t+.4+2.3*k,g,(-1)**k*.4)
bed('block/bubble_column/upwards_ambient1' if 'minecraft/sounds/block/bubble_column/upwards_ambient1.ogg' in IX else 'block/bubble_column/bubble1',T0('lift'),T1('lift'),.5,.1,.2);add(mc('liquid/splash2',.9),T0('lake3',1.2),.32)
bed('ambient/underwater/underwater_ambience',T0('lake1'),T1('lake3'),.10,.5,.5,cut=700);add(mc('block/beacon/activate',.8),T0('lake1',.2),.18)
# outside: a little wind over the sand, made here
a,b=T0('night'),T1('dawn3');n=int((b-a)*R);x=rng.normal(size=(n,2));X_=np.fft.rfft(x,axis=0);q=np.fft.rfftfreq(n,1/R);x=np.fft.irfft(X_*np.exp(-((np.log2(np.maximum(q,1)/420))/1.1)**2)[:,None],n,axis=0);t_=np.arange(n)/R
x*=((.55+.25*np.sin(.9*t_+1)+.2*np.sin(.37*t_))*np.clip(t_/3,0,1)*np.clip((b-a-t_)/3,0,1))[:,None]/x.std();add(x.astype('f4'),a,.0042)
if '--no-music' not in sys.argv:
    M=os.environ.get('MUSIC') or sys.exit('MUSIC=/path/haggstrom.ogg, or --no-music');m=dec(['-i',M]);k=int(.35*R);add(m,0,1.,bus=MU)
    e=np.ones(N);a,b=int((LEN-3.)*R),int(LEN*R);e[a:b]=np.linspace(1,0,b-a);e[b:]=0;MU*=e[:,None]
g=float(os.environ.get('FXGAIN','1.4'));X=MU+FX*g;e=np.ones(N);b=int(LEN*R);e[b-R//2:b]=np.linspace(1,0,R//2);X=(X*e[:,None])[:b]
import wave;w=wave.open(sys.argv[1],'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(R);w.writeframes((np.clip(X,-1,1)*32767).astype('<i2').tobytes());print('fx rms',20*np.log10(np.sqrt((FX[:b]**2).mean())*g+1e-9),'music rms',20*np.log10(np.sqrt((MU[:b]**2).mean())+1e-9),'peak',float(np.abs(X).max()))
