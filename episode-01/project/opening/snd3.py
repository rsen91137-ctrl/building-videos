# sound of the second cut of the opening (open3.py). Own tune on note block samples, stops for every joke ; the recordings' own sound under the first-person bits ; a new clip is heard three frames before it is seen
import os,sys;os.environ['LANG_']='en';sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import open3 as Q
src=open(Q.S+'opening/snd1.py').read();exec(src[:src.index('# ---- note block tune')].replace('N=int(16.74*R)+R','N=int(Q.END/30*R)+2*R'))
def note(k,t,s,g):add(mc('note/'+k,nt(s)),t,g,bus=MU)
v4=open(Q.S+'commentary_v2/snd.py').read();a=v4.index('# ================= tune');exec(v4[a:v4.index('\ndef here(f)')])                # walk, arp, tip, chord, ouch ... of the film: one sound for the whole episode
T=lambda n,k=0:(Q.B(n)+k)/30
E=lambda n:Q.Z(n)/30
def clip(f,t,d,at,g,e=.1):x=ld(S+f'clip/{f}.mp4',('-ss',str(max(0,t-e)),'-t',str(d+e))).copy();m=int(.03*R);x[:m]*=np.linspace(0,1,m)[:,None];x[-m:]*=np.linspace(1,0,m)[:,None];add(x,at-e,g)
# ---- the question
for t,s in((0,6),(.5,9),(1.,6),(1.25,5),(1.5,3)):note('bass',t,s,.55)
for t,s in((.25,18),(.75,21),(1.25,18),(1.75,15)):note('xylobone',t,s,.16)
fxs('whoosh',.05,.35)
for k,r in zip(Q.QA,(.85,1.,1.15)):add(mc('random/pop',r),F(k),.5)
for w in(0,1):
    for j,t in enumerate(LN.beats(TM['ask'][w])):add(mc('random/click',1.7+.2*w+.04*(j%3)),float(np.interp(t,[0,15,75],[0,.5,2.])),.10)
