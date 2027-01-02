"""the close-ups and the onlooker's shots of act 4, filmed in the game beside the recording: what he points at, nearer than I ever stood, and the moments in which both of us have to be seen.
CAVE_WORK=.. python3 inserts.py H FPS LIST [names]   (STILLS='.1 .9' : single pictures ; every one is a second or two longer than the cut needs, the spoken lines decide) ; then showcase/film.sh W H LIST"""
import sys,os
D=os.path.abspath(__file__+'/../..')+'/';sys.path[:0]=[D+'showcase',D+'opening']
import shots
from shots import *
shots.SH.clear();S=lambda s:s/T                                                            # seconds -> beats, the unit of shots.py
def ins(n,sec,views,**k):k.setdefault('rd',10);shot(n,0,S(sec),views,**k)
def flash(t,ps,n=3):                                                                        # a lamp nobody sees goes on and off: lightning
    o=[]
    for p in ps:o+=[(t,*p,'light[level=15]','air'),(t+.10,*p,'air','air'),(t+.17,*p,'light[level=15]','air'),(t+.36,*p,'air','air')]
    return o
# what he shows
v=V(69.62,50.1,-58.62,0,0,66).to(69.5,44.9,-57.5);ins('lava',6.5,[v,v.go(.35,0,0)])
v=V(77.2,52.15,-46.9,0,0,46).to(81.2,51.35,-48.6);ins('rail',6.5,[v,v.go(.5,1.5,0)])
v=V(85.0,57.0,-50.2,0,0,60).to(81,56.6,-44);ins('win',6,[v,v.go(1.6,-.4)])
v=V(92.35,56.95,-35.6,0,0,44).to(91.5,56.25,-36.55);ins('egg',14,[v,v.go(.38,0,-.05)],lamp=light(-9,(92,57,-37),level=9))
v=V(53.2,34.25,38.7,0,0,44).to(54.5,33.45,40.5);ins('sign',8.5,[v,v.go(.75,0,-.1)],lamp=light(-9,(53,35,39),level=12))
rodp=(48,40,15);OR,WH='waxed_lightning_rod[facing=down,powered=false]','waxed_lightning_rod[facing=down,powered=true]';HIT=1.9;AGAIN=4.5
v=V(49.9,39.3,17.3,0,0,44).to(48.5,40.55,15.5);ins('rod',12,[v,v.go(.55,.12,.1)],lamp=[(-9,*rodp,OR,WH),(HIT,*rodp,WH,WH),(HIT+.55,*rodp,OR,WH),(AGAIN,*rodp,WH,WH)]+flash(HIT,[(49,40,16),(47,40,16),(49,39,14)])+flash(AGAIN,[(49,40,16),(47,40,16),(49,39,14)]))
v=V(49.5,40.3,52.2,26,-6,66);ins('bamw',11,[v,V(49.45,40.7,52.9,30,-26,66),V(49.4,41.2,53.4,36,-44,68)],lamp=light(-9,(49,42,53),(46,45,52),(45,43,57),level=11))
v=V(23.3,65.75,-145.4,0,0,46).to(24.6,65.1,-147.6);ins('btn',12,[v,V(22.9,66.3,-144.6,0,0,50).to(24.8,65.1,-148),V(21.6,69.0,-141.0,0,0,56).to(26,65,-150),V(20.6,75.0,-133.0,0,0,62).to(29,65,-152)],mode='both',rd=12)
# both of us in the picture
fr=Fig(FR,(93.5,54.45,-36.45),110,lambda t:110 if t<2.6 else 128,6,0);me_=Fig(ME,(91.9,55,-37.6),-60,lambda t:-60+4*np.sin(1.1*t),14)
v=V(91.1,57.05,-35.1,0,0,72).to(92.7,55.6,-37.3);ins('wc',6,[v,v.go(.25,.1)],fig=[fr,me_],lamp=light(-9,(92,57,-37),level=11))
fr=Fig(FR,(55.2,33,40.0),60,turn((0,60),(3.0,60),(3.4,85),(5.5,85),(6,55)),8,item='spruce_sign');me_=Fig(ME,(53.3,33,38.6),-50,sway(-50,5,.4),4,arms=lambda t:[-1.5-.25*abs(np.sin(5*t)) if t<2.2 else -.3,-.3,0,-1.5-.25*abs(np.sin(5*t+1)) if t<2.2 else -.3,.3,0])
v=V(52.3,34.9,41.6,0,0,56).to(54.4,34.3,39.3);ins('steal',10,[v,v.go(.5,.2)],fig=[fr,me_],lamp=[(-9,54,33,40,'air','spruce_sign[rotation=6]')]+light(-9,(54,35,39),level=12))
v=V(65.6,54.9,-55.2,0,0,54).to(62.8,53.9,-58.3)
ins('wake',5.5,[v,v.go(.5,0)],fig=[Fig(FR,lambda t:(63.4,53.69,-57.05) if t<1.0 else (64.2,53,-57.2),lambda t:-90 if t<1 else -40,lambda t:-90 if t<1 else turn((1.2,-40),(1.8,-85),(2.6,-85),(3.1,-5))(t),lambda t:0 if t<1 else 4,pose=lambda t:2 if t<1 else 0)],lamp=light(-9,(64,55,-56),level=11))
bx=lambda t:t<1.15                                                                        # he lies there, then he sits up against the board and has always known it
me_=Fig(ME,lambda t:(50.5,43.69,52.0) if bx(t) else (50.5,42.98,53.15),lambda t:90 if bx(t) else 180,lambda t:90 if bx(t) else turn((1.15,180),(1.45,215),(2.2,215),(2.6,135))(t),lambda t:0 if bx(t) else 2,pose=lambda t:2 if bx(t) else 3)
fr=Fig(FR,(52.5,43,50.5),33,turn((0,33),(2.65,33),(3.1,75)),lambda t:24 if t<2.65 else 6)
v=V(47.55,45.55,50.9,0,0,56).to(51.0,44.0,52.5)
ins('bedup',7,[v,v.go(.45,0,-.05)],fig=[fr,me_],lamp=light(-9,(49,45,50),(52,45,50),level=10))
v=V(50.5,54.5,-139.8,180,0,62);ins('farm',9,[v,v.go(1.2,0)],rd=10)
G=(1,48,-22)                                                                                # in the save he is not there yet: put him where he stands in the recording, a tray on his head, running since opening day
v=V(-.75,48.95,-21.2,0,0,40).to(1.5,48.66,-21.5);ins('golem',13,[v,v.go(.75,0,-.05)],lamp=[(-9,*G,'copper_golem_statue[copper_golem_pose=running,facing=west]','air'),(-9,G[0],G[1]+1,G[2],'spruce_trapdoor[facing=south,half=bottom,open=false]','air')]+light(-9,(-1,50,-22),level=12))
if __name__=='__main__':write(int(sys.argv[1]),int(sys.argv[2]),sys.argv[3],sys.argv[4:] or None,[float(x) for x in os.environ['STILLS'].split()] if 'STILLS' in os.environ else None)
