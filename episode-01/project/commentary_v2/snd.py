# sound of the film: the recording's own sound (real speed = untouched) carries it; own small tune (note block samples) lies under it per scene and stops for the jokes; a few effects
import sys,os,wave,subprocess;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from src import *
src_=open(S+'opening/snd1.py').read();src_=src_[:src_.index('# ---- note block tune')].replace('import lines as LN;','').replace('LANG=os.environ.get(\'LANG_\',\'zh\');TM=LN.times(LANG)','').replace('N=int(16.74*R)+R','N=int(END/30*R)+2*R')
exec(src_)
add_=add
def add(x,t,*a,**k):
    if t<END/FPS+1:add_(x,t,*a,**k)                                                    # clips that are not in this film make no sound
def note(k,t,s,g):add(mc('note/'+k,nt(s)),t,g,bus=MU)
GA=np.zeros((N,2),'f4')
raww=np.frombuffer(wave.open(S+'commentary/raw.wav').readframes(10**9),'<i2').reshape(-1,2).astype('f4')/32768
def stretch(x,r):
    if abs(r-1)<.02 or len(x)<2000:return x
    c=[];q=r
    while q>2:c.append(2.);q/=2
    c.append(q);return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-f','f32le','-ar','48000','-ac','2','-i','-','-af',','.join(f'atempo={v:.5f}' for v in c),'-f','f32le','-'],input=x.tobytes(),capture_output=True,check=True).stdout,'<f4').reshape(-1,2)
