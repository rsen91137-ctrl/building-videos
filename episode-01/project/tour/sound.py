"""the sound of act 4: python3 sound.py OUT.wav.   TOUR's own sound if it has any (step, hit, fire, water: exactly under its picture), the voices on top, small tunes on note blocks that stop for the jokes, a few effects.
Everything hangs on the time line of scene.py: a line that moves takes its sounds along"""
import sys,os,wave,subprocess;_d=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[_d]
import numpy as np,scene,marks,say
from scene import say_at,rec,clip,film
P=os.path.abspath(_d+'/..')+'/';CL=scene.clips();LS=scene.lines();LEN=CL[-1]['i1']/30
# the helpers of the opening and the small tunes of act 2, as they stand there
s=open(P+'opening/snd1.py').read();s=s[:s.index('# ---- note block tune')].replace("sys.path.insert(0,S+'opening');import lines as LN;LANG=os.environ.get('LANG_','zh');TM=LN.times(LANG)",'').replace('N=int(16.74*R)+R',f'N=int({LEN}*R)+2*R').replace("__file__","P+'opening/x'");exec(s)
END=int(LEN*30);FPS=30;rg=np.random.default_rng(5);s=open(P+'commentary_v2/snd.py').read()
def note(k,t,s,g):add(mc('note/'+k,nt(s)),t,g,bus=MU)
exec(s[s.index('def dig(t'):s.index('# ---- scene by scene')]);exec(s[s.index('def wind('):s.index('wind(0.,END/30')])
GA=np.zeros((N,2),'f4')
at=lambda n,x,k=0:say_at(n,x,k)
def end(n,x,k=0):l=[l for p in film() if p['n']==n for l in p['lines'] if l['text'].startswith(x)][k];return l['at']+l['len']
PA={p['n']:(p['at'],p['at']+p['len']) for p in film()};A=lambda n:PA[n][0];Z=lambda n:PA[n][1];ca=lambda n,j:clip(n,j)['at'];cz=lambda n,j:clip(n,j)['at']+clip(n,j)['len']
# --- the recording's own sound
RAW=os.environ['TOUR'];HAS='film' if subprocess.run(['ffprobe','-v','error','-select_streams','a','-show_entries','stream=index','-of','csv=p=0',RAW],capture_output=True,text=True).stdout.strip() else 'replay' if os.path.exists(P+'replay/data/ears.pkl') else ''
def raw(a,d):
    if HAS=='replay':import ears;return ears.heard(a,d)                                            # an export without sound: the sounds themselves out of the replay
    return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-ss',f'{a:.4f}','-i',RAW,'-t',f'{d:.4f}','-vn','-f','f32le','-ar','48000','-ac','2','-'],capture_output=True,check=True).stdout,'<f4').reshape(-1,2).copy()
