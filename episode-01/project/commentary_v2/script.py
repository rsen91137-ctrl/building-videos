# English commentary film, fourth cut. Everything of the recording runs at the speed it was played; time is saved by cutting, never by speeding up. Plain cuts by default; an effect only
# where it says something (comp.CUT). Between the recording stand small scenes of their own ('ins'): the man whose house it was, a map, a clock, a green screen ... 30 fps.
import numpy as np
FPS=30
# --- (name, source second, how long) = my recording at real speed ; ('hold', source, how long) = a still ; ('ins', film, first frame, how long) = a scene of its own (inserts/, cards.py)
CL=[
('wood1',(3.1,1.75)),('wood2',(6.98,1.0)),('wood3',(10.1,1.25)),('wood4',(14.55,1.25)),            # four logs, the corner of a house
('own1',('ins','O1',4,3.75)),                                                                   # who lives there
('table',(20.622,1.25)),('walk',(27.725,2.5)),('boss',('hold',30.225,2.5)),                       # over to the golem ; freeze: who he is
('fight',(30.225,8.25)),('spear',('slow',38.5,38.767,.75)),('caught',('hold',38.8,4.5)),('dead',('slow',38.9,40.0,3.25)),
('again',(40.55,3.25)),('again2',(45.4,3.0)),
('horse1',(50.473,1.25)),('horse',(52.2,3.75)),('flip',('hold',55.95,3.25)),('horse2',(55.95,1.5)),('ride',(57.45,7.0)),('splat',(64.62,2.0)),
('back',(66.75,2.5)),('log0',(75.32,1.5)),('log',(77.4,1.5)),('own2',('ins','O2',0,4.75)),        # the beam ; what it held up
('trav1',(87.5,3.0)),('trav2',(99.0,2.75)),('map',('ins','map',0,4.0)),('trav4',(111.9,2.0)),('trav5',(118.0,2.65)),
('found',(120.65,1.75)),('mouth',(122.41,3.5)),('deep',(135.6,2.0)),('eyes',('ins','eyes',0,4.75)),('fire',(152.9,5.0)),
('dig1',(161.4,2.25)),('load',('ins','load',0,2.5)),('dig3',(208.1,3.75)),('room1',(222.3,4.25)),
('b1',(214.0,.5)),('b2',(217.7,.5)),('b3',(227.9,.5)),('b4',(232.4,.5)),('b5',(238.75,.5)),('b6',(242.8,.5)),    # one hit of the pickaxe each, on the beat
('room2',(247.6,3.75)),('wall',(299.25,2.25)),('wall2',(306.55,2.5)),
('view',(314.2,3.25)),('photo',('hold',317.45,2.5)),('tree',(317.45,1.0)),('tree2',(321.6,1.5)),
('door',(349.25,2.75)),('door2',(352.0,1.5)),('plank',(376.35,4.5)),('recess',(391.0,1.5)),('kit1',(408.95,1.5)),('kit2',(414.9,1.5)),
('coal1',(416.4,2.5)),('late',('ins','late',0,2.25)),('coal2',(437.5,2.25)),('dusk',(457.2,4.0)),
('kit3',(467.648,1.25)),('chest',(469.581,1.0)),('stun',('hold',470.581,1.75)),('quite',('ins','G1',0,2.75)),('stun2',('hold',470.581,2.25)),
('out',(486.0,2.75)),('out2',(491.4,3.5)),('sheep',(494.9,4.75)),('sheep2',(507.4,4.75)),
('home',(557.5,3.5)),('cook',(564.577,.75)),('nobed',(565.981,3.25)),('vill',(585.3,2.75)),('steal',(589.9,2.75)),('own3',('ins','O3',8,4.75)),
('eat',(638.9,5.25)),
('bed',(650.2,1.75)),('lookB',('hold',651.95,.75)),('lookF',('hold',655.52,.75)),('lookM',(642.7,.75)),
('look2',(660.919,2.5)),('gape',('hold',663.419,1.5)),
('hero',('ins','F_H2',45,4.5)),('noo',('ins','N1',0,3.75)),('hero2',('ins','F_H2',219,4.25)),('couch',('ins','C1',0,4.0)),
]
INS={}                                                                                      # clip -> film, first frame
def build():
    ME=[];t=0.;last=0.
    for n,p in CL:
        if p[0]=='hold':K=[(t,p[1]),(t+p[2],p[1])];d=p[2];last=p[1]
        elif p[0]=='slow':d=p[3];K=[(t,p[1]),(t+d,p[2])];last=p[2]
        elif p[0]=='ins':d=p[3];K=[(t,last),(t+d,last)];INS[n]=p[1:3]
        else:d=p[1];K=[(t,p[0]),(t+d,p[0]+d)];last=p[0]+d
        ME.append((n,t,t+d,K));t+=d
    return ME
