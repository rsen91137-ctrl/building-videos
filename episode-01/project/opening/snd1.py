import sys,subprocess,wave,numpy as np
S=__import__('os').path.abspath(__file__+'/../..')+'/';sys.path.insert(0,__import__('os').path.abspath(__file__+'/../../../../.claude/skills/video-effects/scripts'))
import sfx,os;sys.path.insert(0,S+'opening');import lines as LN;LANG=os.environ.get('LANG_','zh');TM=LN.times(LANG)
R=48000;N=int(16.74*R)+R;M=np.zeros((N,2),'f4');MU=np.zeros((N,2),'f4');C={}
def ld(p,a=()):
    if (p,a) not in C:C[(p,a)]=np.frombuffer(subprocess.run(['ffmpeg','-v','error',*a,'-i',p,'-f','f32le','-ar','48000','-ac','2','-'],capture_output=True,check=True).stdout,'<f4').reshape(-1,2)
    return C[(p,a)]
def rs(x,r):
    if r==1:return x
    n=int(len(x)/r);t=np.arange(n)*r;return np.stack([np.interp(t,np.arange(len(x)),x[:,c]) for c in(0,1)],1).astype('f4')
def add(x,t,g=1.,pk=0.,bus=None,pan=0.):
    b=M if bus is None else bus;i=int((t-pk)*R);x=x*g*np.array([1-max(0,pan),1+min(0,pan)],'f4')
    if i<0:x=x[-i:];i=0
    n=min(len(x),N-i);b[i:i+n]+=x[:n]