def even(y,want=-29,most=14):
    """quiet places a little nearer, loud ones a little farther"""
    w=int(.05*R);e=np.sqrt((y[:max(w,len(y)//w*w)].reshape(-1,w,2)**2).mean((1,2)));return 10**(min(most,max(-10,want-20*np.log10(np.percentile(e,94)+1e-6)))/20)
EAR=.10
if HAS:
    for c in CL:
        if c['k']!='v':continue
        sp=c['speed'];e=EAR if sp==1 and c['a']>EAR else 0;y=raw(c['a']-e*sp,(c['len']+e)*sp+.05)
        if len(y)<500:continue
        if abs(sp-1)>.02:y=rs(y,sp) if sp<.6 else stretch(y,sp)
        if HAS=='film':y*=even(y)
        m=min(2400,len(y)//4);y=y[:int((c['len']+e)*R)];y[:m]*=np.linspace(0,1,m)[:,None];y[-m:]*=np.linspace(1,0,m)[:,None];add(y,c['at']-e,1.,bus=GA)
else:
    for c in CL:                                                                          # no sound in the recording: at least the steps of a walk and the fists
        if c['k']=='v' and c['part'] not in(1,5,13,26):
            t=c['at']+.2
            while t<c['at']+c['len']-.1:add(mc(f'step/stone{rg.integers(1,5)}',rg.uniform(.92,1.08)),t,.16*rg.uniform(.6,1.1));t+=.36*rg.uniform(.94,1.3)
    for n,H in((19,marks.FENCE),(25,marks.DUEL),(9,[(635.75,'fr'),(636.45,'fr')])):
        for t,w in H:
            q=rec(n,t)
            if q is not None:add(mc(f'damage/hit{rg.integers(1,4)}'),q,.5);add(mc(f'entity/player/attack/strong{rg.integers(1,3)}'),q,.4)
for c in CL:                                                                              # the close-ups were filmed without sound: a little room
    if c['k'] in 'if':wind(c['at']-.05,c['at']+c['len']+.05,.006)
def loop(x,a,z,g,fade=.3,**k):
    n=int((z-a)*R);y=np.concatenate([x]*(n//len(x)+1))[:n].copy();m=min(int(fade*R),n//3);y[:m]*=np.linspace(0,1,m)[:,None];y[-m:]*=np.linspace(1,0,m)[:,None];add(y,a,g,**k)
# ================= scene by scene. A tune has one reason, and it ends before the joke
ding=lambda t,g=.3:[note('bell',t+.00,18,g),note('bell',t+.28,13,g)]
def zap(t,g=.5):fxs('switch',t,g);tone(5200,60,.22,.10*g,t,.6)
# 0 the advertisement is over
k=ca(0,1);arp(0.,k-.25,CH,.85,'harp');zap(k-.1);walk(k+.35,at(0,'...Fifty')-.05,(1,4,6,9),.75,drum=2,dens=2)
# 1 the train ; 2 the rule
if HAS!='film':loop(ld(_d+'/snd/minecart_inside.ogg') if os.path.exists(_d+'/snd/minecart_inside.ogg') else np.zeros((R,2),'f4'),A(1)+.02,Z(1),.20)
walk(A(1)+.1,end(1,'Yours is')-.3,(6,1,3,1),.55);chord(at(2,'Fine')+.75,(6,10,13,18),.45)
# 3 the hall
arp(A(3)+.1,end(3,'Holy')+.1,CH,.9);walk(at(3,'No, no'),Z(3)-.1,(6,9),.45)
# 4 the restaurant
arp(A(4)+.2,at(4,'OW!')-.15,CH,.75,'harp');tip(at(4,'Hey, buddy'),at(4,"He's running")-.1,.7);arp(at(4,'Since'),at(4,'...Not yet')-.5,CH,.55,'harp')
# 5 the living room, the water
walk(A(5)+.3,at(5,'Tripwire')-.1,(6,9,4,1),.5);note('didgeridoo',at(5,'Tripwire'),1,.3);k=ca(5,2);add(mc('ambient/underwater/enter1'),k,.5);loop(mc('ambient/underwater/underwater_ambience'),k,cz(5,2),.5);pad(k+.2,at(5,'...Am I')-.3,((6,13,18,22),(4,11,20,23)),.5);add(mc('liquid/splash2'),cz(5,2),.35)
for t in(1.2,3.4,6.0):add(mc(f'ambient/underwater/additions/bubbles{(1,3,5)[int(t)%3]}'),k+t,.3)
# 6 the bin
walk(A(6)+.2,end(6,'Just trash. Got')+.1,(6,1),.5);loop(mc('fire/fire'),ca(6,1),cz(6,1),.35);k=ca(6,2);walk(k,at(6,'...Whose')-.3,(6,9,11,13),.95,drum=2,dens=2)
for n,T in marks.THROW.items():                                                          # every head that burns: a hiss, one step higher
    for j,t in enumerate(T):
        q=rec(n,t)
        if q is not None:add(mc('random/pop',.8+.018*j),q,.34);add(mc('random/fizz',1.1+.02*(j%9)),q+.22,.10)
# 7 books ; 8 the railing
note('bell',A(7)+.3,13,.16);note('bell',at(7,'Oh, thank')-.15,18,.16);walk(A(8)+.1,at(8,'...Did you')-.35,(6,11),.5);note('didgeridoo',at(8,'...Did you')-.1,1,.26)
# 9 the window, the table, the kitchen
arp(A(9)+.2,at(9,'Oh yeah')-.1,((6,10,13,18),(4,8,11,16)),.8);tip(at(9,'Get off'),at(9,'What about now')-.1,.85)
for j,x in enumerate(('Get.','Off.','My.','Table.')):t=at(9,x);note('bd',t,12,.8);note('bass',t,(1,1,1,-4)[j],.5);fxs('thud',t,.3 if j<3 else .7)
walk(at(9,'How come'),at(9,'Nothing.')-.2,(6,9),.45);k=at(9,'Okay, you guys')
for j,(d,n) in enumerate(((0,13),(.12,17),(.24,20),(.36,25),(.6,20),(.72,25))):note('xylobone',k-.15+d,n-5,.22)
walk(k+.75,at(9,"It's a head")-.15,(6,1,3,1),.75,drum=1);chord(at(9,"Oh my God. He's")+.1,(6,10,13,18),.8);walk(at(9,"Oh my God. He's")+.6,Z(9)-.05,(6,9),.7,drum=1)
# 10 the bath ; 11 the night
walk(A(10)+.1,at(10,"...You're just")-.5,(6,3,8,1),.45);note('flute',at(10,'...Ooh')+.1,18,.2);note('flute',at(10,'...Ooh')+.35,22,.2);note('bell',at(10,"Don't listen")-.3,25,.12)
for j,n in enumerate((18,13,10,6)):note('bell',ca(11,1)-.5+.42*j,n,.20)
chord(at(11,"Mornin'")-.1,(6,10,13,18),.7);note('flute',at(11,"Mornin'")+.2,25,.2);ouch(at(11,'What... is')+.25);[note('xylobone',at(11,"That's Doug")+d,n,.2) for d,n in((0.,6),(.6,9),(1.33,13))]
# 12 Michael ; 13 the tank
k=at(12,'What are you')-.45;pad(A(12)+.3,k-.3,((6,13,18,22),(4,11,20,23),(9,13,16,25),(1,13,17,20)),.5,2.4);arp(A(12)+1.2,k-.6,((6,10,13,18),(4,8,11,16)),.45,'harp')
loop(mc('ambient/underwater/underwater_ambience'),A(13),Z(13),.5);pad(A(13)+.1,at(13,'...He blinked')-.7,((6,13,18,22),(4,11,20,23)),.45);note('didgeridoo',at(13,'...He blinked')-.2,1,.3)
# 14 the present
k=ca(14,2);arp(A(14)+.2,k+.1,((6,10,13,18),(4,8,11,16)),.8,'harp')
for j in range(3):dig(k+.25+.45*j,.9,.9,0,'wood')
scratch(k+.3,.35);fxs('whoosh',ca(14,4)-.1,.35,d=.35);fxs('whoosh',ca(14,5)-.1,.35,d=.35);tip(at(14,'That is the')+1.6,Z(14)-.4,.7)
# 15 a record ; the sign
k=ca(15,1);walk(A(15)+.1,end(15,'Forty'),(6,9,11,13),.8,drum=2);chord(end(15,'Forty')-.35,(6,10,13,18),.8);add(mc('fire/ignite'),k+.1,.8);fxs('rumble',k,.35);tip(at(15,'No.')-.1,Z(15)-.5,.55)
# 16 the white rod
walk(A(16)+.2,at(16,'I stopped')-.2,(6,1),.42);k=ca(16,1);[(fxs('impact',k+t,.6),add(mc('random/break',.6),k+t,.35),fxs('rumble',k+t+.1,.5)) for t in(2.47,5.07) if k+t<cz(16,1)];k=ca(16,2)+.05+14/30;add(mc('random/click',1.3),k,.7);note('pling',k,25,.3);note('pling',k+.08,30-12,.2);walk(at(16,'I got a stick'),Z(16)-.05,(6,9,4,1),.55,drum=1)
# 17 the house with the bamboo: the one place where nothing is funny for a while
k=at(17,'...Oh');arp(A(17)+.9,Z(17)-.6,((6,10,13,18),(4,8,11,16),(9,13,16,21),(1,5,8,13)),.95,'harp');pad(k,Z(17)-.2,((6,13,18,22),(4,11,20,23),(9,13,16,25),(1,13,17,20)),.55)
for d,n in((0.,18),(1.,22),(2.,25),(3.5,23),(4.,22),(6.,20),(8.,18),(9.,13),(10.,16),(12.,18),(14.,25),(16.,22),(18.,20),(20.,18)):
    if k+1+d<Z(17)-1.5:note('flute',k+1+d,n,.20)
# 18 the seats ; 19 the fight
tip(A(18),at(18,"They're")-.1,.7);k=at(19,'Oh, cool');walk(k+2.0,at(19,'Time out')-.1,(1,4,6,9),.85,drum=2,dens=2);scratch(at(19,'Time out')-.25,.3);tip(at(19,'How about'),ca(19,1)-.3,.8)
for j,t in enumerate((1367.3,1367.7,1368.2,1368.45,1368.7,1369.1,1369.4,1369.8,1370.1,1370.5,1370.8,1371.2,1371.5)):add(mc('random/click',1.6+.1*(j%3)),rec(19,t),.22)
add(mc('random/orb',1.2),rec(19,1371.95),.3);k=ca(19,1);fxs('riser',k,.5,d=.8);fxs('impact',k+.3,.8);add(mc('random/anvil_land',1.3),at(19,'...I dropped')-.55,.4)
# 20 the lowest floor: an echo and nothing else ; the lift has its own music, whatever happens in it
k=rec(20,1749.4);wind(A(20),ca(20,1),.016);add(mc('ambient/cave/cave13'),A(20)+2.4,.25);lift(k,cz(20,2)-.6,1.15);ding(ca(20,3)+.05,.4);add(mc('item/book/open_flip1'),A(20)-.1,.5)
# 21 the axe
fxs('rumble',A(21)-.45,.4);dig(A(21)-.05,.5,.6);walk(A(21)+.5,at(21,'When they')-.3,(6,1),.5);tip(at(21,'Iron, iron'),at(21,'"Sharp')-.2,.8);note('didgeridoo',at(21,'"Sharp')-.1,1,.3);k=at(21,"So it's")+14/30;q=at(21,"So it's");tone(160,1900,.75,.16,q+.47,.8);chord(q+1.27,(1,7,13,19),.5)
k=ca(21,4);fxs('impact',k+.9,.9);add(mc('entity/player/attack/crit1'),k+.85,.8);ouch(ca(21,6)+.1);note('xylobone',at(21,'What axe')-.2,18,.2)
# 22 a thousand buttons
walk(A(22)+.1,at(22,"...They're")-.3,(6,9),.45);k=at(22,'You pressed');q=at(22,'One thousand')+.5
for j in range(46):
    t=k+(q-k)*(j/45)**.55;add(mc('random/wood_click',.9+.012*j),t,.20)
fxs('thud',at(22,'OW')-.05,.6)
# 23 the hole ; 24 the guests
k=rec(23,1900.7);walk(A(23)+.3,k-.1,(6,9,11,13),.6,drum=1);tone(1500,180,1.5,.13,k,1.2,.02);fxs('impact',ca(23,1),.9);add(mc('damage/fallbig'),ca(23,1),.9);[note('bell',ca(23,2)+.2+.3*j,n,.2) for j,n in enumerate((13,18,22))]
arp(A(24)+.1,at(24,'OW!')-.1,CH,.7,'harp');tip(at(24,'Is he'),at(24,"I've been")-.1,.6);note('didgeridoo',at(24,'Ew.')-.25,1,.26)
T=[x for x in(rec(24,t) for t in marks.HEADS9) if x is not None]
for j,t in enumerate(T):note('xylobone',t,(6,8,10,11,13,15,17,18,20)[j],.28);note('bd',t,12,.3)
chord(at(24,'...Finally')-.1,(6,10,13,18),.9)
# 25 the last fight ; 26 through the rock
wind(A(25),Z(25),.012);k=rec(25,2120.2);walk(k,at(25,'Okay! Okay')-.1,(1,4,6,9),.9,drum=2,dens=2);k=ca(25,1);fxs('riser',k-.9,.35,d=1.);fxs('impact',k+.35,1.);add(mc('entity/player/attack/crit1'),k+.3,.9)
arp(A(26)+.2,at(26,'See, from')+2.4,CH,.7);k=rec(26,2166.7);q=at(26,'...Okay. You win');fxs('rumble',k-.2,.6);pad(k+1.,q+1.5,((6,13,18,22),(4,11,20,23),(9,13,16,25),(1,13,17,20)),.75,2.6);arp(at(26,'...Oh my God')+2.2,q+.5,((6,10,13,18),(4,8,11,16),(9,13,16,21),(1,5,8,13)),1.0,'harp')
m=at(26,'...Oh my God')+3.2
for d,n in((0.,18),(1.5,22),(3.,25),(4.5,23),(6.,20),(8.,18),(10.,25),(12.,28-12+6),(14.,20),(16.,18),(18.,13),(20.,18),(22.,25),(24.,22),(26.,20),(28.,18)):
    if m+d<q-1:note('flute',m+d,n,.24)
k=ca(26,-3);fxs('impact',k,1.);add(mc('entity/player/attack/strong1'),k-.03,1.);add(mc('damage/hit2'),k,.9);k=ca(26,-2);walk(k+.1,cz(26,-2)-1.2,(6,9,4,1),.55,drum=1);[add(mc('random/click',1.+.1*j),k+.2+.93*j,.4) for j in range(5)];chord(cz(26,-2)-1.1,(6,10,13,18),.8)
k=ca(26,-1);add(mc('entity/player/attack/strong2'),k+1.15,1.);add(mc('damage/hit1'),k+1.18,.7)
# the boards: a soft sound when one comes
for a,n,f in marks.build_marks():add(mc('random/pop',1.5),a/30,.14)
for j in range(int(LEN//20)+1):wind(20.*j-.5*(j>0),min(LEN,20.*j+20.),.0026)
# ================= voices: where somebody stands changes how he sounds
from scipy.fft import next_fast_len
def filt(x,g):m=next_fast_len(len(x)+4800,True);q=np.fft.rfftfreq(m,1/R);return np.fft.irfft(np.fft.rfft(x,m)*g(q),m)[:len(x)].astype('f4')
def lp(x,f):return filt(x,lambda q:1/(1+(q/f)**4))
def hp(x,f):return filt(x,lambda q:(q/f)**2/(1+(q/f)**2))
def room(x,t,wet,dark=3500):
    """a room made of falling noise"""
    n=int(t*R);g=np.random.default_rng(1);h=g.normal(size=n)*np.exp(-6.9*np.arange(n)/n);h[:int(.012*R)]*=.2;h=lp(h,dark);h/=np.sqrt((h**2).sum());y=np.zeros(len(x)+n,'f4');y[:len(x)]=x;m=len(x)+n;k=next_fast_len(m,True);w=np.fft.irfft(np.fft.rfft(x,k)*np.fft.rfft(h,k),k)[:m];return (y+wet*w).astype('f4')
def voice(l,x):
    n=l['at'];s=l['raw'].lower();c=next((c for c in CL if c['at']<=n+.05<c['at']+c['len']),CL[-1]);p=c['part']
    if (p==5 and c['no']==2) or p==13:return room(lp(x,900)*1.5,.5,.25,900)
    if '(far away)' in s:return room(hp(lp(x,2600),250)*.62,1.1,.55)
    if s.startswith('hellooo'):
        y=room(x,3.2,.8);o=y.copy()
        for k,g in((.55,.42),(1.1,.2),(1.65,.09)):d=int(k*R);z=np.zeros(len(y)+d,'f4');z[d:]=lp(y,2400)*g;o=np.pad(o,(0,max(0,len(z)-len(o))));o[:len(z)]+=z
        return o
    return room(x,{4:.7,3:1.2,9:.6,20:1.0 if c['no']>0 else 2.4,26:.3,25:.25,1:.3}.get(p,.45),{3:.3,20:.28,1:.05,25:.05}.get(p,.10))
X=[]
for l in LS:
    x=scene.sound(l['id'])
    if x is not None:X.append((l['at'],voice(l,x),{'me':-.16,'fr':.16}[l['who']]))
laugh=[l for l in LS if l['text'].startswith('...Heh-heh-heh-heh. Okay')]
x=scene.sound('09_08_me');g=say.gaps(x) if x is not None else []                                 # the last thing that is heard: the mosquito, and the hand
if x is not None:
    y=x[g[0][1] if g else int(.55*len(x)):];y=y[:int(1.15*R)].copy();m=int(.02*R);y[-m:]*=np.linspace(1,0,m);X.append((ca(26,-1)+.1,y,-.1))
# ================= mix
n=int(LEN*R);V=say.bus(X,n)
if HAS=='replay':                                                                               # the game's steps are very soft beside its blows: soft ones up to 9 dB louder, blows up to 5 dB softer
    w=R//50;e_=np.abs(GA[:len(GA)//w*w]).reshape(-1,w*2).max(1);e_=np.array([e_[max(0,i-6):i+20].max() for i in range(len(e_))]);k_=np.convolve(np.pad(np.clip((.12/np.maximum(e_,1e-4))**.45,.56,2.8),8,'edge'),np.hanning(17)/np.hanning(17).sum(),'valid')
    GA*=np.interp(np.arange(len(GA)),np.arange(len(k_))*w+w/2,k_)[:,None]
def box(v,w):c=np.cumsum(np.pad(v.astype('f8'),(w//2+1,w-w//2)));return (c[w:]-c[:-w])[:len(v)]/w                # running mean, as quick for a wide window as for a narrow one
def comp(x,th,ratio,win=.06):p=np.maximum(0,box((x**2).mean(1),int(win*R)));l=10*np.log10(p+1e-9);g=np.minimum(0,(th-l)*(1-1/ratio));g=box(g,int(.03*R));return x*(10**(g/20))[:,None].astype('f4')
B=(M*.60+GA*1.0+MU*.80)[:n];B*=10**(-21/20)/np.sqrt((B**2).mean());B=comp(B,-23,2.4,.12);duck=say.duck(V[:,0]+V[:,1],-7)[:,None];x=B*duck*.8+V;x*=10**(-16.5/20)/np.sqrt((x[np.abs(x).max(1)>.01]**2).mean());x=np.tanh(x*1.05)*.92;m=int(.3*R);x[-m:]*=np.linspace(1,0,m)[:,None]
w=wave.open(sys.argv[1],'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(R);w.writeframes((np.clip(x,-1,1)*32767).astype('<i2').tobytes());w.close()
db=lambda y,q=10:(20*np.log10(np.sqrt((y[:len(y)//(q*R)*q*R].reshape(-1,q*R,2)**2).mean((1,2)))+1e-6)).round().astype(int).tolist()
print('length',round(LEN,1),'recording has sound:',HAS,'| dB per 10 s',db(x),'| tune',db(MU[:n]*.8),'| effects',db(M[:n]*.6))