ME=build();I0={m[0]:m for m in ME};END=int(round(ME[-1][2]*FPS))
NEVER=1e6                                                                                   # a clip that is not in this film: whatever hangs on it in the other files simply does not happen (names.py lists those places)
A=lambda n:I0[n][1] if n in I0 else NEVER                                                   # clip start, end (film seconds)
Z=lambda n:I0[n][2] if n in I0 else NEVER
def at(n,s):                                                                                # film second at which a source second is seen in clip n
    if n not in I0:return NEVER
    K=I0[n][3]
    for (a,u),(b,v) in zip(K,K[1:]):
        if min(u,v)-1e-6<=s<=max(u,v)+.13 and v!=u:return a+(s-u)/(v-u)*(b-a)
    raise ValueError(f'{s} is not in {n} {K}')
def T(c,x):
    if c not in I0:raise KeyError(f'a line hangs on clip {c}, which is not in CL')
    return at(c,float(x[1:])) if isinstance(x,str) else A(c)+x
# --- lines: who (me, friend, the voice of a nature film), clip, when (seconds after the clip starts, or '@source second'), length, text ([..] coloured, * shout), gesture
# A line stays only if it is a joke, sets one up, or says what comes next. What the picture already shows is not said.
L_=[
('me','wood1', .3,1.3,"Step one: [wood].",'one'),
('fr','wood2',-.05,1.22,"That's a guy's [house].",'point'),
('me','wood3', .2,1.12,"I'm [borrowing] it.",'open'),
('fr','wood4', .1,1.25,"Is he getting it [back]?",'ask'),
('me','own1',  .15,.8,"...No.",'no'),
('me','table', .1,1.5,"He's got [three] more corners.",'open'),
('me','walk',  .55,1.75,"Now, [iron]. I know a [guy].",'point'),
('me','fight','@32.15',1.4,"Can't [reach] me!",'open'),
('me','fight','@33.9',1.45,"This is called [strategy].",'smart'),
('fr','fight','@35.6',1.3,"It's called [bullying].",'low'),
('me','caught', .75,.95,"*WHO—",'open'),
('fr','caught',1.95,2.2,"Oh, that's [you]? Thought you were a zombie.",'open'),
('me','dead',  .1,1.55,"Zombies don't wear [shirts]!",'open'),
('fr','dead', 1.9,1.1,"They [do].",'low'),
('me','again','@41.7',1.0,"Hi. Me [again].",'wave'),
('me','horse1',.15,1.4,"What's wrong with your [head]?",'point'),
('fr','horse','@52.95',1.45,"It's on [backwards].",'point'),
('me','horse','@54.65',.95,"...Fair.",'low'),
('me','flip',  .1,1.05,"And your [horse]?",'point'),
('fr','flip', 1.2,.95,"[Upside down].",'open'),
('me','flip', 2.45,.85,"[Fixed] it.",'proud'),
('fr','horse2',.2,1.0,"Want a [ride]?",'open'),
('me','ride', '@57.55',1.35,"Aw, he's kinda [sweet]—",'pet'),
('me','ride', '@59.15',1.4,"*WHY IS HE FLYING?!",''),
('fr','ride', '@60.7',1.05,"He does that.",'open'),
('me','ride', '@61.85',1.3,"*HOW DO I GET DOWN?!",''),
('fr','ride', '@63.2',1.2,"You'll [figure] it out.",'think'),
('fr','splat', .8,1.05,"There you [go].",'proud'),
('me','back',  .5,1.4,"I [hate] this village.",'low'),
('me','log0', -.2,1.55,"One more log, and I'm [leaving].",'one'),
('fr','log',  -.05,1.55,"That one holds up the [roof].",'point'),
('me','own2',  .1,.8,"...Seems fine.",'open'),
('me','trav1', .1,1.55,"I'm moving to a [mountain].",'point'),
('fr','trav1',1.75,.6,"Alone?",'ask'),
('me','trav1',2.4,.7,"[Alone].",'proud'),
('me','trav2', .55,1.75,"No spears. No [flying horses].",'no'),
('fr','map',  1.75,1.15,"I can still [see] you.",'wave'),
('me','map',  3.0,.95,"No, you can't.",'low'),
('me','trav5', .1,1.15,"Don't look [down].",'balance'),
('me','trav5',1.55,1.05,"...I looked down.",'balance'),
('fr','found', .05,.7,"You [lost]?",'ask'),
('me','found', .8,1.05,"No. I'm [home].",'proud'),
('fr','mouth', .55,1.35,"Is that the [whole] thing?",'ask'),
('me','mouth',2.05,1.25,"It's got [potential].",'smart'),
('me','deep',  .5,1.2,"Bit [dark], though.",'look'),
('me','eyes',  .25,1.15,"I can't see [anything].",''),
('me','eyes', 1.7,1.0,"Is this [coal]?",''),
('me','eyes', 3.35,1.3,"...Coal doesn't [blink].",''),
('me','fire', '@153.25',1.4,"[Fire.] Behold.",'torch'),
('fr','fire', '@155.0',1.4,"Nice. I'm on [pillars].",'proud'),
('me','fire', '@156.65',1.0,"...[Pillars]?",'look'),
('me','dig1',  .35,1.5,"Fine. I'll dig [bigger].",'swing'),
('fr','dig3',  .15,1.45,"Table. Table. Table.",'low'),
('me','dig3', 1.65,1.1,"How many [tables]?",'ask'),
('fr','dig3', 2.85,.85,"[All] of them.",'open'),
('me','room1', .95,1.5,"Look at that. A [room].",'proud'),
('fr','room1',2.75,1.2,"Where's the [rest]?",'ask'),
('me','b1',    .02,1.1,"I'm [getting] there!",'swing'),
('me','room2', .5,1.7,"Okay. Basically a [mansion].",'proud'),
('fr','room2',2.45,1.05,"...Basically.",'low'),
('me','wall2', .2,1.75,"Left a gap. That's the [door].",'smart'),
('me','view', 1.2,1.75,"Bet he hasn't got a [view].",'smart'),
('fr','photo', .35,1.4,"This is the [bathroom].",'open'),
('me','tree',  .1,1.55,"This wood belongs to [nobody].",'proud'),
('fr','tree2', .65,.8,"[Growth].",'low'),
('me','door', '@350.55',1.35,"Door. So it's a [house].",'proud'),
('fr','door2', .2,1.3,"That's how that [works]?",'ask'),
('me','plank', .3,1.4,"Bit of [decoration]...",'think'),
('me','plank','@378.3',.95,"...Nope.",'no'),
('fr','plank','@379.4',1.15,"I [liked] it.",'low'),
('me','recess',.1,1.25,"Now, the [kitchen].",'point'),
('me','kit2',  .3,1.1,"[Bigger] kitchen.",'proud'),
('me','coal1', .45,1.75,"Need coal. Back in a [sec].",'point'),
('me','coal2', .5,1.15,"...One [more].",'swing'),
('me','dusk',  .7,.9,"...Wait.",'look'),
('me','dusk', 2.0,1.5,"When did it get [dark]?",'open'),
('me','kit3',  .15,1.6,"Six ovens. One [chef].",'chef'),
('fr','stun',  .35,1.15,"[Restaurant].",'proud'),
('me','quite',1.45,1.15,"That's quite [big].",''),
('me','stun2', .1,1.1,"...Who's [coming]?",'ask'),
('fr','stun2',1.3,.9,"Nobody [yet].",'low'),
('na','out',   .35,2.0,"Night falls. The caveman must [hunt].",''),
('na','out2',  .8,1.75,"He is not very [good] at it.",''),
('me','sheep','@496.2',1.25,"Excuse me, [ma'am].",'wave'),
('me','sheep','@498.75',.85,"Thank you.",'pet'),
('na','sheep2',.35,1.6,"Nature is [beautiful].",''),
('me','sheep2','@510.0',1.5,"Sorry. Sorry! ...[Hungry].",'swing'),
('me','home',  .7,1.4,"Home sweet [hole].",'proud'),
('fr','cook', -.1,1.15,"I got a [couch].",'proud'),
('me','nobed', .75,1.75,"...I don't even have a [bed].",'low'),
('fr','vill',  .35,1.25,"Where are you [going]?",'ask'),
('me','vill', 1.75,.85,"Nowhere.",'no'),
('fr','steal', .15,1.45,"Is that the same [village]?",'ask'),
('me','steal',1.75,.85,"...No.",'no'),
('me','own3', 2.1,1.1,"[Borrowing] it.",''),
('me','eat',   .15,1.5,"Medium rare. [Chef's kiss].",'chef'),
('fr','eat',  1.95,1.45,"You're eating on the [floor].",'point'),
('me','eat',  3.7,1.3,"It's [open-plan].",'smart'),
('me','lookB', .0,2.15,"Bed. Fire. Meat.",'count'),
('me','look2', .15,1.8,"No way his place beats [this].",'big'),
('fr','gape',  .2,.9,"You [done]?",'ask'),
('me','hero', 1.0,1.5,"...Is that a [chandelier]?",'look'),
('fr','hero', 2.75,1.65,"That's just the [living room].",'show'),
('me','noo',   .1,.75,"No.",''),
('me','noo',  1.0,.85,"No, no, no—",''),
('me','noo',  1.95,1.5,"*NOOOOO!",''),
('me','hero2', .5,1.45,"...Can I [sleep] here?",'pet'),
('fr','hero2',2.3,.8,"[No].",'no'),
('me','hero2',3.2,.9,"Why [not]?",'open'),
('fr','couch', 1.0,.9,"[Taken].",'show'),
]
def lines():
    L=[]
    for w,c,x,d,t,g in L_:a=T(c,x);L.append((w,round(a*FPS)/FPS,round((a+d)*FPS)/FPS,t,g))
    return sorted(L,key=lambda q:q[1])
