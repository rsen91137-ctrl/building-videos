# Act 3, "one day in his cave": every shot, its place on the beat and its camera, its people and its lamps.
# shots.py H FPS LIST [names..]   writes LIST.txt + .key + .pup for film.sh ; H only sets how long the first picture may load
# b0 b1 = beats of the music (base.BT) ; views are joined at even speed, so every cut comes in the middle of a move ; times of people and lamps count from the cut
from base import *
SH={}
def shot(n,b0,b1,views,fig=(),lamp=(),mode='even',time=6000,rd=10,each=None):SH[n]=dict(b0=b0,b1=b1,views=views,fig=fig,lamp=lamp,mode=mode,time=time,rd=rd,each=each)
B=lambda b:b*T                                    # beats -> seconds from the cut
def light(t,*ps,level=9):return [(t,*p,f'light[level={level}]','air') for p in ps]     # a lamp nobody sees: only the picture, never the world
def switch(L,at,on=False):
    """lamps L change at the times at[i % ..]: groups in the order given"""
    return [(t,x,y,z,(a if on else o),a) for (x,y,z,a,o),t in zip(L,at)]
def groups(L,p,ts):
    """the lamps sorted by distance from p, in len(ts) groups of the same size, one time each"""
    L=sorted(L,key=lambda l:np.linalg.norm(np.array(l[:3])-p));k=len(ts);return L,[ts[min(k-1,i*k//len(L))] for i in range(len(L))]
# ---------------------------------------------------------------- arrive
v=V(-50,84,96,-134,0,45);shot('out1',0,13,[v.go(-4,0,-4),v.go(4,0,0)],time=12300,rd=22)
v=V(-9.5,60.62,84.5,-90,-4,55);p,y=path([(-4.5,60,83.6),(5,60,78.5)],3.0,-.5);shot('hall',13,19,[v.go(-.6,.8),v.go(1.2,-.6)],time=6000,fig=[Fig(FR,p,y)])
v=V(6.5,55.8,63.5,-135,-5,52);p,y=path([(8.6,54,61.4),(18,54,52)],2.6,-.4);shot('gate',19,25,[v.go(-.6,0),v.go(1.4,0)],time=6000,fig=[Fig(FR,p,y)])
v=V(39.5,39.62,28.5,-45,2,52);L=lamps(36,62,37,56,20,48);L,t=groups(L,v.p,[B(.0),B(1),B(2),B(3)])
shot('well',25,33,[v.go(-.2,0,-.5,0,-3),v.go(1.7,.5,.5,2,1)],lamp=[(-9,x,y_,z,o,a) for x,y_,z,a,o in L]+switch(L,t,True))
# ---------------------------------------------------------------- bed and bath
v=V(49.5,44.95,44.6,0,4,50);g=turn((.2,42.55),(.9,43.45),(2.3,43.45),(2.8,42.4))
shot('bed1',94,100,[v.go(0,.5,0),v.go(1.3,-.4,.25)],fig=[Fig(ME,lambda t,g=g:(48.4,g(t),54.45),180,turn((1.1,180),(1.4,214),(1.9,214),(2.2,180)),8)])
STAIRS=[(49.5,39,54.4),(49.7,39.5,55.7),(49.3,40.5,56.4),(48.6,40.5,56.9),(47.6,41,57.3),(46.7,41,57.2),(45.9,41.5,56.3),(45.0,42,55.2),(43.9,42.5,54.1),(43.4,43,52.6),(43.4,43,50.4)]      # the way the two of them walked on the tour
p,y=path(STAIRS,1.5,-1.9)                                                                 # from the bath round the bamboo up to the bedroom: he walks ahead, the camera looks up along the stems
shot('bam',85,94,[V(49.45,40.5,52.3,19,-11,62),V(49.4,40.95,53.15,30,-19,63)],fig=[Fig(FR,p,y)],lamp=light(-9,(49,42,53),(46,45,52),(45,43,57),level=11))
v=V(52.9,39.4,52.3,-148,1,56);shot('bath1',72,79,[v.go(-.2,-.3),v.go(1.7,.3,.45,2,3)],fig=[Fig(FR,(54.0,37.75,47.0),-140,sway(-140,12,.25),-4,3)],lamp=light(-9,(51,41,46),(54,41,49),level=13))
v=V(49.6,40.5,47,-62,7,56);shot('bath2',79,85,[v.go(-.1,-.1),v.go(.9,1.2)],fig=[Fig(FR,(52.5,37.75,49.4),-60,sway(-75,12,.25),-4,3)],lamp=light(-9,(51,41,52),(54,41,47),level=13))
# ---------------------------------------------------------------- at home
v=V(93.5,56.75,-52.3,158,4,50);shot('kit1',100,106,[v.go(-.2,.1),v.go(1.5,-.5)],fig=[Fig(FR,(91.0,55,-60.6),180,turn((0,180),(1.2,150),(2,195),(3,170)),18,item='cooked_beef',swing=swings(.5,1.3,2.1,2.9))])
v=V(85.5,57.6,-47.5,90,4,50);p,y=path([(80.3,55,-52.4),(77.3,55,-45.5)],2.0,.2);shot('kit2',106,112,[v.go(0,-1.3),v.go(.3,.9)],fig=[Fig(ME,p,y,lambda t,y=y:y(t) if t<1.2 or t>2.0 else -75,6,1,item='cake')],lamp=light(-9,(79,57,-50),(78,57,-47),level=14))
v=V(76.5,49.5,-55.5,-40,-2,52);p,y=path([(88.4,47.0,-49.2),(88.2,47.0,-45.3),(82.4,47,-44.6)],2.3,.1);shot('liv1',33,40,[v.go(-.1,.75),v.go(1.1,-1.0)])
v=V(85.5,48.62,-44.5,105,-4,50);p,y=path([(83.0,47.0,-44.7),(79.6,47.0,-44.9),(78.4,47,-47.4)],1.7,0);shot('liv2',40,46,[v.go(-.4,-1.0),v.go(.3,.45)],fig=[Fig(FR,p,y)])
v=V(79.3,48.7,-48.0,-129,-1,50);shot('liv3',46,52,[v.go(0,.8),v.go(1.2,-.5)],fig=[Fig(FR,(81.9,46.9,-52.2),-85,sway(-95,14,.3),0,3)])
v=V(55.4,49.6,-62.5,90,0,46);p,y=path([(50.4,48,-62.5),(43.5,48,-62.5)],1.5,-.5);shot('lib',52,58,[v,v.go(3.2)],fig=[Fig(FR,p,y)],lamp=light(-9,(53,50,-63),(49,50,-63),(46,50,-63),level=15))
v=V(62.5,49.62,-61.2,12,6,50);shot('ench',58,64,[v.go(-.3,.25,.1,3),v.go(.35,-.65,0,-7)])
v=V(33.0,33.35,35.2,180,1,46);shot('fence1',64,67,[v.go(.6),v.go(2.4)],fig=[Fig(FR,(33,32.07,26.6),180,item='iron_sword',swing=swings(.25,1.0))])
v=V(35.7,33.45,31.0,149,2,50);st=turn((.25,0),(.5,1.2),(.95,1.2),(1.2,2.3),(2.2,2.3));bk=turn((.25,0),(.55,.8),(1.15,1.0),(1.4,2.9))
shot('fence2',67,72,[v.go(-.2,.2),v.go(1.5,-.2)],fig=[Fig(FR,lambda t,st=st:(32.9,32.07,27.4-st(t)),180,item='iron_sword',swing=swings(-.2,.3,.72,1.08,1.5)),Fig(ME,lambda t,bk=bk:(32.9,32.07,24.8-bk(t)),0,item='wooden_sword',swing=swings(-.35,.45,.9),hurt=lambda t:max(0,1-(t-1.2)/.45) if t>1.2 else 0)])
v=V(60.5,33.62,23.5,-42,4,52);shot('mich1',112,120,[v.go(-.3,-.6),v.go(1.2,.5)])
v=V(66.5,32.4,32.6,98,3,50);shot('mich2',120,128,[v.go(.1,.9,-.3),v.go(.6,-.3,.4)],fig=[Fig(FR,(61.6,30.0,29.4),75,turn((0,75),(1.2,105),(2.4,105),(3.2,60)),6,0,item='cookie',swing=swings(1.5,1.9))])
# ---------------------------------------------------------------- dinner
din=light(-9,*[(x,52,z) for x,z in ((-10,-26),(-4,-30),(3,-29),(-8,-19),(-1,-22),(5,-24),(-9,-13),(-3,-14),(2,-18),(-2,-9),(3,-11),(9,-29))],level=15)
eat=lambda t0:(lambda t:[-.9-.9*max(0,np.sin(2.2*(t+t0))),-.35,0,-.25,0,0])
duo=[Fig(FR,(-2.55,47.95,-15.0),90,sway(90,14,.22),4,3,item='cooked_beef',arms=eat(0)),Fig(ME,(-5.45,47.95,-15.0),-90,sway(-90,16,.31,1),4,3,item='cake',arms=eat(1))]
v=V(2.9,49.95,-23.9,72,2,48);shot('rest1',128,136,[v,V(4.3,52.2,-24.4,72,10,48)],mode='both',lamp=din)
v=V(-4.85,50.2,-20.6,-10,7,42);shot('rest2',136,142,[v,v.go(.9,.1)],lamp=din,fig=[Fig(FR,(-2.55,47.95,-15.0),90,turn((.5,70),(1.2,2),(2.3,2),(2.9,40)),4,3,item='cooked_beef',arms=eat(0)),Fig(ME,(-5.45,47.95,-15.0),-90,sway(-112,16,.31,1),4,3,item='cake',arms=eat(1))])
v=V(-5.5,50.5,-10.5,-160,0,52);shot('rest3',142,147,[v.go(-.5,.9),v.go(.8,-.6)],lamp=din)
v=V(1.5,50.5,-29.5,42,5,50);shot('rest4',147,152,[v.go(0,.1),v.go(.9,-.9)],lamp=din,fig=duo)
scr=[(-9,32,y_,z,'lime_concrete','air') for y_ in range(32,43) for z in range(-9,10)]
sl_=light(-9,*[(29,y_,z) for y_ in (34,38,41) for z in (-8,-4,0,4,8)],level=15)
v=V(20.6,37.4,.5,-90,0,50);hop=lambda t:36.42+max(0,.45*np.sin(np.pi*((t-3.6)%.5)/.5)) if 3.6<t<5.6 else 36.42
shot('film1',152,164,[v,v,v,V(20.2,37.42,.5,-90,0,50),V(17.6,37.7,.5,-90,1,50),V(14,38.3,.5,-90,2,50),V(10.4,38.9,.5,-90,4,50),V(8,39.2,.5,-90,5,50),V(7.2,39.25,.5,-90,5,50)],lamp=scr+sl_+light(-9,(17,40,0),(14,40,0),level=8),
    fig=[Fig(FR,(10.6,36.42,-1.15),-90,sway(-90,5,.3),0,3),Fig(ME,lambda t,hop=hop:(10.6,hop(t),2.15),-90,turn((3.8,-90),(4.1,-130),(5.2,-130),(5.6,-90)),0,3)])
v=V(16.2,38.0,.5,90,0,42);shot('film2',164,168,[v.go(-.2,.25),v.go(.9,-.15)],lamp=scr+light(-9,(13,39,0),(13,39,3),(13,39,-2),(14,37,0),level=15),
    fig=[Fig(FR,(10.6,36.42,-1.15),-90,sway(-90,5,.3),0,3),Fig(ME,lambda t:(10.6,36.42+abs(.35*np.sin(np.pi*t/.5)),2.15),-90,turn((.6,-90),(1,-50),(1.5,-50),(1.9,-90)),0,3,arms=lambda t:[-2.9+.25*np.sin(12*t),0,0,-2.9-.25*np.sin(12*t),0,0])])
# ---------------------------------------------------------------- night
v=V(87.5,49.5,-49.5,82,3,52);L=lamps(72,92,44,56,-62,-36);L,t=groups(L,v.p,[B(4),B(3),B(2),B(1)]);p,y=path([(80.2,47,-44.5),(76.5,47,-47.5),(76.3,47,-50.8)],2.0,0);shot('off1',168,175,[v.go(0,-.4),v.go(.6,.4)],lamp=switch(L,t),fig=[Fig(FR,p,y)])
v=V(-5.5,50.6,-10.5,-160,1,52);L=lamps(-18,15,46,57,-40,-2);L,t=groups(L,v.p,[B(4.5),B(3.5),B(2.5),B(1.5),B(.5)]);shot('off2',175,182,[v.go(.6,-.4),v.go(0,.3)],lamp=switch(L,t))
v=V(43.5,39.62,25.5,0,1,52);L=lamps(36,62,37,56,20,48);L,t=groups(L,np.array([45,44,36]),[B(3.5),B(2.5),B(1.5)]);p,y=path([(47.5,39,31),(45.5,39,40.5),(45.5,39,43)],1.9,0)
shot('off3',182,189,[v.go(-.2,.3),v.go(.8,-.2)],lamp=switch(L,t))
v=V(53.7,45.45,45.9,44,8,50);L=lamps(42,58,42,48,40,56)
sl=[Fig(FR,(48.6,43.56,51.1),90,pose=2),Fig(ME,(50.4,43.56,51.1),90,pose=2)]
shot('off4',189,200,[v.go(0,.3),v.go(1.6,-.3)],lamp=switch(L,[B(5)]*len(L)),fig=sl)
v=V(46.6,45.0,48.4,-90,0,52);shot('deep1',200,216,[v,v.go(1.0),v.go(2.6),v.go(5.0,0,.15),v.go(8.4,0,.5),v.go(13.0,0,1.1)],lamp=[(-9,x,y_,z,o,a) for x,y_,z,a,o in L],fig=sl)
# ---------------------------------------------------------------- the deep
swim=lambda a,b,v,t0=0,bob=.12:path([a,b],v,t0)
wet=lambda *ps:[(-9,*p,'light[level=15,waterlogged=true]','water') for p in ps]
v=V(59.5,52.5,-27.5,-150,12,58);p,y=swim((57.4,51.3,-31.4),(66.8,51.5,-32.3),2.3,.25);shot('deep2',216,223,[v.go(-.4,-.6,-.6),v.go(.7,.1,.5)],lamp=wet((60,53,-31),(63,53,-32),(66,53,-31)),fig=[Fig(FR,p,y,lambda t,y=y:y(t)-58,-2,4)])
v=V(69.5,51,-25.5,160,0,56);p,y=swim((72.6,51.9,-30.7),(63.0,52.0,-30.0),2.6,.1);shot('deep3',223,230,[v.go(-.5,.9),v.go(1.2,-.8)],lamp=wet((66,54,-29),(69,54,-29),(71,54,-31)),fig=[Fig(ME,p,y,lambda t,y=y:y(t)-52,-4,4)])
v=V(71.3,50.3,-25.3,136,-19,58);p,y=swim((68.2,51.2,-27.9),(60.5,58.0,-33.0),1.25,-.1);p2,y2=swim((69.6,50.9,-28.6),(62.5,57.6,-34.5),1.25,-.1)
shot('deep4',230,240,[v.go(-.2,-.2,-.2),v.go(1.0,-.2,.7,-3,-5)],lamp=wet((68,55,-27),(66,56,-29),(64,57,-31),(67,53,-30),(62,59,-33)),fig=[Fig(FR,p,y,y,-25,4),Fig(ME,p2,y2,y2,-25,4)])
v=V(53.5,38.7,-19.5,0,-10,56);up=turn((1.1,37.6),(6.0,42.4));shot('lift',240,250,[v,v.go(.3,0,.3,0,-3),v.go(.6,0,.8,0,-7)],lamp=light(-9,(54,39,-17),(54,42,-17),level=15)+light(-9,(51,39,-17),(57,39,-17),(54,39,-10),level=14),fig=[Fig(FR,lambda t,up=up:(53.9,up(t),-13.6),180)])
W=[(54,y_,z) for y_ in (64,67,70) for z in (-14,)]+[(x,64,z) for x in (47,61) for z in (-20,-8)]+[(x,67,z) for x in (50,58) for z in (-17,-11)]
glow=lambda t:[(q,*p,'light[level=15,waterlogged=true]','water') for p,q in zip([p for p in W if state(*p).startswith('water')],t)]
v=V(54,63.3,24,180,-6,56);shot('lake1',250,261,[v,V(54,64.3,18,180,-7,56),V(54,66.2,11,180,-7,56)],lamp=glow([B(2*(i//3)) for i in range(20)]))
v=V(63.5,64.5,-65.2,0,0,36).to(54,66.6,-14);shot('lake2',261,270,[v.go(-.5,.5),v.go(.9,1.6)],lamp=glow([-9]*20),fig=[Fig(ME,(59.3,62.4,-58.6),15,sway(12,10,.3),-4,3)])
up2=turn((.4,69.0),(1.35,72.6),(1.9,72.0),(2.8,72.25),(3.8,72.05),(5,72.2))
shot('lake3',270,279,[V(50.3,72.9,-10.1,0,0,50).to(54,72.9,-14),V(49.6,73.4,-9.3,0,0,50).to(54,72.9,-14),V(46.6,75.6,-6.0,0,0,52).to(54,71.6,-14),V(44.4,77.6,-3.6,0,0,54).to(54,70.6,-14)],lamp=glow([-9]*20)+light(-9,(51,74,-12),(53,76,-11),(51,75,-15),level=15),fig=[Fig(FR,lambda t,up2=up2:(54.0,up2(t),-13.9),-135,turn((1.9,-135),(2.7,-175),(3.6,-120)),0)])
# ---------------------------------------------------------------- morning
v=V(-4.5,61.6,61.5,-30,1,54);p,y=path([(-1.5,60,66.5),(4,60,75)],2.4,-.3);p2,y2=path([(-3.6,60,65.0),(2.4,60,76)],2.4,-.2);shot('up',279,286,[v.go(0,.5),v.go(1.5,-.5,.4)],fig=[Fig(FR,p,y),Fig(ME,p2,y2)])
clock=lambda a,b,L:(lambda t:[f'w time set {int(a+(b-a)*min(1,max(0,(t+.5)/(L+1))))}'])                      # the sun runs while the camera rolls
v=V(-50,84,96,-134,0,45);shot('night',286,296,[v.go(4,0,2),v.go(-3,0,-2)],time=18500,rd=22,each=clock(18500,22200,B(10)))
v=V(48.5,71.62,-121.5,-88,-4,54);shot('isle',296,304,[v.go(-.5,-.5,-.1),v.go(.8,.6,.3)],time=22480,rd=22,each=clock(22480,22740,B(8)))
v=V(-46.9,70.72,96.0,-113,-4,50);FP,MP=(-43.2,69,92.9),(-42.1,69,95.0)
shot('dawn1',304,318,[v,v.go(-.7,0,.2),v.go(-2.2,.1,.6)],time=22740,rd=22,each=clock(22740,23170,B(14)),fig=[Fig(FR,FP,-113,turn((2,-113),(2.8,-96),(4.8,-96),(5.6,-113)),0),Fig(ME,MP,-113,turn((3.2,-113),(3.9,-140),(6.2,-140),(7,-113)),0)])
v=V(-38.4,70.5,92.6,72,2,46);v.to(-42.7,70.25,94.0)
shot('dawn2',318,328,[v,v.go(.7,.1)],time=23230,rd=22,each=clock(23230,23530,B(10)),fig=[Fig(FR,FP,-113,turn((1.3,-113),(2.3,67)),0),Fig(ME,MP,-113,turn((2.5,-113),(2.9,-150),(4.4,-150),(4.9,-113)),0)])
v=V(-48.9,71.4,96.9,-113,-4,50)
shot('dawn3',328,345,[v,v.go(-2.4,.2,1.0)],time=23530,rd=22,each=clock(23530,23990,B(17)),fig=[Fig(FR,FP,-113,turn((0,-113),(2.2,-113),(3.0,-96),(6,-96)),0),Fig(ME,MP,-113,-113,0)])
SOFT=('off4','lake3','deep4');TAIL=float(os.environ.get('TAIL',H))                        # the full half second after the cut only where two pictures overlap ; TAIL=.1 saves a tenth of the filming
def write(H_,fps,name,only=None,stills=None):
    """only = names ; stills = list of fractions of the shot: single pictures instead of the take"""
    dt=1/fps;C=['pack\tComplementaryUnbound_r5.10.1.zip'];rd=was=None;tot=0
    for n,s in SH.items():
        if only and n not in only:continue
        L=(s['b1']-s['b0'])*T+2*H;N=int(round((L-(0 if n in SOFT else H-TAIL))*fps));tot+=N
        if s['rd']!=rd:rd=s['rd'];was=None;C.append(f'rd\t{rd}')
        K=keys(s['views'],L,fps,s['mode']);open(D+f'shots/{n}.key','w').write('\n'.join(K)+'\n');R=list(SK)
        ev={};[ev.setdefault(int(np.clip(round((e[0]+H)*fps),0,N-1)),[]).append(f's {e[1]} {e[2]} {e[3]} {e[4]}') for e in s['lamp']]
        back={(e[1],e[2],e[3]):e[5] for e in s['lamp']}
        for f in range(N):
            R+=[f'{f} {e}' for e in ev.get(f,[])];R+=[g.row(f,i,f*dt-H,dt) for i,g in enumerate(s['fig'])]
            if s['each']:R+=[f'{f} {e}' for e in s['each'](f*dt-H)]
            if not s['fig'] and f not in ev:R.append(f'{f} n')
        R+=[f'{N} s {x} {y} {z} {a}' for (x,y,z),a in back.items()]+[f'{N} n']          # afterwards everything as it was
        open(D+f'shots/{n}.pup','w').write('\n'.join(R)+'\n');X=np.array([[float(c) for c in k.split()] for k in K])
        cam=lambda i:'\t'.join(f'{v:.3f}' for v in X[i][1:6])
        far=was is None or np.abs(X[0][1:4]-was).max()>60;was=X[0][1:4];pre=(150 if far else 40) if rd>12 else 40 if far else 14          # pictures thrown away first: one wait per picture, so in full HD the far chunks need many of them
        if stills:
            for j,u in enumerate(stills):i=int(u*(N-1));k=int(u*(len(X)-1));C+=[f'pup\t{n}\t{i}',f'shot\tq_{n}{j}\t{cam(k)}\t{X[k][6]:.0f}\t14\t{s["time"]}']
            C+=[f'pup\t{n}\t{N}']
        else:C+=[f'pup\t{n}\t0',f'shot\tpre\t{cam(0)}\t{X[0][6]:.0f}\t{pre}\t{s["time"]}',f'pup\t{n}',f'path\t{n}\t{fps}\t{N}\t4\t{X[0][6]:.0f}\t{s["time"]}',f'pup\t{n}\t{N}']
    open(D+f'showcase/{name}.txt','w').write('\n'.join(C+['pup\toff','quit'])+'\n');print(name,len(C),'lines',tot,'frames')
if __name__=='__main__':
    st=[float(x) for x in os.environ['STILLS'].split()] if 'STILLS' in os.environ else None
    write(int(sys.argv[1]),int(sys.argv[2]),sys.argv[3],sys.argv[4:] or None,st)
    e=sorted((s['b0'],s['b1'],n) for n,s in SH.items());print('gaps',[(a[2],b[2]) for a,b in zip(e,e[1:]) if a[1]!=b[0]],'end',BT(e[-1][1]),'shots',len(e),'mean',round(float(np.mean([(b-a)*T for a,b,_ in e])),2))