i0=T('idea');[note('bell',i0+d,s,.34) for d,s in((0,13),(.08,17),(.16,20),(.26,25))];add(mc('random/click'),i0,.5);add(mc('random/orb',.8),i0,.35);fxs('whoosh',i0+.15,.3,d=.4,peak=.4)
# ---- the three places
for t in(T('idea',15),T('jh'),T('vh')):fxs('impact',t,.62);add(mc('random/pop',.7),t,.4)
t=T('sh');fxs('whoosh',t-9/30,.4,d=.35,peak=.7);[add(mc(f'dig/stone{n}',.8),t-d/30,.9) for d,n in((6,1),(4,2),(2,3))];add(mc('random/break',.75),t,.8);fxs('impact',t,.5);[add(mc(f'dig/stone{j%3+1}',.7+.1*j),t+(2+2*j)/30,.35) for j in range(6)]
clip('cave',2.72,.66,t,3.2,0);[add(mc('dig/stone2',.95),T('c3',k),.6) for k in(2,16)]
clip('cave',11.,1.6,T('c4'),2.2);[add(mc('random/pop',1.3+.1*k),T('c4',4+7*k),.16) for k in range(4)]
walk(T('sh'),E('c4')-.02,(6,1),.9,drum=2,dens=2)
t=T('jc');fxs('whoosh',t-.1,.5,d=.35,peak=.75);add(mc('dig/wood1',.7),t,1.);add(mc('random/break',.9),t,.45);fxs('impact',t,.4);clip('jungle',3.2,1.2,t,3.,0)
walk(T('jh'),E('j1')-.02,(3,1),.9,drum=2,dens=2)
add(mc('dig/wood2',.8),T('j4'),.8);add(mc('random/pop',.85),T('j4',11),.6)                 # the tree does not fall. No music
walk(T('vh'),E('v3')-.02,(6,9),1.,drum=2,dens=2)
t=T('vc');fxs('whoosh',t-.1,.5,d=.3,peak=.75);add(mc('entity/player/attack/sweep1'),t,.8);clip('village',3.2,.4,t,1.,0)
for k,n in((1,1),(13,2)):add(mc(f'mob/villager/hit{n}'),T('v3',k),.75);add(mc('entity/player/attack/strong1'),T('v3',k),.7)
t=T('v2');[(add(mc('mob/irongolem/walk1',.7),t+d,1.),fxs('thud',t+d,.5)) for d in(0,.2)];note('didgeridoo',t+.23,1,.3);note('bass',t+.23,1,.5)
t=T('v4',4);add(mc('mob/irongolem/throw'),t,1.1);add(mc('entity/player/attack/knockback1',.8),t,1.);fxs('impact',t,1.);fxs('whoosh',t+.3,.4,d=.8,peak=.4)
t=T('v5');fxs('impact',t,.7);add(mc('random/click'),t,.4);[note('bass',t+d,s,.5) for d,s in((.15,1),(.5,0),(.85,-1))];note('didgeridoo',t+.15,6,.35)
# ---- Respawn: button, blocks
j=Q.J/30;add(mc('random/click_stereo'),j-.27,.9);[(add(mc('note/hat',.7+.12*k),j-.17+k/30,.22),add(mc('note/hat',1.3-.1*k),j+k/30,.18)) for k in range(5)];add(mc('random/levelup',1.1),j,.22)
# ---- the two of them
p1,p2=Q.P1/30,Q.P2/30
walk(T('s1',0),T('s3')-.03,(6,9,4,1),1.15)
t=T('s3',2);[note('didgeridoo',t+d,s,.22) for d,s in((0,1),)];note('bass',t,1,.6);[note('xylobone',t+d,s,.18) for d,s in((.5,13),(.75,12),(1.,11))]                    # what is at stake
walk(T('s4'),p1-.05,(6,11),1.1)
for n in('s2','s3','s4'):add(mc('step/cloth1',.95),T(n),.45)
add(mc('random/pop',.8),T('s2',24),.55);add(mc('step/cloth2',.9),T('s5')+.15,.6);add(mc('step/cloth1',.9),T('s5',18),.7)
fxs('whoosh',p1-1/30,.5,d=.22,peak=.8);add(mc('entity/player/attack/strong1',.95),p1,1.);add(mc('damage/hit1'),p1,.9);fxs('impact',p1,.62);fxs('thud',p1,.7);add(mc('step/cloth2',.8),p1+.47,.8)
for k in range(3,42,6):add(mc('step/cloth1',1.2),T('bro',k),.6)
fxs('whoosh',T('s7',3),.5,d=.3,peak=.6)
add(mc('entity/player/attack/knockback1',.85),p2,1.1);add(mc('entity/player/attack/strong2',.8),p2,1.);add(mc('damage/hit2',.95),p2+.03,1.);fxs('impact',p2,1.);fxs('rumble',p2+.07,.25,d=.9);fxs('whoosh',p2+.47,.4,d=.6,peak=.4);add(mc('damage/fallbig',.95),p2+.83,.85);fxs('thud',p2+.83,.7)
# ---- his cave: proud, but a machine has put blocks over it ; mine: every note sadder than the one before
t=T('his',7);fxs('impact',t,.6);fxs('thud',t,.6)
for d,ns in((0,(6,10,13,18)),(8,(8,12,15,20)),(16,(11,15,18,23))):
    for n in ns:note('pling',t+d/30,n,.17);note('bell',t+d/30,n,.10)
    note('bass',t+d/30,ns[0],.5);note('bd',t+d/30,12,.5)
