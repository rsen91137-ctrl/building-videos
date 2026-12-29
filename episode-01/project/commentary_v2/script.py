# English commentary film, second cut: real speed by default, talk while walking, no shaking. Everything hangs on SOURCE seconds, so a clip can be
# lengthened without moving anything else by hand. 30 fps.
import numpy as np
FPS=30
# --- my recording: name, then pieces (source from, source to, speed) ; None = go on where the last piece stopped ; ('hold', source, seconds) = freeze
CL=[
('wood1', (.25,3.35,1)),                              # walk round the corner, real time
('wood2', (None,7.9,1.25)),('wood3',(None,11.4,1.5)),('wood4',(None,15.75,1.507426)),        # three logs, each a little quicker
('table', (20.622,21.872,1)),
('walk',  (27.725,30.225,1)),('boss',('hold',None,2.0)),                                        # over to the golem ; freeze: who he is
('fight', (None,38.45,1)),('spear',(38.5,38.767,.36)),('caught',('hold',38.8,4.5)),('dead',(38.9,40.0,.34)),
('again', (40.55,48.6,1)),('horse0',('hold',49.83,.75)),('horse1',(50.473,51.723,1)),('horse',(52.2,57.35,1)),('ride',(None,64.5,1)),('splat',(64.62,66.6,1)),
('back',  (66.75,71.3,1)),('back2',(None,75.2,1.25)),('log',(None,78.4,1.5),(None,79.5,1)),
('trav1', (87.0,90.6,1.15)),('trav2',(93.6,101.9,1.4)),('trav3',(105.9,107.9,1)),('trav4',(110.3,114.0,1.4)),('trav5',(116.9,120.8,1.25)),
('found', (None,122.4,1)),('mouth',(None,130.3,1.5)),('deep',(134.3,138.0,1)),('dark',(None,146.6,1.5)),('fire',(152.3,158.0,1)),
('dig1',  (159.4,165.4,1.5)),('dig2',(190.13,195.9,3)),('dig3',(205,212.5,3)),('room1',(222.3,226.6,1)),('dig4',(227.13,237.,4)),('dig5',(237.5,246.2,3.5)),
('room2', (247.6,251.3,1)),('wall',(299,311.5,2.5)),
('view',  (313.2,317.4,1)),('tree',(None,318.4,1)),('tree2',(321.35,323.1,1)),
('door',  (347.4,350.4,1.15),(None,352.0,1)),('door2',(None,354.2,1)),('plank',(375.35,380.8,1)),
('recess',(382.5,392,4)),('copper',(None,396.1,1.5)),
('kit1',  (408.9,410.75,1)),('kit2',(414.9,416.4,1)),('coal1',(None,425.5,1.5)),('coal2',(426,447,3.5)),('dusk',(456.3,461.5,1.1)),
('kit3',  (467.648,468.898,1)),('chest',(469.581,470.581,1)),('stun',('hold',470.581,5.25)),
('out',   (485.387,494.787,1.15)),('sheep',(None,499.6,1)),('sheep2',(506.3,512.3,1)),
('home',  (557.5,561.15,1)),('cook',(564.577,565.327,1)),('nobed',(565.981,569.281,1)),('vill',(583.1,588,1.5)),('steal',(None,594.9,1.4)),
('home2', (633.0,635.75,1)),('ready',(637.9,639.0,1)),('eat',(None,644.1,1)),
('bed',   (650.2,651.95,1)),('lookB',('hold',651.95,.75)),('lookF',('hold',655.52,.75)),('lookM',(642.7,643.45,1)),
('look2', (660.919,663.419,1)),('gape',('hold',None,2.5)),
]
TAIL=11.0                                                                                   # the friend's finished room, whole screen
def build():
    ME=[];t=0.;last=0.
    for n,*P in CL:
        a=t;K=[];SP=[]
        for p in P:
            if p[0]=='hold':
                s=last if p[1] is None else p[1];K+=[(t,s),(t+p[2],s)];SP.append(0.);t+=p[2];last=s
            else:
                s0=last if p[0] is None else p[0];d=(p[1]-s0)/p[2];K+=[(t,s0),(t+d,p[1])];SP.append(p[2]);t+=d;last=p[1]
        d=t-a;D=max(.5,round(d*4)/4)                                                        # cuts sit on half beats: the end of the clip gives way, the speed stays
        if P[-1][0]!='hold':
            o,s=K[-1];s+=(D-d)*SP[-1];last=s;K[-1]=(a+D,s)
        else:K[-1]=(a+D,K[-1][1])
        t=a+D;ME.append((n,a,t,K))
    return ME