mc=lambda n,r=1.:rs(ld(S+'opening/snd/'+n.replace('/','_')+'.ogg'),r)
def fxs(k,t,g=1.,**a):x,pk=sfx.SFX[k](**a);add(x,t,g,pk)
F=lambda i:i/30
nt=lambda s:2**((s-12)/12)
# ---- note block tune: thinking (0-2.5), then a beat under the options (4.1-13.2), silence when the golem looks
def note(k,t,s,g):add(mc('note/'+k,nt(s)),t,g,bus=MU)
for t,s in((0,6),(.5,9),(1.,6),(1.25,5),(1.5,3),(2.,1)):note('bass',t,s,.55)
for t,s in((.25,18),(.75,21),(1.25,18),(1.75,15)):note('xylobone',t,s,.16)
for t,s in((2.5,13),(2.58,17),(2.66,20),(2.76,25)):note('bell',t,s,.34)
def groove(a,b,roots):
    k=0;t=a
    while t<b-.01:
        q=int(round((t-a)*4));r=roots[int((t-a)//2)%len(roots)]
        if q%4==0:note('bd',t,12,.55)
        if q%4==2:note('snare',t,12,.26)
        note('hat',t,14,.10)
        if q%8 in(0,3,4,6):note('bass',t,r+(12 if q%8==3 else 0),.5)
        if q%8 in(0,2,5,7):note('pling' if q%16<8 else 'harp',t,r+[12,16,19,24][(q//2)%4]-(1 if r==3 else 0),.13)
        t+=.25
groove(4.,13.2,[6,1,3,1,6])
note('didgeridoo',15.05,6,.4);note('bass',15.05,1,.6);note('bass',15.4,0,.5);note('bass',15.75,-1,.5);note('bass',16.1,-3,.5)
# ---- effects
fxs('whoosh',.18,.35)
for i,r in((21,.85),(32,1.),(43,1.15)):add(mc('random/pop',r),F(i),.5)
for k,g in((0,.10),(1,.12)):
    for j,t in enumerate(LN.beats(TM['ask'][k])):add(mc('random/click',1.7+.2*k+.04*(j%3)),F(t),g)
fxs('whoosh',F(80),.3,d=.4,peak=.4)
for j,t in enumerate(LN.beats(TM['cave'])):add(mc(f'dig/stone{j%3+1}',1.1+.05*j),F(t+4),.32)
for j in range(5):add(mc('random/break',1.3),F(147+2*j),.10)
for j,t in enumerate(LN.beats(TM['jungle'])):add(mc('random/pop',.9+.09*j),F(t+1),.24)
add(mc('dig/wood3',.8),F(262),.8);fxs('whoosh',F(263),.25,d=.3)
for t in LN.beats(TM['village'][0]):
    if t>334:add(mc('note/hat',1.4),F(t),.36)
fxs('thud',F(352),.8);add(mc('random/break',.7),F(352),.3)
for j in range(5):add(mc('random/pop',1.1-.1*j),F(402+2*j),.16)
for t in LN.beats(TM['end']):add(mc('random/click',1.35),F(t),.15)
add(mc('random/click'),F(75),.5);add(mc('random/orb',.8),F(75),.35)
for i in(91,211,331):fxs('impact',F(i),.62);add(mc('random/pop',.7),F(i),.4)
fxs('whoosh',F(115),.4,d=.35,peak=.7)
for i,n in((117,1),(119,2),(121,3)):add(mc(f'dig/stone{n}',.8),F(i),.9)
add(mc('random/break',.75),F(123),.8);fxs('impact',F(123),.5)
for i in range(6):add(mc(f'dig/stone{i%3+1}',.7+.1*i),F(125+2*i),.35)
fxs('whoosh',F(143),.45);fxs('whoosh',F(166),.4,d=.4);fxs('switch',F(181),.4);fxs('impact',F(181),.35)
fxs('whoosh',F(233),.5,d=.35,peak=.75);add(mc('dig/wood1',.7),F(236),1.);add(mc('random/break',.9),F(236),.45);fxs('impact',F(236),.4)
fxs('whoosh',F(256),.45);fxs('whoosh',F(285),.4,d=.4);fxs('impact',F(300),.35);add(mc('random/pop',.85),F(312),.6)
fxs('whoosh',F(353),.5,d=.3,peak=.75);add(mc('entity/player/attack/sweep1'),F(355),.8)
fxs('whoosh',F(376),.4)
for i,n,p in((368,'mob/villager/hit1',1.),(389,'mob/villager/hit2',1.)):add(mc(n,p),F(i),.75);add(mc('entity/player/attack/strong1'),F(i),.7)
for i in(399,409):add(mc('mob/irongolem/walk1',.7),F(i),1.);fxs('thud',F(i),.5)
add(mc('mob/irongolem/throw'),F(425),1.1);add(mc('entity/player/attack/knockback1',.8),F(425),1.);fxs('impact',F(425),1.);fxs('whoosh',F(434),.4,d=.8,peak=.4)
fxs('impact',F(450),.7);add(mc('random/click'),F(450),.4)
for t,s,n in((F(142),.0,'stone'),(F(160),.0,'stone')):add(mc('dig/stone2'),t,.6)
for i,n in((265,'dig/wood2'),(274,'dig/wood3')):add(mc(n),F(i),.6)
# ---- the recordings' own sound under the first-person bits
def clip(f,t,d,at,g):x=ld(S+f'clip/{f}.mp4',('-ss',str(t),'-t',str(d))).copy();m=int(.02*R);x[:m]*=np.linspace(0,1,m)[:,None];x[-m:]*=np.linspace(1,0,m)[:,None];add(x,at,g)
clip('cave',2.72,.62,F(123),3.2);clip('cave',4.2,.55,F(166),3.2);clip('jungle',3.4,.7,F(236),3.);clip('jungle',9.18,.55,F(285),3.);clip('village',3.2,.7,F(356),1.);clip('village',13.4,.8,F(398),1.)
n=int(502/30*R);x=(M+.9*MU)[:n];x*=10**(-15/20)/np.sqrt((x**2).mean())*1.;x=np.tanh(x*1.05)*.92;m=int(.05*R);x[-m:]*=np.linspace(1,0,m)[:,None]
w=wave.open(S+'opening/open1_'+LANG+'.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(R);w.writeframes((x*32767).astype('<i2').tobytes());w.close()
x=x[:len(x)//12000*12000];e=np.sqrt((x.reshape(-1,R//4,2)**2).mean((1,2)));print('quarter-second level dB',(20*np.log10(e+1e-6)).round().astype(int).tolist(),'peak',abs(x).max())
