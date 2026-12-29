# sound of the film: game sound of the recording, stretched with the picture + own small tune (note block samples) + effects
import sys,os,wave,subprocess;sys.path.insert(0,__import__('os').path.abspath(__file__+'/../../commentary'))
from tm import *
src_=open(S+'opening/snd1.py').read();src_=src_[:src_.index('# ---- note block tune')].replace('import lines as LN;','').replace('LANG=os.environ.get(\'LANG_\',\'zh\');TM=LN.times(LANG)','').replace('N=int(16.74*R)+R','N=int(END/30*R)+2*R')
exec(src_)
def note(k,t,s,g):add(mc('note/'+k,nt(s)),t,g,bus=MU)
LANG=os.environ.get('LANG_','en')
GA=np.zeros((N,2),'f4')
raww=np.frombuffer(wave.open(S+'commentary/raw.wav').readframes(10**9),'<i2').reshape(-1,2).astype('f4')/32768
def stretch(x,r):
    if abs(r-1)<.02 or len(x)<2000:return x
    c=[];q=r
    while q>2:c.append(2.);q/=2
    c.append(q);return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-f','f32le','-ar','48000','-ac','2','-i','-','-af',','.join(f'atempo={v:.5f}' for v in c),'-f','f32le','-'],input=x.tobytes(),capture_output=True,check=True).stdout,'<f4').reshape(-1,2)