MO=np.load(V+'data/motion.npy') if os.path.exists(V+'data/motion.npy') else None
def gain(y,want=-28,most=12):
    """the recording is loud when something is hit and nearly silent on a walk: brought together, clip by clip"""
    w=int(.05*R);e=np.sqrt((y[:max(w,len(y)//w*w)].reshape(-1,w,2)**2).mean((1,2)));return 10**(min(most,max(0,want-20*np.log10(np.percentile(e,94)+1e-6)))/20)
# ---- recording: louder where it is the only thing to hear, quiet under the quick mining
VOL={'dig1':.8,'dig3':.7,'wall':.8,'recess':.7,'coal2':.9,'coal1':.8,'mouth':.9,'ride':1.15,'fight':1.1,'again':1.1,'fire':1.1}
EARLY=.10                                                                             # a new clip is heard a moment before it is seen: that joins plain cuts better than any effect
for n,a,b,K in ME:                                                                    # stretch by stretch, exactly where its pictures are
    if K[0][1]==K[1][1] or n in INS or n=='spear':continue
    i0,i1=first(a),first(b);v=VOL.get(n,1.)
    if n=='dead':x=raww[int(K[0][1]*R):int((K[0][1]+b-a)*R)].copy();Q=[(i0,x)]
    else:
        e=EARLY if n not in('wood1','fight','again','back','ride','splat','home','out') else 0;x0=PTS[int(fpos(i0))]-e;Q=[(i0-e*FPS,raww[int(x0*R):int((x0+e+(i1-i0)/FPS)*R)+500].copy())]
    g=gain(np.concatenate([x for _,x in Q])) if v>=.6 else 1.
    for f,y in Q:
        m=min(2400,len(y)//4)
        if m<10:continue
        y[:m]*=np.linspace(0,1,m)[:,None];y[-m:]*=np.linspace(1,0,m)[:,None];add(y,f/FPS,v*g,bus=GA)
rg=np.random.default_rng(5)
def dig(t,g=.5,p=1.,pan=0.,k='stone'):add(mc(f'dig/{k}{rg.integers(1,4)}',p*rg.uniform(.92,1.08)),t,g,pan=pan)
def tone(f0,f1,d,g,t,curve=1.,vib=0.,pan=0.):                                           # slide whistle
    n=int(d*R);u=np.arange(n)/n;f=f0*(f1/f0)**(u**curve)*(1+vib*np.sin(2*np.pi*6.5*u*d));p=2*np.pi*np.cumsum(f)/R;x=np.sin(p)+.22*np.sin(2*p)+.05*np.sin(3*p)+.05*rg.standard_normal(n)*.3;e=np.minimum(1,np.minimum(u*d/.05,(1-u)*d/.07));x=(x*e).astype('f4');add(np.stack([x,x],1),t,g,pan=pan)
def scratch(t,g=.5):                                                                  # the record stops
    n=int(.42*R);u=np.arange(n)/R;f=np.interp(u,[0,.09,.2,.42],[900,2600,700,120]);x=rg.standard_normal(n);y=np.zeros(n);lo=bp=0.
    for i in range(n):
        gk=2*np.sin(np.pi*min(f[i],7000)/R);lo+=gk*bp;hi=x[i]-lo-.35*bp;bp+=gk*hi;y[i]=bp
    y=y*np.interp(u,[0,.01,.1,.12,.2,.42],[0,1,.9,.5,1,0]);y=(y/abs(y).max()).astype('f4');add(np.stack([y,y],1),t,g)
# ================= tune, 120 bpm, F#-scale of the note blocks. quarter = .5 s
def walk(a,z,roots,v=1.,drum=0,lead='harp',dens=1):
    t=a;k=0
    while t<z-.02:
        q=k%16;r=roots[(k//8)%len(roots)]
        if k%4==0:note('bass',t,r,.46*v)
        if k%8 in(3,6):note('bass',t,r+(7 if k%8==3 else 12),.30*v)
        if k%4==2:note('hat',t,14,.11*v);note(lead,t,r+16-(1 if r in(3,8,10) else 0),.13*v);note(lead,t,r+19,.11*v)
        if dens>1 and k%8 in(0,3,5,7):note('pling' if q<8 else 'xylobone',t,r+[12,16,19,24][(k//2+k//8)%4]-(1 if r in(3,8,10) and (k//2+k//8)%4==1 else 0),.11*v)
        if drum:
            if k%8 in((0,5) if drum>1 else (0,)):note('bd',t,12,.55*v)
            if k%8==4:note('snare',t,12,.26*v)
            if k%2==1 and drum>1:note('hat',t,18,.07*v)
        t+=.25;k+=1
def arp(a,z,ch,v=1.,ins='pling'):
    t=a;k=0
    while t<z-.02:
        c=ch[int((t-a)//2)%len(ch)];n=c[(0,2,1,3,2,1,3,2)[k%8]];note(ins,t,n,.16*v);note('bell',t,n+(0 if n>12 else 12),.07*v) if k%2==0 else None
        if k%8==0:note('bass',t,c[0]-(12 if c[0]>=12 else 0),.45*v)
        t+=.25;k+=1
def tip(a,z,v=1.):                                                                    # on tiptoe
    t=a;k=0
    while t<z-.02:
        r=(1,1,2,0)[(k//4)%4]
        if k%2==0:note('bass',t,r+(0 if k%4==0 else 7),.42*v);note('hat',t+.25,20,.05*v)
        if k%4==3:note('xylobone',t,r+12,.16*v);note('xylobone',t+.125,r+15,.12*v)
        t+=.25;k+=1
def gallop(a,z,v=1.):                                                                 # banjo on horseback
    t=a;k=0
    while t<z:
        r=(6,6,11,1)[(k//12)%4];q=k%6
        if q in(0,2,3,5):note('banjo',t,r+(0,0,12,7,0,16)[q]+(12 if r<6 else 0),.19*v)
        if q in(0,3):note('bass',t,r if q==0 else r+7,.34*v);note('hat',t,15,.10*v)
        t+=1/6;k+=1
def chord(t,ns,v=1.):
    for n in ns:note('pling',t,n,.17*v);note('bell',t,n,.09*v)
    note('bass',t,ns[0]-(12 if ns[0]>=12 else 0),.5*v)
def ouch(t):                                                                          # wah wah waaah
    for j,s in enumerate((6,5,4)):note('didgeridoo',t+.25*j,s,.26);note('bass',t+.25*j,s,.36)
CH=((6,10,13,18),(11,15,18,23));DA=((3,6,10,15),(1,5,8,13))
def lift(a,z,v=1.):                                                                   # music for a lift, while somebody falls
    t=a;k=0
    while t<z-.02:
        c=((6,10,13,17),(3,6,10,13),(8,11,15,18),(1,5,8,11))[(k//8)%4]
        if k%8 in(0,3,6):note('bass',t,c[0],.36*v)
        if k%8 in(0,3,5):[note('harp',t,n+(12 if n<6 else 0),.10*v) for n in c[1:]]
        if k%16 in(0,2,3,6,8,11,12):note('flute',t,(18,17,18,22,20,18,15)[(0,2,3,6,8,11,12).index(k%16)],.15*v)
        if k%2:note('hat',t,16,.05*v)
        t+=.25;k+=1
def pad(a,z,ch,v=1.,step=2.):                                                         # strings of a nature film, made of plain waves
    t=a;k=0
    while t<z-.3:
        d=min(step+.9,z-t+.35);n=int(d*R);u=np.arange(n)/R;e=np.minimum(1,u/.55)*np.clip((d-u)/.8,0,1);y=np.zeros((n,2))
        for j,m in enumerate(ch[k%len(ch)]):
            for c,q in((0,.997),(1,1.003)):f=185.*2**((m-6)/12)/2*q;y[:,c]+=sum(np.sin(2*np.pi*f*h*u*(1+.0006*np.sin(2*np.pi*5.1*u+j))+j*h)/h**1.7 for h in range(1,6))
        add((y*e[:,None]*.05*v).astype('f4'),t,1.,bus=MU);t+=step;k+=1
CH=((6,10,13,18),(11,15,18,23));DA=((3,6,10,15),(1,5,8,13))
def here(f):return lambda a,z,*r,**k:f(a,z,*r,**k) if max(a,z)<END/FPS+1 else None      # a tune from or to a clip that is not in this film is not played
walk,arp,tip,gallop,lift,pad=map(here,(walk,arp,tip,gallop,lift,pad))
hum=lambda t,k=1,p=1.,g=.8:add(mc(f'mob/villager/idle{k}',p),t,g)
# ---- scene by scene. Music stops where a joke needs the silence, and never plays just because it can
walk(0.,Z('wood4')-.02,(6,9,4,1),.72)
walk(A('table'),Z('walk')-.02,(6,1,3,1),.72,drum=1)
note('didgeridoo',A('boss'),1,.34);[note('bass',A('boss')+t,1,.5) for t in(0,.5,1.,1.5,2.)];[note('bd',A('boss')+t,12,.6) for t in(0,.5,1.,1.5,2.)]
walk(A('fight'),A('spear')-.25,(1,4,6,9),.62,drum=1)
ouch(A('dead')+1.95)
walk(A('again')+1.5,A('horse1')-.05,(6,1),.6,drum=1)
gallop(A('horse')+.0,Z('horse')-.6,.85);chord(A('flip')+2.4,(6,10,13,18),.8);gallop(A('horse2'),at('ride',59.0)-.1,.85)
lift(at('ride',59.05),at('ride',62.0),1.25)
ouch(A('splat')+.4)
walk(A('back')+.5,Z('log0')+.1,(4,1,6,1),.55)
arp(A('trav1'),Z('trav2'),((6,10,13,18),(4,8,11,16),(1,5,8,13)),.8,'harp');walk(A('trav1'),Z('trav2'),(6,4,1,6),.45)
tip(A('map')+.1,A('map')+1.4,.8);tip(A('map')+1.5,Z('map')-.9,1.15)
arp(A('trav4'),A('trav5')+1.45,CH,.95)
chord(A('found')+.8,(6,10,13,18),.9)
walk(A('mouth'),Z('mouth')-.1,(6,9),.62,drum=1)
for j,(t,n) in enumerate(((.2,1),(1.1,4))):note('harp',A('deep')+t,n+6,.20);note('bass',A('deep')+t,n,.35)
arp(at('fire',153.3),Z('fire'),CH,1.05,'harp')
walk(A('dig1'),Z('dig1')-.02,(6,9),.62,drum=1);[note('xylobone',A('load')+.25*k,13 if k%2 else 18,.13) for k in range(9)];[note('bell',A('load')+2.2+.08*k,18+5*k,.16) for k in range(2)]
walk(A('dig3'),A('room1')-.02,(6,9,4,1),.80,drum=2,dens=2)
arp(A('room1'),Z('room1')-1.4,CH,1.)
for j in range(6):                                                                    # one hit, one picture, higher every time ... and then nothing
    t=A(f'b{j+1}');note('bd',t,12,.7);note('snare',t+.25,12,.14+.03*j);[note('pling',t,n+2*j,.11) for n in(6,10,13)];note('bass',t,(6,8,10,11,13,15)[j],.5);note('bit',t+.25,18+j,.05);dig(t,.55,.9+.05*j)
fxs('riser',A('room2')-1.2,.22,d=1.2)
note('xylobone',A('room2')+1.15,6,.3)
walk(A('wall'),Z('wall2')-.02,(6,4),.72,drum=1);arp(A('view'),Z('view'),((6,10,13,18),(4,8,11,16)),1.1,'harp');walk(A('tree'),A('door')-.02,(6,1),.6,drum=1)
chord(at('door',350.5)+.05,(6,10,13,18),.8)
walk(A('plank'),at('plank',378.1),(6,9),.6)
walk(A('recess'),Z('kit2')-.02,(6,9,6,11),.75,drum=2,dens=2)
walk(A('coal1'),Z('coal1')-.05,(4,1),.5)
for k in range(18):note('hat',A('late')+.06+.125*k*(1-.012*k),(18,14)[k%2],.24)
note('bell',A('late')+.25,18,.3);note('bell',A('late')+1.75,6,.34);note('bass',A('late')+1.75,1,.4)
note('didgeridoo',A('dusk')+.75,1,.24);note('bass',A('dusk')+.75,1,.45);tip(A('dusk')+2.,Z('dusk')-.3,.5)
walk(A('kit3'),A('stun')-.02,(6,11),.7,drum=1);arp(A('stun')+.2,Z('stun')-.05,((6,10,13,18),(11,15,18,22)),1.05)
for j,t in enumerate((.1,.8,1.5)):note('bell',A('stun2')+t,(18,17,13)[j],.14)
pad(A('out'),Z('sheep2')-.2,((6,13,18,22),(4,11,20,23),(9,13,16,25),(1,13,17,20)),.48)
for k,(t,n) in enumerate(((.5,18),(1.5,20),(2.,22),(3.,25),(4.5,23),(5.,22),(6.,20),(7.5,18),(8.5,13),(9.5,18),(10.5,22),(11.5,25),(12.5,20),(14.,18))):note('flute',A('out')+t,n,.26)
walk(A('home'),A('nobed')+.6,(4,1,6,1),.6)
tip(A('vill'),Z('steal')-.1,.95);tip(A('own3')+.1,A('own3')+1.4,.55)
walk(A('eat'),A('bed'),(6,9),.55,drum=1);[note('snare',A('bed')-.02+1.05+.0625*j,12,.05+.02*j) for j in range(8)]
for n,k in(('lookB',1),('lookF',3),('lookM',6)):
    for d in(0,4,7,12):note('pling',A(n),k+d+6,.14)
    note('bass',A(n),k,.5);note('bd',A(n),12,.55)
for t,n in((0,6),(.25,6),(.5,6),(.75,10),(1.25,8),(1.5,10),(1.75,13)):                # far too proud
    t+=A('look2')
    for d in(0,4,7):note('bit',t,n+d,.04);note('pling',t,n+d+12-(12 if n+d>12 else 0),.12)
    note('bass',t,n-(12 if n>=12 else 0),.42);note('snare',t,12,.18)
HE=A('hero')
for d,ns in((0,(6,10,13,18)),(.25,(8,13,17,20)),(.5,(11,15,18,23))):chord(HE+d,ns,1.1)
note('bd',HE,12,.6);arp(HE+1.,Z('hero')-.02,((6,10,13,18),(11,15,18,23)),1.6,'harp')
NO=A('noo');[note('snare',NO+1.02+.125*k,12,.08+.03*k) for k in range(7)];[note('didgeridoo',NO+1.95,n,.34) for n in(1,6)];[note('bass',NO+1.95+.5*k,(6,5,4)[k],.6) for k in range(3)];fxs('impact',NO+1.95,.9);fxs('rumble',NO+1.95,.5,d=1.7)
arp(A('hero2')+.1,A('hero2')+2.2,((3,6,10,15),),1.2,'harp')
for k,(t,n) in enumerate(((.1,18),(.6,13),(1.1,18),(1.6,22),(2.1,20),(2.6,15),(3.1,18))):note('bell',A('couch')+t,n,.17);note('harp',A('couch')+t,(6,10,13,10)[k%4],.14)       # a lullaby
# ================= effects: only where something happens
SP=A('spear');fxs('impact',SP+.2,.9);add(mc('item/spear/hit1') if os.path.exists(S+'opening/snd/item_spear_hit1.ogg') else mc('entity/player/attack/strong1'),SP+.2,.9);add(mc('damage/hit1',.9),SP+.2,.8);add(mc('damage/fallbig',.95),SP+.55,.5)
scratch(A('caught')+.05,.5);add(mc('random/click',1.6),A('caught')+.1,.45)
add(mc('random/click'),Z('dead')-.12,.7);[add(mc('note/hat',.8+.12*k),Z('dead')-.12+k/30,.15) for k in range(6)];add(mc('random/pop',1.1),A('again')+.02,.45)
[add(mc('note/hat',.8+.12*k),A('back')-.12+k/30,.15) for k in range(6)];add(mc('random/pop',1.1),A('back')+.02,.45)
t=at('ride',62.05);add(mc('ui/toast/in'),t-.05,.5);add(mc('ui/toast/challenge_complete')[:int((A('splat')-t-.1)*R)],t+.05,.42)          # the fanfare does not get to its end
fxs('thud',A('boss'),.7);fxs('impact',A('boss')+.02,.35)
fxs('whoosh',at('ride',59.0),.7,d=.7,peak=.35);fxs('rumble',at('ride',60.2),.35,d=2.2)
fxs('impact',A('splat'),1.);add(mc('damage/fallbig',.85),A('splat'),1.1);fxs('thud',A('splat')+.02,.9)
# scenes of their own
import comp
for n in('own1','own2','own3','couch'):hum(A(n)+comp.HEARD[n][0]/30-.03,{'own1':1,'own2':2,'own3':3,'couch':2}[n],{'own2':.92,'couch':.86}.get(n,1.),1.0)
t=A('own2')+27/30                                                                     # frame 27: the beam is gone
fxs('rumble',t,.6,d=1.5);[add(mc(f"dig/{('wood','stone')[k%2]}{rg.integers(1,4)}",rg.uniform(.6,.95)),t+.12+.055*k+.02*rg.random(),.75*(1-k/30),pan=rg.uniform(-.3,.3)) for k in range(22)];[fxs('thud',t+v,.5) for v in(.35,.55,.8,1.15)];add(mc('dig/wood2',.7),t+1.9,.5);add(mc('dig/wood1',.8),t+2.05,.3)
t=A('map');add(mc('ui/cartography_table/drawmap1'),t-.02,.8);fxs('whoosh',t,.2,d=.35)
t=A('map')+42/30;add(mc('random/pop',.8),t,.5)
t=A('eyes');add(mc('ambient/cave/cave13')[:int(4.6*R)],t,.30);[add(mc('random/click',2.),t+v,.14) for v in(.1,.8,2.27)];add(mc('mob/spider/say1'),t+2.5,.75,pan=.4);add(mc('mob/spider/say3',1.15),t+4.2,.55,pan=.4)
add(mc('random/orb',1.4),A('load')+2.2,.2)
t=A('flip')+1.85;fxs('whoosh',t+.1,.6,d=.4,peak=.5);fxs('thud',t+.28,.6);add(mc('mob/horse/angry1'),t+.32,.5)
t=A('photo');add(mc('random/click',1.5),t,.6);add(mc('random/click',1.1),t+.07,.5);fxs('whoosh',t+.12,.45,d=.4,peak=.5);fxs('thud',t+.33,.35)
t=A('quite');add(mc('item/spyglass/use'),t+.02,1.);add(mc('item/spyglass/stop'),t+1.0,1.)
t=A('own3')+(65-INS.get('own3',(0,8))[1])/30;add(mc('random/pop',.7),t,.8);add(mc('dig/cloth1',.9),t,.9);fxs('thud',t+.16,.8);add(mc('dig/grass1') if os.path.exists(S+'opening/snd/dig_grass1.ogg') else mc('step/grass2'),t+.17,1.4);[add(mc(f'step/grass{rg.integers(1,5)}'),t+1.1+.17*k,2.2*(1-k/9),pan=.1*k) for k in range(7)]
# the five effects: a blade, blocks, a photo pulled away, my picture breaking (the fade is silent)
def level(x,to):k=R//10;return np.clip(x*10**(to/20)/max(np.sqrt((x[i:i+k]**2).mean()) for i in range(0,max(1,len(x)-k),k//4)),-.8,.8)
for c,k in [(c,k) for _,c,k in comp.EDGE if k]+comp.WHOLE:
    t=c/FPS;q=lambda n:n+str(rg.integers(1,4));pan=-.35*(1-share(c))
    if k[:4]=='pull':fxs('switch',t-.14,.3);fxs('whoosh',t-.02,.42,d=.42,peak=.5,right=k=='pullR')
    elif k=='shatter':
        for j in range(3):add(mc(q('dig/stone'),1.-.08*j),t-.22+.066*j,.5+.12*j,pan=pan)
        add(mc(q('random/glass'),.82),t-.02,.62,pan=pan);fxs('thud',t-.02,.35)
    elif k[:4]=='chop':add(mc(q('entity/player/attack/sweep'),1.05),t-.09,.6,pan=pan);add(mc(q('dig/wood'),.8),t-.03,.5,pan=pan)
    elif k=='build':
        for j in range(7):add(mc(q('dig/stone'),1.1+.04*j),t-.14+.066*j,.26,pan=pan)
add(mc('fire/ignite'),at('fire',153.15),.5)
for i,(T,s,n) in enumerate([q for q in SHARE if q[2]]):fxs('whoosh',T+.05,.22,d=.34,right=bool(i%2));fxs('thud',T+n/30*.85,.16)
# steps, wherever the recording walks (its own are too faint to hear)
WALKS={'wood1':('grass',.30),'wood3':('grass',.29),'walk':('grass',.29),'back':('grass',.30),'trav1':('grass',.30),'trav2':('grass',.27),'trav4':('stone',.30),'trav5':('stone',.36),'found':('stone',.36),'mouth':('stone',.36),'deep':('stone',.36),'fire':('stone',.36),'room1':('stone',.36),'room2':('stone',.36),
'view':('grass',.36),'door2':('stone',.36),'coal1':('grass',.30),'dusk':('grass',.30),'out':('grass',.33),'out2':('grass',.33),'sheep':('grass',.33),'sheep2':('grass',.33),'home':('stone',.36),'nobed':('stone',.36),'vill':('grass',.30),'steal':('grass',.32),'look2':('stone',.4)}
def moving(t):
    if MO is None:return True
    i=int(t*FPS);v=[abs(D_[min(int(fpos(j)),len(D_)-1)][:2]).sum() for j in range(max(0,i-4),min(i+5,int(ME[-1][2]*FPS)-1))];return np.median(v)>2.2
for n,(k,d) in WALKS.items():
    t=A(n)+.1;j=0
    while t<Z(n)-.08:
        if moving(t):add(mc(f'step/{k}{rg.integers(1,5)}',rg.uniform(.92,1.08)),t,(2.4 if k=='grass' else .30)*rg.uniform(.75,1.1),pan=-.12 if j%2 else .12)
        t+=d*rg.uniform(.94,1.06);j+=1
fxs('impact',HE,.6)
add(mc('fire/fire')[:int(5*R)],HE+.2,.3)
for k,(t,_) in enumerate(DONE):add(mc('random/orb',.9+.06*k),t+.42,.26,pan=-.35);fxs('whoosh',t-.05,.12,d=.25)
# friend's hands: soft placing sounds from his side, as loud as his share of the screen
def busy(a,z,rate,k,g):
    t=a
    while t<z:
        s=1-share(int(t*30))
        if s>.05:add(mc(f'dig/{k[rg.integers(len(k))]}{rg.integers(1,4)}',rg.uniform(.85,1.05)),t,g*(.35+.65*s),pan=.45)
        t+=rg.exponential(1/rate)*.5+.5/rate
for a,z,rate,k,g in((at('fire',155.),Z('dig1'),3.,('stone',),.22),(A('dig3')+1.8,A('b1'),4.5,('wood',),.26),(A('kit1'),A('coal1'),4.,('cloth','wood'),.22),(A('chest')+.5,Z('stun'),3.5,('cloth','wood'),.22),(A('cook'),A('nobed')+1.6,3.,('cloth','wood'),.22),(A('eat')+1.8,A('bed'),3.,('cloth','stone'),.20)):busy(a,z,rate,k,g)
import caps
for t in caps.WT['Table. Table. Table.']:dig(t,.7,.85,.4,'wood');fxs('thud',t,.3)
# ticks of the words, one voice per person ; not where the line is spoken
from script import DUB
for kl,(L,D,TT) in enumerate(zip(LINES,caps.LAY,caps.TMS)):
    if kl in DUB:continue
    u=caps.units(D['t']);seen=set()
    for j,c in enumerate(D['t']):
        if c==' ' or u[j] in seen or not c.isalnum():continue
        seen.add(u[j]);me_=L[0]=='me';hit=D['yell'];add(mc('random/click',(1.05 if me_ else 1.5)*rg.uniform(.96,1.05)),TT[j],.10 if not hit else .26,pan=-.3 if me_ else .3)
        if hit:fxs('thud',TT[j],.3)
# the awkward silence after the spear: not nothing (sounds like a fault) but a little wind
def wind(a,z,g):
    if a>=END/FPS:return
    n=int((z-a)*R);y=np.fft.irfft(np.fft.rfft(rg.normal(size=n))*np.exp(-(np.fft.rfftfreq(n,1/R)/420.)**1.1)*(np.fft.rfftfreq(n,1/R)>70),n);y/=np.sqrt((y**2).mean());t=np.arange(n)/R
    y*=(.65+.35*np.sin(2*np.pi*t/3.1+.6))*np.clip(t/.5,0,1)*np.clip((z-a-t)/.35,0,1);y=y.astype("f4");add(np.stack([y,np.roll(y,900)],1),a,g)
wind(0.,END/30,.0032)                                                                 # never quite nothing
wind(A('caught')+.4,Z('dead')+.1,.011)
for n,g in(('own1',.008),('own2',.008),('own3',.009),('eyes',.006),('quite',.004),('stun2',.004),('noo',.005),('couch',.004)):wind(A(n)-.05,Z(n)+.05,g)
# ================= mix
n=int(END/30*R)
x=(M*.60+GA*2.3+MU*.80)[:n]
def level(x,th,ratio,win=.06):                                                         # evens out: hits stay hits, quiet jokes stay audible
    w=int(win*R);p=np.convolve((x**2).mean(1),np.ones(w)/w,'same');l=10*np.log10(p+1e-9);g=np.minimum(0,(th-l)*(1-1/ratio));k=int(.03*R);g=np.convolve(g,np.ones(k)/k,'same');return x*(10**(g/20))[:,None].astype('f4')
x*=10**(-18/20)/np.sqrt((x**2).mean());x=level(x,-21,2.2,.12);x*=10**(-15/20)/np.sqrt((x**2).mean())
if DUB:                                                                                # the voices on top, everything else steps back under them
    sys.path.append(S+'tour');import say
    X=[(LINES[k][1],say.level(say.fit(say.load(say.V+d['file']),d['room'])[0],-15. if caps.LAY[k]['yell'] else -16.5),{'me':-.16,'fr':.16,'na':0.}[LINES[k][0]]) for k,d in DUB.items()]
    v=say.bus(X,len(x));x=x*.72*say.duck(v[:,0]+v[:,1],-8)[:,None]+v
x=np.tanh(x*1.05)*.92;m=int(.7*R);x[-m:]*=np.linspace(1,0,m)[:,None]**.7
w=wave.open(V+'film.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(R);w.writeframes((x*32767).astype('<i2').tobytes());w.close()
db=lambda y,q=5:20*np.log10(np.sqrt((y[:len(y)//(q*R)*q*R].reshape(-1,q*R,2)**2).mean((1,2)))+1e-6)
print('dB per 5 s',db(x).round().astype(int).tolist(),'peak',round(float(abs(x).max()),3))
for nm,bus in(('effects',M*.60),('game',GA*2.3),('tune',MU*.80)):print(nm,db(bus[:n]).round().astype(int).tolist())
