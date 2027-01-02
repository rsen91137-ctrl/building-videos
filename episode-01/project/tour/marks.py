"""what is written on which second of act 4: M = (first picture, number of pictures, function(I, d)). The numbers come from the replay itself (hits, thrown heads), not from guessing"""
from scene import *
import lay
fr=lambda t:int(round(t*F))
# film seconds of moments in the recording, first time they are seen in that part
def hits(n,H):return [x for x in (rec(n,t) for t in H) if x is not None]
THROW={6:[534.5,534.7,534.8,534.95,535.1,535.25,535.4,535.55,535.65,535.9,535.95,536.1,536.25,536.35,536.5,536.65,536.85,536.95,537.1,537.3,537.45,537.6,537.75,537.9,538.0,538.15,538.3,538.45],9:[700.6,700.8,700.95,701.1,701.25,701.45,701.6,701.75],12:[952.55,952.7,952.9,952.95,953.1,953.2,953.35],15:[1193.15,1194.05,1194.15,1194.25,1194.35,1194.5,1194.6,1194.7]}
FENCE=[(1351.05,'fr'),(1352.15,'fr'),(1352.4,'me'),(1353.5,'fr'),(1353.65,'me'),(1354.45,'fr'),(1355.4,'fr'),(1355.45,'me'),(1356.6,'fr'),(1356.7,'me'),(1357.8,'fr'),(1357.85,'me'),(1359.35,'fr'),(1359.55,'me'),(1360.0,'fr'),(1360.8,'fr'),(1361.7,'fr'),(1361.75,'me'),(1362.2,'fr'),(1362.75,'fr'),(1363.25,'fr'),(1363.35,'me'),(1363.9,'fr'),(1365.15,'fr'),(1365.2,'me'),(1366.4,'me'),(1374.2,'fr'),(1374.75,'fr')]
DUEL=[(t,'fr') for t in(2120.2,2120.85,2125.45,2126.1,2126.9,2127.4,2133.0,2136.55,2137.2,2137.9,2138.8,2139.6,2140.5,2141.45,2142.35)]+[(2142.5,'me')]
HEADS9=[1974.87,1975.17,1975.30,1975.47,1975.60,1975.87,1976.00,1976.17,1976.40]                                          # the nine guests: read off the number on his hotbar, 18 -> 9
M=[]
def mark(t_,n_,f_,**k):M.append((fr(t_),int(n_),lambda I,d,f=f_,n=int(n_),k=k:f(I,d,n,**k)))
def build_marks():
    M.clear();base=0
    for n,T in THROW.items():
        T=hits(n,T);a=T[0]-.3;e=T[-1]+3.2
        if n==15:e=rec(15,1219.6)+5.5;sign=rec(15,1220.0)
        def f(I,d,N,T=T,a=a,base=base,n=n,sign=sign if n==15 else None):
            t=a+d/F;c=sum(t>=x for x in T);R=(('steve','HEADS BURNED',base+c),);hop=99 if not c else int((t-T[c-1])*F)
            if sign and t>=sign:R+=(('spruce_sign','SIGNS BURNED',1),);hop=int((t-sign)*F)
            return lay.tally(I,d,N,R,hop)
        mark(a,(e-a)*F,f);base+=len(T)
    def fight(n,H,a,b):
        T=[(rec(n,t),w) for t,w in H]
        def f(I,d,N):
            t=a+d/F;P=[(x,w) for x,w in T if x is not None and x<=t];return lay.score(I,d,N,sum(w=='me' for _,w in P),sum(w=='fr' for _,w in P),P[-1][1] if P else None,int((t-P[-1][0])*F) if P else 99)
        mark(a,(b-a)*F,f)
    fight(19,FENCE,rec(19,1350.5),rec(19,1377.5));fight(25,DUEL,rec(25,2119.6),rec(25,2146.2))
    def obj(n,s,icon,title,*rows,dt=.1,sec=3.0,k=0):mark(say_at(n,s,k)+dt,sec*F,lay.card,icon=icon,title=title,rows=rows)
    obj(5,'A fence','tripwire_hook','Lamp','Oak Fence','4 Tripwire Hooks');obj(8,"It's piston",'piston_top','Railing','22 Piston Heads','Pistons: none');obj(9,"It's walls",'stone_bricks','Counter','Stone Walls','Posts: removed');obj(10,"That's soap",'turtle_egg','Soap','Turtle Egg');obj(13,'Conduits','conduit','Square Guys','242 Conduits')
    mark(say_at(4,'...Not yet')+.35,2.3*F,lay.line,icon='steve',t='CUSTOMERS',v='0')
    mark(say_at(9,'Okay, you guys')-.1,4.2*F,lay.show)
    a=say_at(11,"That's Doug");mark(a,(clip(11,3)['at']+clip(11,3)['len']-a)*F,lay.tags,T=DOUG)
    c=clip(16,2);mark(c['at']+.05,2.6*F,lay.debug)
    c=clip(21,3);q=say_at(21,'The max is');mark(q-.1,(c['at']+c['len']-q+.1)*F,lay.bars,t2=int((say_at(21,"So it's")-q)*F)+14,t3=int((say_at(21,"So it's")-q)*F)+38)
    a,b=rec(20,1754.2),clip(20,2)['at']+clip(20,2)['len']
    def flo(I,d,N):t=d/max(1,N-1);return lay.lift(I,d,N,int(round(-50+37*sm_(t))))
    mark(a,(b-a)*F,flo)
    c=clip(22,2);q=say_at(22,'You pressed')
    def thou(I,d,N):return lay.line(I,d,N,'birch_planks','BUTTONS',f'{int(round(1017*min(1,(d/max(1,N-45))**2.2))):,}')
    mark(q,(say_at(22,'One thousand')+2.2-q)*F,thou)
    mark(say_at(24,"I've been")+.1,3.2*F,lay.line,icon='clock_00',t='SINCE YOU ORDERED',v='27:47')
    T=[x for x in(rec(24,t) for t in HEADS9) if x is not None];a=T[0]-.4;e=clip(24,1)['at']+clip(24,1)['len']
    def guests(I,d,N):t=a+d/F;c=sum(t>=x for x in T);return lay.line(I,d,N,'steve','CUSTOMERS',str(c),z=1+.35*max(0,1-(t-T[c-1])*F/5) if c else 1)
    mark(a,(e-a)*F,guests)
    M.sort(key=lambda m:m[0]);return M
sm_=lambda x:min(1,max(0,x))
DOUG=(('Doug',1243,482,6),('other Doug',1064,402,36),('Karen',905,352,72))                 # over the three heads in the frozen picture of 14:36.2
if __name__=='__main__':
    for a,n,f in build_marks():print(f'{a/F:7.2f} {n/F:.2f}')