for k in range(12):note('bit',T('his')+.04*k,(24,12,20,9,22,14)[k%6],.05)
m=mc('fire/fire')[:int(1.9*R)].copy();q=int(.2*R);m[:q]*=np.linspace(0,1,q)[:,None];m[-q:]*=np.linspace(1,0,q)[:,None];add(m,T('his'),1.)
add(mc('random/click',1.1),T('his',25),.5)
t=T('my');add(mc('block/wooden_door/open1'),t+.15,.8);x=ld(S+'../ME_cave_hut_1080p_no_music.mp4',('-ss',str(Q.HT0),'-t','2.7','-vn')).copy();q=int(.02*R);x[:q]*=np.linspace(0,1,q)[:,None];x[-q:]*=np.linspace(1,0,q)[:,None];add(x,t,1.1)
add(mc('dig/wood2',.9),t+15/30,.7);add(mc('random/break',1.4),t+25/30,.35);[note('didgeridoo',t+d/30,s+4,.26) or note('xylobone',t+d/30,s,.16) for d,s in((16,10),(25,9))]
ouch(T('my',72))
# ---- title
t=T('title');fxs('whoosh',t+5/30,.6,d=.45,peak=.85);fxs('impact',t+6/30,.8);add(mc('random/pop',.8),t+13/30,.45);add(mc('random/pop',1.),t+21/30,.45)
for k in range(7):note('snare' if k%2 else 'bd',t+(6+4.3*k)/30,12,.34+.02*k)
v=t+Q.VS/30;fxs('impact',v,1.);add(mc('entity/player/attack/strong1',.7),v,.8);add(mc('random/break',.6),v,.4);chord(v,(6,13,18,22),1.2);note('bd',v,12,.8);note('bass',v,6,.6)
for k in range(6):add(mc('random/click',.7+.06*k),t+(40+1.3*k)/30,.45);                      # his neck
add(mc('random/pop',.6),t+50/30,.7);chord(t+50/30,(11,18,23,25),.8)
# ---- the words. DUB=1: spoken (tour/voices.py me open), the little clicks of the letters stay away
DUB=os.environ.get('DUB')=='1';SAY=[]
if DUB:
    sys.path.append(S+'tour');import say
    st=[c['t'][0]/30 for c in Q.CAP];J=[(0,.25,2.05,'me'),(1,2.55,.95,'me'),(4,T('jh')+.08,.95,'me')]+[(c+(2 if c<2 else 3),st[c],(st[c+1] if c+1<len(st) else st[c]+1.6)-st[c]+.06,Q.CAP[c]['who']) for c in range(len(st))]
    for k,t0,room,w in J:
        p_=say.V+f'open_{k:03d}_{w}.wav'
        if not os.path.exists(p_):print('--',k,w);continue
        y,f_,o_=say.fit(say.load(p_),room);SAY.append((t0,y,k,w));print(f'{k:2d} {w} at {t0:5.2f} room {room:.2f} len {len(y)/R:.2f} speed {f_:.2f} over {o_:.2f}')
BEEP=0
for t0,y,k,w in SAY:
    if k==14:g_=max(say.gaps(y,.04),key=lambda q:q[1]-q[0],default=(int(.8*R),)*2);BEEP=t0+(g_[0]+g_[1])/2/R-.18
for c in Q.CAP:
    for j_,t in enumerate(LN.beats(c['t'])):
        if DUB and c['ein'] in('pop','turn','ego','type'):continue
        e=c['ein'];r=1.05 if c['who']=='me' else 1.5
        if e in('pop','turn','ego'):add(mc('random/click',r*(1.6+.04*(j_%3))),F(t),.10)
        elif e=='stone':add(mc(f'dig/stone{j_%3+1}',1.1+.04*j_),F(t+4),.28)
        elif e=='type':add(mc('random/click',1.35),F(t),.13)
        elif e=='clash' and j_==0:fxs('thud',F(t+7),.6);add(mc('random/break',.9),F(t+7),.25)
        elif e in('yell','scream'):fxs('thud',F(t),.8);add(mc('random/break',1.6),F(t),.07)
    k=[q for q,w in enumerate(c['txt']) if w=='§']
    if k:l=int(.36*R);y=.3*np.sin(2*np.pi*1000*np.arange(l)/R);m=240;y[:m]*=np.linspace(0,1,m);y[-m:]*=np.linspace(1,0,m);add(np.stack([y,y],1).astype('f4'),(F(c['t'][k[0]]) if not BEEP else BEEP),1.)
# ---- never digital silence
n=int(Q.END/30*R);g=np.random.default_rng(2);y=np.fft.irfft(np.fft.rfft(g.normal(size=n))*np.exp(-(np.fft.rfftfreq(n,1/R)/420.)**1.1)*(np.fft.rfftfreq(n,1/R)>70),n);y/=np.sqrt((y**2).mean());add(np.stack([y,np.roll(y,900)],1).astype('f4'),0,.006)
x=(M+.85*MU)[:n];x*=10**(-15/20)/np.sqrt((x**2).mean());
if DUB:v=say.bus([(t0,say.level(y,-15. if k in(14,16) else -16.5),.16 if w=='fr' else -.1) for t0,y,k,w in SAY],len(x));x=x*.72*say.duck(v[:,0]+v[:,1],-8)[:,None]+v
x=np.tanh(x*1.05)*.92;m=int(.25*R);x[-m:]*=np.linspace(1,0,m)[:,None]
w=wave.open(S+'opening/open3.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(R);w.writeframes((x*32767).astype('<i2').tobytes());w.close();x=x[:len(x)//24000*24000]
print('half-second dB',(20*np.log10(np.sqrt((x.reshape(-1,R//2,2)**2).mean((1,2)))+1e-6)).round().astype(int).tolist(),'peak',round(float(abs(x).max()),3))
