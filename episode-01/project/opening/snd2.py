# sound for the whole opening: part one (snd1) + respawn, sofa, punches, caves, title
import os,sys;S=__import__('os').path.abspath(__file__+'/../..')+'/';sys.path.insert(0,S+'opening')
import open2 as O
src=open(S+'opening/snd1.py').read();cutp=src.index("n=int(502/30*R)");import lines as LN
if O.BLANK:              # no captions: drop the sounds that belong to letters
    LN.beats=lambda L:[]
    for k in ("fxs('whoosh',F(80)","for j in range(5):add(mc('random/break',1.3),F(147","add(mc('dig/wood3',.8),F(262)","fxs('thud',F(352)","for j in range(5):add(mc('random/pop',1.1-.1*j),F(402"):
        assert src.count('\n'+k)==1,k;src='\n'.join(l for l in src.split('\n') if not l.startswith(k))
    cutp=src.index("n=int(502/30*R)")
exec(src[:cutp].replace('N=int(16.74*R)+R','N=int(O.END/30*R)+2*R'))
b=O.B
# respawn: button, the picture turns to blocks
add(mc('random/click_stereo'),F(497),.9);fxs('riser',F(505),.16,d=.5)
for k in range(5):add(mc('note/hat',.7+.12*k),F(500+k),.22);add(mc('note/hat',1.3-.1*k),F(505+k),.18)
add(mc('random/levelup',1.1),F(505),.22)
# light tune under the talk, stops dead at each punch
def loop(a,z,v,roots=(6,9,4,1)):
    t=a;k=0
    while t<z-.02:
        r=roots[(k//8)%4]
        if k%4==0:note('bass',t,r,.42*v)
        if k%4==2:note('hat',t,14,.10*v);note('harp',t,r+16,.13*v);note('harp',t,r+19,.10*v)
        if k%8 in(3,6):note('xylobone',t,r+(12 if k%8==3 else 9),.10*v)
        t+=.25;k+=1
loop(F(b('s1')+3),F(O.P1),1.8)
loop(F(b('s6')+6),F(O.P2),.9)
# waves of the hands, cuts
for n in('s2','s3'):fxs('whoosh',F(b(n)),.42,d=.4)
fxs('whoosh',F(b('s4')),.34,d=.36);fxs('whoosh',F(b('s7')+3),.5,d=.3,peak=.6)
def cloth(t,g=.5,r=1.):add(mc('step/cloth1',r),F(t),g)
s5=b('s5');add(mc('step/cloth2',.9),s5/30+.15,.6);add(mc('step/cloth1',.9),F(s5+18),.7)      # the friend hops on the arm of the sofa
# punch one
p=O.P1;fxs('whoosh',F(p-1),.5,d=.22,peak=.8);add(mc('entity/player/attack/strong1',.95),F(p),1.);add(mc('damage/hit1'),F(p),.9);fxs('impact',F(p),.62);fxs('thud',F(p),.7);add(mc('step/cloth2',.8),F(p+14),.8)
# punch two, freeze, fall
p=O.P2;add(mc('entity/player/attack/knockback1',.85),F(p),1.1);add(mc('entity/player/attack/strong2',.8),F(p),1.);add(mc('damage/hit2',.95),F(p+1),1.);fxs('impact',F(p),1.);fxs('rumble',F(p+2),.25,d=.9);fxs('whoosh',F(p+14),.4,d=.6,peak=.4)
add(mc('damage/fallbig',.95),F(p+25),.85);fxs('thud',F(p+25),.7)
# his cave: only the fire at first, then the sign and a proud chord
s9=b('s9');fire=mc('fire/fire');z=F(b('hut'))-F(s9);q=fire[:int(z*R)].copy();m=int(.2*R);q[:m]*=np.linspace(0,1,m)[:,None];q[-600:]*=np.linspace(1,0,600)[:,None];add(q,F(s9),1.5)
for t,g in((s9+8,.4),(s9+14,.4),(s9+22,.4),(s9+48,.35),(s9+54,.35)):cloth(t,g*.6)
w=s9+23;fxs('impact',F(w),.6);fxs('thud',F(w),.6)
for d,ns in((0,(6,10,13,18)),(8,(8,12,15,20)),(16,(11,15,18,23)),(24,(13,18,22,25))):
    for n_ in ns:note('pling',F(w+d),n_,.17);note('bell',F(w+d),n_,.10)
    note('bass',F(w+d),ns[0],.5);note('bd',F(w+d),12,.5);note('hat',F(w+d+4),14,.12)
# my cave: the door, a small sign, one sad note after the other
h=b('hut');add(mc('block/wooden_door/open1'),F(h+9),.9)
x=ld(__import__('os').path.abspath(__file__+'/../../../../episode-01/ME_cave_hut_1080p_no_music.mp4'),('-ss',str(O.HT0),'-t',str(68/30),'-vn')).copy();m=int(.02*R);x[:m]*=np.linspace(0,1,m)[:,None];x[-m:]*=np.linspace(1,0,m)[:,None];add(x,F(h),1.1)
add(mc('dig/wood2',.9),F(h+19),.7);add(mc('random/break',1.4),F(h+30),.35)
for d,s_ in((20,10),(29,9),(38,8),(47,6)):note('didgeridoo',F(h+d),s_+4,.26);note('xylobone',F(h+d),s_,.16)
for c,f in((k,k) for k in O.CAP):
    for j,t in enumerate(LN.beats(c['t'])):
        e=c['ein']
        if e in('pop','stamp','turn','ego'):add(mc('random/click',1.7+.04*(j%3)),F(t),.10)
        elif e=='stone':add(mc(f'dig/stone{j%3+1}',1.1+.04*j),F(t+4),.28)
        elif e=='type':add(mc('random/click',1.35),F(t),.13)
        elif e=='clash' and j==0:fxs('thud',F(t+7),.6);add(mc('random/break',.9),F(t+7),.25)
if not O.BLANK:add(mc('random/pop',.8),F(b('s2')+24),.55)
for c in O.CAP:                                          # yells: a hit per word, and the bleep over the scrambled word
    if c['ein'] in('yell','scream'):
        for t in LN.beats(c['t']):fxs('thud',F(t),.8);add(mc('random/break',1.6),F(t),.07)
        k=[j for j,q in enumerate(c['txt']) if q=='§']
        if k:
            t0=c['t'][k[0]];l=int(.36*R);y=.3*np.sin(2*np.pi*1000*np.arange(l)/R);m=240;y[:m]*=np.linspace(0,1,m);y[-m:]*=np.linspace(1,0,m);add(np.stack([y,y],1).astype('f4'),F(t0),1.)
for k in range(3,46,6):add(mc('step/cloth1',1.2),F(b('bro')+k),.6)
# title
t=b('title');fxs('whoosh',F(t+5),.6,d=.45,peak=.85);fxs('impact',F(t+6),.8);add(mc('random/pop',.8),F(t+11),.45);add(mc('random/pop',1.),F(t+17),.45);fxs('impact',F(t+28),1.);add(mc('entity/player/attack/strong1',.7),F(t+28),.8);add(mc('random/break',.6),F(t+28),.4)
for d in range(6,28,4):note('snare' if (d//4)%2 else 'bd',F(t+d),12,.4)
for n_ in(6,13,18,22):note('pling',F(t+28),n_,.22);note('bell',F(t+28),n_,.14)
note('bass',F(t+28),6,.7);note('bd',F(t+28),12,.8)
n=int(O.END/30*R);x=(M+.9*MU)[:n];x*=10**(-15/20)/np.sqrt((x**2).mean());x=np.tanh(x*1.05)*.92;m=int(.25*R);x[-m:]*=np.linspace(1,0,m)[:,None]
w=wave.open(S+'opening/open2_'+LANG+('_blank' if O.BLANK else '')+'.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(R);w.writeframes((x*32767).astype('<i2').tobytes());w.close();x=x[:len(x)//24000*24000]
e=20*np.log10(np.sqrt((x.reshape(-1,R//2,2)**2).mean((1,2)))+1e-6);print(LANG,'half-second dB',e.round().astype(int).tolist(),'peak',round(float(abs(x).max()),3))