ME=build();I0={m[0]:m for m in ME};END=int(round((ME[-1][2]+TAIL)*FPS))
A=lambda n:I0[n][1]                                                                         # clip start, end (film seconds)
Z=lambda n:I0[n][2]
def at(n,s):                                                                                # film second at which a source second is seen in clip n
    K=I0[n][3]
    for (a,u),(b,v) in zip(K,K[1:]):
        if min(u,v)-1e-6<=s<=max(u,v)+.13 and v!=u:return a+(s-u)/(v-u)*(b-a)
    raise ValueError(f'{s} is not in {n} {K}')
def T(c,x):return at(c,float(x[1:])) if isinstance(x,str) else A(c)+x
# --- lines: who, clip, when (seconds after the clip starts, or '@source second'), length, text ([..] coloured, * shout), gesture
L_=[
('me','wood1', .35,1.75,"Okay. Step one: [wood].",'one'),
('me','wood1','@2.5',1.35,"Ooh, that's a nice [corner].",'point'),
('fr','wood2', .85,1.45,"That's a guy's [house].",'point'),
('me','wood2',2.45,1.35,"I'm [borrowing] it.",'open'),
('fr','wood3', .35,1.5,"Is he getting it [back]?",'ask'),
('me','wood3',1.95,.95,"...No.",'no'),
('me','wood4', .75,1.65,"He's got [three] more corners.",'open'),
('me','table',-.2833,1.0,"Quick [sword]...",'low'),
('me','walk', -.3,1.35,"Now I need some [iron].",'think'),
('me','walk', 1.25,1.35,"And I know a [guy].",'point'),
('me','fight','@30.65',1.25,"Up, up, up...",'up'),
('me','fight','@32.15',1.4,"Can't [reach] me!",'open'),
('me','fight','@33.9',1.45,"This is called [strategy].",'smart'),
('fr','fight','@35.6',1.3,"It's called [bullying].",'low'),
('me','fight','@37.15',1.2,"Nearly... nearly...",'swing'),
('me','caught', .75,.95,"*WHO—",'open'),
('fr','caught',1.95,2.2,"Oh, that's [you]? Thought you were a zombie.",'open'),
('me','dead',  .1,1.55,"Zombies don't wear [shirts]!",'open'),
('fr','dead', 1.9,1.1,"They [do].",'low'),
('me','again', .2,1.25,"...Okay. They do.",'low'),
('me','again','@42.15',.95,"Hi. Me [again].",'wave'),
('me','again','@43.75',1.35,"Sword, sword, where's my [sword]...",'look'),
('me','again','@45.35',1.0,"Got it. Got it.",'up'),
('me','again','@47.4',1.1,"And that's [iron].",'proud'),
('me','horse0',.05,.95,"...Dude.",'open'),
('me','horse1',.3,1.65,"Why is your horse [upside down]?",'point'),
('fr','horse','@52.95',1.55,"Why's my head on [backwards]?",'point'),
('me','horse','@54.65',.95,"...Fair.",'low'),
('fr','horse','@55.85',1.0,"Want a [ride]?",'open'),
('me','ride', '@57.5',1.35,"Aw, he's kinda [sweet]—",'pet'),
('me','ride', '@59.15',1.4,"*WHY IS HE FLYING?!",''),
('fr','ride', '@60.7',1.05,"He does that.",'open'),
('me','ride', '@61.85',1.3,"*HOW DO I GET DOWN?!",''),
('fr','ride', '@63.25',1.2,"You'll [figure] it out.",'think'),
('fr','splat', .8,1.05,"There you [go].",'proud'),
('me','back',  .55,1.35,"I [hate] this village.",'low'),
('me','back', '@68.85',1.45,"My stuff. My [iron]. Okay.",'look'),
('me','back2', .35,1.75,"One more log, and I'm [leaving].",'one'),
('fr','log',   .15,1.75,"That one holds up the [roof].",'point'),
('me','log',  '@78.6',1.0,"...Still [standing].",'open'),
('me','trav1', .1,1.85,"That's it. I'm moving to a [mountain].",'point'),
('fr','trav1',2.1,.95,"Alone?",'ask'),
('me','trav2', .05,.95,"[Alone].",'proud'),
('me','trav2',1.45,1.45,"No spears. No [flying horses].",'no'),
('me','trav2',3.3,1.2,"Just me and... [dirt].",'open'),
('fr','trav2',4.7,1.3,"I can still [see] you.",'wave'),
('me','trav3', .1,.95,"No you can't.",'low'),
('me','trav3',1.2,1.15,"...Nice [view], though.",'point'),
('me','trav4', .55,1.4,"Careful. Careful...",'balance'),
('me','trav5', .1,1.2,"Don't look [down].",'balance'),
('me','trav5',1.5,1.0,"...I looked down.",'balance'),
('fr','trav5',2.55,.9,"You [lost]?",'ask'),
('me','found', .5,1.1,"No. I'm [home].",'proud'),
('fr','mouth', .75,1.4,"Is that the [whole] thing?",'ask'),
('me','mouth',2.4,1.2,"It's got [potential].",'smart'),
('fr','mouth',3.85,1.1,"It's a [hole].",'point'),
('me','deep',  .15,1.45,"A hole with [character].",'open'),
('me','deep', 2.35,1.2,"Bit [dark], though.",'look'),
('me','dark',  .75,1.25,"I can't see [anything].",'balance'),
('me','dark', 2.35,1.6,"Is this [coal]? Feels like coal.",'look'),
('fr','dark', 4.2,1.55,"Are you mining in the [dark]?",'ask'),
('me','fire','@153.25',1.4,"[Fire.] Behold.",'torch'),
('fr','fire','@155.0',1.4,"Nice. I'm on [pillars].",'proud'),
('me','fire','@156.7',1.0,"...[Pillars]?",'look'),
('me','dig1',  .3,1.4,"Dig. Dig. Dig.",'swing'),
('me','dig1', 2.1,1.5,"This is kinda [relaxing].",'open'),
('fr','dig2',  .15,1.6,"Table. Table. Table.",'low'),
('me','dig3',  .15,1.3,"How many [tables]?",'ask'),
('fr','dig3', 1.6,.95,"[All] of them.",'open'),
('me','room1',1.05,1.6,"Look at that. A [room].",'proud'),
('fr','room1',2.95,1.15,"Where's the [rest]?",'ask'),
('me','dig4',  .2,1.2,"I'm [getting] there!",'swing'),
('fr','dig5',  .1,1.15,"Is there a [plan]?",'ask'),
('me','dig5', 1.45,1.05,"This [is] the plan.",'swing'),
('me','room2', .5,1.75,"Okay. Basically a [mansion].",'proud'),
('fr','room2',2.5,1.05,"...Basically.",'low'),
('me','wall',  .4,1.4,"It needs a front [wall].",'think'),
('me','wall', 2.5,1.9,"And a gap. That's the [door] bit.",'smart'),
('me','view',  .35,1.35,"I mean, look at [that].",'point'),
('me','view', 2.15,1.75,"Bet he hasn't got a [view].",'smart'),
('me','tree',  .55,1.75,"And this wood belongs to [nobody].",'proud'),
('fr','tree2',1.5,.95,"[Growth].",'low'),
('me','door','@350.55',1.35,"Door. So it's a [house].",'proud'),
('fr','door2', .25,1.4,"That's how that [works]?",'ask'),
('me','plank', .35,1.55,"Bit of [decoration]...",'think'),
('me','plank','@378.35',.95,"...Nope.",'no'),
('fr','plank','@379.5',1.15,"I [liked] it.",'low'),
('me','recess',.35,1.5,"Now, the [kitchen].",'point'),
('me','copper',.3,1.0,"Ooh. [Shiny].",'look'),
('fr','copper',1.6,1.05,"That's [copper].",'low'),
('me','kit1',  .3,1.1,"[Kitchen].",'proud'),
('me','kit2',  .2,1.1,"[Bigger] kitchen.",'proud'),
('me','coal1', .35,1.5,"Need coal. Back in a sec.",'point'),
('fr','coal1',2.35,1.3,"You don't have [food].",'ask'),
('me','coal1',4.05,1.35,"One thing at a [time].",'open'),
('me','coal2', .35,1.6,"Coal. Coal. Ooh... [coal].",'swing'),
('fr','coal2',3.1,1.6,"You've been gone [ten minutes].",'ask'),
('me','dusk',  .55,.95,"...Wait.",'look'),
('me','dusk', 1.95,1.6,"When did it get [dark]?",'open'),
('me','kit3',  .15,1.6,"Six ovens. One [chef].",'chef'),
('fr','stun',  .35,1.2,"[Restaurant].",'proud'),
('me','stun', 2.1,1.25,"...Who's [coming]?",'ask'),
('fr','stun', 3.75,1.1,"Nobody [yet].",'low'),
('me','out',   .3,1.45,"Fine. I'll get [groceries].",'low'),
('me','out',  2.6,1.45,"It's really [dark] out here.",'balance'),
('me','out',  4.75,1.75,"I'm not scared. I'm just [talking].",'open'),
('me','sheep','@496.2',1.25,"Excuse me, [ma'am].",'wave'),
('me','sheep','@498.75',.9,"Thank you.",'pet'),
('fr','sheep2',.3,1.35,"What was that [scream]?",'ask'),
('me','sheep2',2.0,.95,"[Dinner].",'proud'),
('me','sheep2',3.7,1.6,"Sorry. Sorry! ...[Hungry].",'swing'),
('me','home',  .75,1.4,"Home sweet [hole].",'proud'),
('fr','cook',  .05,1.2,"I got a [couch].",'proud'),
('me','nobed', .75,1.75,"...I don't even have a [bed].",'low'),
('fr','vill',  .45,1.3,"Where are you [going]?",'ask'),
('me','vill', 2.1,.95,"Nowhere.",'no'),
('fr','steal', .75,1.55,"Is that the same [village]?",'ask'),
('me','steal',2.55,.95,"...No.",'no'),
('fr','steal',3.75,1.15,"Is that his [house]?",'ask'),
('me','home2', .85,1.6,"Oh, that smells [amazing].",'open'),
('me','eat',   .1,1.6,"Medium rare. [Chef's kiss].",'chef'),
('fr','eat',  2.0,1.45,"You're eating on the [floor].",'point'),
('me','eat',  3.75,1.3,"It's [open-plan].",'smart'),
('me','bed',   .45,1.25,"Aaand... [bed].",'proud'),
('me','lookB', .0,2.15,"Bed. Fire. Meat.",'count'),
('me','look2', .15,1.8,"No way his place beats [this].",'big'),
('fr','look2',2.25,1.0,"You done?",'ask'),
('me','hero', 1.35,1.6,"...Is that a [chandelier]?",'look'),
('fr','hero', 3.35,1.75,"That's just the [living room].",'show'),
('me','hero', 6.7,1.5,"...Can I [sleep] here?",'pet'),
('fr','hero', 8.65,.95,"[No].",'no'),
]
I0['hero']=('hero',ME[-1][2],END/FPS,[])
def lines():
    L=[]
    for w,c,x,d,t,g in L_:a=T(c,x);L.append((w,round(a*FPS)/FPS,round((a+d)*FPS)/FPS,t,g))
    return sorted(L,key=lambda q:q[1])