LINES=lines()
DUB={}                                                                                      # DUB=1: spoken lines (dub.py). A caption then lasts as long as its sentence
if __import__('os').environ.get('DUB')=='1':
    import json,os
    DUB={int(k):v for k,v in json.load(open(os.path.dirname(os.path.abspath(__file__))+'/data/voice.json')).items()}
    LINES=[(w,a,round((a+DUB[k]['len'])*FPS)/FPS if k in DUB else b,t,g) for k,(w,a,b,t,g) in enumerate(LINES)]
# --- share of the screen that is mine: (time, share, frames of the move)
SHARE=[(0,1.,0),(at('fire',154.8),.55,14),(Z('dig1')-.02,1.,0),(A('dig3'),.50,0),(A('room1')-.1,.72,14),(A('b1'),1.,0),(A('kit1')-.1,.60,14),(A('coal1'),1.,0),(A('chest')+.4,.5,14),(A('stun')+.1,.24,16),(A('quite'),1.,0),(A('stun2'),.24,0),(A('out'),1.,0),
(A('cook')-.2,.42,14),(A('nobed')+1.6,1.,14),(A('eat')+1.7,.55,14),(A('bed'),1.,0),(A('gape')+.1,.70,14),(A('hero'),1.,0)]
# --- friend's films: (film second from, to, name, second of the film at the start)
FR=[(at('fire',154.),Z('dig1')+.1,'F_R2',5.6),(A('dig3'),A('b1')+.1,'F_R2',12.5),(A('kit1')-1,A('coal1')+.1,'F_R2',31.),(A('chest')-.5,A('out')+.1,'F_R2',35.4),
(A('cook')-1,Z('nobed')+1,'F_L',2.),(A('eat')+1,A('bed')+.1,'F_L',8.),(A('gape')-1,A('hero'),'F_L',12.)]
# --- the list: (film second, word, small print)
LIST=['WOOD','IRON','CAVE','HOUSE','KITCHEN','FOOD','BED']
DONE=[(A('table')+.15,'borrowed'),(at('again2',47.9),'it was his'),(A('mouth')+.1,'cozy'),(at('door',351.2),'has a door'),(A('kit3')+.3,'no food'),(at('sheep2',510.8),'very fresh'),(A('bed')+.4,'also borrowed')]
ALONE={n:'mf' for n in('own3','eyes','quite','noo')};ALONE.update(hero='f',hero2='f')          # clips where these two (m, f) are in the picture themselves: not in the corner as well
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