VOL={'wood':1.3,'golem':.8,'again':.9,'horse':1.2,'horse2':1.2,'ride':1.3,'found':1.,'mouth':.75,'fire':.9,'dig1':.55,'dig2':.55,'dig3':.28,'dig4':.28,'door':1.3,'plank':1.1,'kit1':1.1,'kit2':1.1,'sheep':.9,'sheep2':.9,'eat':1.1,'bed':1.3}
for n,a,b,K in ME:                                                                    # recording, knot by knot, so that every knock stays on its picture
    if n not in VOL:continue
    for (t0,s0),(t1,s1) in zip(K,K[1:]):
        r=(s1-s0)/(t1-t0)
        if not .5<=r<=6.6 or t1-t0<.05:continue
        x=raww[int(s0*R):int(s1*R)+int(.02*R*r)].copy();y=stretch(x,r)[:int((t1-t0+.012)*R)].copy();m=min(400,len(y)//4);y[:m]*=np.linspace(0,1,m)[:,None];y[-m:]*=np.linspace(1,0,m)[:,None];add(y,t0,VOL[n],bus=GA)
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
walk(0.,5.9,(6,9,4,1),.95);walk(6.,10.4,(6,1,3,1),1.,drum=1)
for t,s in((14.75,6),(15.25,9),(15.75,4)):pass
walk(14.75,17.,(6,1),.9,drum=1);[note('pling',17.25+.125*j,n,.20) for j,n in enumerate((13,17,20,25))];note('bass',17.25,6,.5);note('bd',17.5,12,.4)
t=18.;k=0                                                                              # the horse: banjo gallop
while t<24.95:
    r=(6,6,11,1)[(k//12)%4];q=k%6
    if q in(0,2,3,5) :note('banjo',t,r+(0,0,12,7,0,16)[q]+(12 if r<6 else 0),.20)
    if q in(0,3):note('bass',t,r if q==0 else r+7,.34);add(mc('random/wood_click' if os.path.exists(S+'opening/snd/random_wood_click.ogg') else 'note/hat',1.2),t,.12)
    t+=1/6;k+=1
for j,n in enumerate((18,22,25,30,25,22)):note('harp',25.05+.3*j,n-6,.30)              # sweet ...
tone(330,1500,1.15,.10,27.,.75);tone(1500,1420,1.3,.05,28.15,1.,.02);tone(1450,190,2.5,.10,29.5,1.5,.012)
walk(33.5,38.,(1,4,6,9),.95,drum=1)
arp(38.,41.45,((6,10,13,18),(11,15,18,23)),.85);walk(38.,41.4,(6,11),.45)
note('didgeridoo',41.5,1,.30)
walk(42.25,45.,(6,4),.9)
walk(45.,53.,(6,9,4,1),1.,drum=2,dens=2);walk(53.,58.9,(6,1,4,1),.9,drum=1)
note('bass',60.,1,.5);note('didgeridoo',60.,1,.22)
walk(60.5,64.3,(6,4),.95,drum=1)
arp(64.5,68.3,((6,10,13,18),(11,15,18,22)),1.25)
t=68.5;k=0                                                                             # night, on tiptoe
while t<72.2:
    r=(1,1,2,0)[(k//4)%4]
    if k%2==0:note('bass',t,r+(0 if k%4==0 else 7),.42);note('hat',t+.25,20,.05)
    if k%4==3:note('xylobone',t,r+12,.16);note('xylobone',t+.125,r+15,.12)
    t+=.25;k+=1
walk(75.5,84.9,(6,9,11,1),.78,drum=1)
for t,n in((85.7,1),(86.3,3),(86.9,6)):
    for d in(0,4,7,12):note('pling',t,n+d+6,.15);
    note('bass',t,n,.5);note('bd',t,12,.55)
for j,(t,n) in enumerate(((87.5,6),(87.75,6),(88.,6),(88.25,10),(88.75,8),(89.,10),(89.25,13))):      # far too proud
    for d in(0,4,7):note('bit',t,n+d,.045);note('pling',t,n+d+12-(12 if n+d>12 else 0),.13)
    note('bass',t,n-(12 if n>=12 else 0),.45);note('snare',t,12,.22)
for j in range(8):note('snare',89.5+.0625*j,12,.08+.02*j)
for d,ns in((0,(6,10,13,18)),(.25,(8,13,17,20)),(.5,(11,15,18,23))):
    for n in ns:note('pling',92.+d,n,.19);note('bell',92.+d,n,.11)
    note('bass',92.+d,ns[0],.55);note('bd',92.+d,12,.6)
arp(93.,97.,((6,10,13,18),(11,15,18,23)),2.1,'harp')
for n in(6,10,13,18,22):note('pling',97.,n,.2);note('bell',97.,n,.14)
# ================= effects
fxs('whoosh',.12,.3)
for t in(2.5,4.,5.5):fxs('thud',t,.55);add(mc('random/pop',.9),t+.16,.22)
for t in(7.25,7.5,7.75):dig(t,.35,1.,k='wood')
for t in(10.5,):add(mc('item/spear/hit1') if os.path.exists(S+'opening/snd/item_spear_hit1.ogg') else mc('entity/player/attack/strong1'),t,1.);fxs('impact',t,1.);add(mc('damage/hit1',.9),t,.9)
add(mc('damage/fallbig',.95),10.85,.6)
scratch(11.12,.55);add(mc('random/click',1.6),11.2,.5);add(mc('random/click',.9),11.28,.4)
for k in range(7):add(mc('step/cloth1',1.6+.05*k),11.42+.055*k,.35)
add(mc('random/pop',.8),11.8,.5);fxs('whoosh',12.35,.25,d=.4)
add(mc('random/click'),14.62,.7);[add(mc('note/hat',.8+.12*k),14.58+k/30,.16) for k in range(6)];add(mc('random/pop',1.1),14.75,.45)
for t in(15.75,16.,16.75):fxs('thud',t,.35)
fxs('impact',17.,.6)
fxs('whoosh',20.75,.42,d=.4);add(mc('mob/horse/angry1',1.0) if os.path.exists(S+'opening/snd/mob_horse_angry1.ogg') else mc('random/pop'),18.75,.28)
fxs('whoosh',27.05,.8,d=.7,peak=.35);fxs('rumble',28.2,.45,d=2.4);fxs('rumble',30.8,.5,d=2.4)
fxs('impact',32.,1.1);add(mc('damage/fallbig',.85),32.,1.2);fxs('thud',32.02,.9);add(mc('random/break',.7),32.03,.4)
for j,(s,t) in enumerate(((6,32.45),(5,32.7),(4,32.95))):note('didgeridoo',t,s,.28);note('bass',t,s,.38)
add(mc('random/click'),33.38,.8);[add(mc('note/hat',.8+.12*k),33.38+k/30,.16) for k in range(6)];add(mc('random/pop',1.1),33.5,.5)
fxs('whoosh',34.5,.5,d=.36);fxs('whoosh',35.5,.5,d=.36,right=False)
fxs('riser',38.,.10,d=.7);fxs('impact',38.,.75);dig(38.02,.7,.7)
add(mc('fire/ignite'),42.22,.9);fxs('impact',42.25,.35)
for i,(T,s,n) in enumerate(SHARE):
    if T in(0,38.,68.5,91.):continue
    fxs('whoosh',T+.1,.34,d=.34,right=bool(i%2));dig(T+n/30*.8,.42,.75,pan=.2 if s>.5 else -.2);fxs('thud',T+n/30*.8,.28)
for t in[45+.25*k for k in range(0,16)]:dig(t,.55,.95,-.25)                           # digging: on the grid
for t in[49+.125*k for k in range(0,28)]:dig(t,.42 if round(t*8)%2==0 else .26,1.05,-.25)
for t in[52.5]:fxs('thud',t,.6);add(mc('random/pop',.8),t,.4)
for t in np.arange(53.05,54.45,.125):dig(t,.34,.85,0.)
add(mc('block/wooden_door/open1',.95),55.,.55);fxs('thud',55.,.5)
fxs('whoosh',55.95,.3,d=.3);fxs('whoosh',56.5,.35,d=.3)
dig(58.35,.6,.9,k='wood');fxs('thud',58.35,.45);add(mc('dig/wood2',.9),59.5,.7);add(mc('random/break',.95),59.5,.4);fxs('thud',59.5,.5)
for t,g in((60.75,.6),(62.,.6),(62.5,.75)):dig(t,g,.8);fxs('thud',t,.6)
for t in(62.55,62.63,62.71,62.79):dig(t,.4,.85)
note('didgeridoo',64.42,1,.18)
for j,t in enumerate((64.7,65.0,65.25,65.5,65.9,66.25,66.6,67.0,67.4)):fxs('switch',t,.35);note('bell',t,(18,20,22,25,22,25,27,30,25)[j]-6,.13)
fxs('whoosh',68.5,.55,d=.4)
for t in np.arange(68.8,69.9,.27):add(mc('step/stone1' if os.path.exists(S+'opening/snd/step_stone1.ogg') else 'step/cloth1',1.),t,.3)
add(mc('mob/sheep/say1',1.),71.05,.40)
for t in(72.25,72.5):add(mc('entity/player/attack/strong1'),t,.6);add(mc('damage/hit1',1.1),t,.35)
add(mc('mob/sheep/say2',1.35),72.32,.75);add(mc('entity/player/attack/strong2'),73.,.8);fxs('impact',73.,.5);add(mc('random/orb',1.),73.35,.3);add(mc('random/orb',1.2),73.5,.25)
add(mc('entity/player/attack/sweep1'),74.25,.6);fxs('thud',74.25,.4)
fxs('whoosh',75.,.4,d=.36);note('bell',75.25,18,.3);note('bell',75.4,25,.3)
fxs('impact',76.,.45)
fire=mc('fire/fire');add(fire[:int(1.6*R)]*np.linspace(1,.2,int(1.6*R))[:,None] if len(fire)>1.6*R else fire,76.,.6)
for t in np.arange(78.75,83.8,.21):add(mc(f'random/eat{rg.integers(1,4)}',rg.uniform(.92,1.08)),t,.26,pan=-.2)
if os.path.exists(S+'opening/snd/random_burp.ogg'):add(mc('random/burp',.95),83.72,.35,pan=-.2)
dig(85.,.8,.75,k='wood');fxs('thud',85.,.8);add(mc('dig/cloth1',.8),85.,.6)
for t in(85.5,86.25,86.85):fxs('thud',t+.02,.5)
fxs('whoosh',87.5,.4,d=.36);scratch(89.92,.38);dig(90.05,.6,.7,.5)
for t in(90.2,90.6,91.1,91.35,91.6,91.8):fxs('switch',t,.35);note('bell',t,18,.10)
fxs('riser',92.,.22,d=1.);fxs('whoosh',91.75,.5,d=.9,peak=.6);fxs('impact',92.,.9)
cam=mc('fire/fire');add(cam[:int(5*R)],92.2,.35)
# friend's hands: soft placing sounds from his side, as loud as his share of the screen
def busy(a,z,rate,k,g):
    t=a
    while t<z:
        s=1-share(int(t*30))
        if s>.05:add(mc(f'dig/{k[rg.integers(len(k))]}{rg.integers(1,4)}',rg.uniform(.85,1.05)),t,g*(.35+.65*s),pan=.45)
        t+=rg.exponential(1/rate)*.5+.5/rate
busy(42.6,45.,3.5,('stone',),.30);busy(45.2,52.6,5.,('wood',),.30);busy(60.6,64.2,4.5,('cloth','wood'),.24);busy(76.1,85.3,3.5,('cloth','wood','stone'),.26)
for t in(46.75,47.3,47.85):dig(t,.8,.85,.4,'wood');fxs('thud',t,.4)
# ticks of the letters, one voice per person
import caps
for L,D,TT in zip(LINES,caps.LAY,caps.TMS):
    u=caps.units(D['t']);seen=set()
    for j,c in enumerate(D['t']):
        key=u[j] if LANG=='en' else j
        if c==' ' or key in seen or c in '.,!?，。？！…':continue
        seen.add(key);me_=L[0]=='me';hit=D['yell']
        add(mc('random/click',(1.05 if me_ else 1.5)*rg.uniform(.96,1.05)),TT[j],.13 if not hit else .3,pan=-.3 if me_ else .3)
        if hit:fxs('thud',TT[j],.35)
# ================= mix
n=int(END/30*R)
x=(M*.62+GA*1.9+MU*.80)[:n]
def level(x,th,ratio,win=.06):                                                         # evens out: hits stay hits, quiet jokes stay audible
    w=int(win*R);p=np.convolve((x**2).mean(1),np.ones(w)/w,'same');l=10*np.log10(p+1e-9);g=np.minimum(0,(th-l)*(1-1/ratio));k=int(.03*R);g=np.convolve(g,np.ones(k)/k,'same');return x*(10**(g/20))[:,None].astype('f4')
x*=10**(-18/20)/np.sqrt((x**2).mean());x=level(x,-20,2.4);x*=10**(-15/20)/np.sqrt((x**2).mean());x=np.tanh(x*1.05)*.92;m=int(.6*R);x[-m:]*=np.linspace(1,0,m)[:,None]**.7
w=wave.open(S+f'commentary/film_{LANG}.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(R);w.writeframes((x*32767).astype('<i2').tobytes());w.close()
q=x[:len(x)//R*R];db=lambda y:20*np.log10(np.sqrt((y.reshape(-1,R,2)**2).mean((1,2)))+1e-6)
print(LANG,'per second dB',db(q).round().astype(int).tolist(),'peak',round(float(abs(x).max()),3))
for nm,bus in(('fx',M*.62),('game',GA*1.9),('tune',MU*.80)):print(nm,db(bus[:len(q)]).round().astype(int).tolist())