LINES=lines()
# --- share of the screen that is mine: (time, share, frames of the move)
SHARE=[(0,1.,0),(A('mouth')+.4,.55,16),(Z('mouth')-.1,1.,14),(at('fire',154.8),.55,14),(A('dig2')-.1,.40,14),(A('dig3')+1.4,.52,14),(A('room1')-.1,.72,14),(A('dig4')+1.5,.46,14),(A('wall')-.1,1.,14),
(A('kit1')-.1,.60,14),(A('coal1')-.1,1.,14),(A('chest')+.4,.5,14),(A('stun')+.2,.24,18),(A('out')-.1,1.,14),
(A('cook')-.2,.42,14),(A('nobed')+1.6,1.,14),(A('eat')+1.7,.55,14),(A('bed')-.1,1.,14),(A('gape')+.1,.74,14),(Z('gape')-1.,0.,30)]
# --- friend's films: (film second from, to, name, second of the film at the start)
FR=[(A('mouth'),Z('mouth')+1,'F_R2',.85),(at('fire',154.),A('wall')+1,'F_R2',5.6),(A('kit1')-1,A('coal1')+1,'F_R2',31.),(A('chest')-.5,A('out')+1,'F_R2',37.),
(A('cook')-1,Z('nobed')+1,'F_L',2.),(A('eat')+1,A('bed')+1,'F_L',8.),(A('gape')-1,Z('gape')-1.,'F_L',12.),(Z('gape')-1.,END/FPS+1,'F_H2',0.)]
# --- the list: (film second, word, small print)
LIST=['WOOD','IRON','CAVE','HOUSE','KITCHEN','FOOD','BED']
DONE=[(at('wood4',15.15),'borrowed'),(at('again',47.75)+.6,'it was his'),(A('mouth')+.1,'cozy'),(at('door',351.2),'has a door'),(A('kit3')+.5,'no food'),(at('sheep2',508.9),'very fresh'),(at('bed',651.45),'also borrowed')]
if __name__=='__main__':
    print('film',END/FPS,'s')
    for n,a,b,K in ME:
        print(f'{n:7s}{a:7.2f}-{b:6.2f} ({b-a:4.2f}) src {K[0][1]:.2f}-{K[-1][1]:.2f}  x'+','.join(f'{(q[1]-p[1])/(q[0]-p[0]):.2f}' for p,q in zip(K,K[1:]) if q[0]-p[0]>.01))
    for (w,a,b,e,g),(w2,a2,b2,e2,g2) in zip(LINES,LINES[1:]):
        if a2<b:print('OVERLAP',round(a2-b,2),e,'|',e2)
    n=[len(e.split()) for _,_,_,e,_ in LINES]
    for w,a,b,e,g in LINES:
        r=len(e.split())/(b-a)
        if r>3.9 or b-a<.9:print('fast',round(r,1),e)
    print(len(LINES),'lines',round(len(LINES)/(END/FPS/60),1),'per min, words/min',round(sum(n)/(END/FPS/60)),'median',np.median(n),'questions',round(sum('?' in l[3] for l in LINES)/len(LINES),2))
    g=[(round(a2-b,1),round(b,1)) for (w,a,b,*_),(w2,a2,*_) in zip(LINES,LINES[1:])];print('pauses over 2.5 s',[x for x in g if x[0]>2.5])
