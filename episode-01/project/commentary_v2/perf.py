# the two people in the corners: one long performance. Every line in script.py names its gesture, so nothing here has to be moved when the cut changes.
# writes shots/AM2.pup AF2.pup + camera + the command list (../film.sh 960 720 _w2 NW)
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from tm import *;from pup import *
U=lambda v:np.asarray(v,float)/np.linalg.norm(v);sm=lambda a:np.clip(a,0,1)**2*(3-2*np.clip(a,0,1));TT=lambda f:f/FPS
P=(60.5,200.,-60.5);DZ=2.55;ME0=(P[0]+.62,P[1],P[2]+DZ);FR0=(P[0]-.62,P[1],P[2]+DZ)
rng=np.random.default_rng(7);nz=lambda d:np.interp(np.arange(END),np.arange(0,END+80,d),rng.uniform(-1,1,len(np.arange(0,END+80,d))));N1,N2=nz(19),nz(27)
R0,L0=(-.06,-1,.06),(.06,-1,.06)
# right arm, left arm (-x = its right hand, +z = forward) ; extra: head pitch, head turn
G={'':(None,None,0,0),'one':((-.3,.75,.6),None,0,0),'point':((-.15,.05,1),None,-2,0),'open':((-.75,-.1,.7),(.75,-.1,.7),0,0),'ask':((-.6,.0,.85),(.45,-.6,.6),-3,6),'no':((-.35,-.3,.9),(.35,-.3,.9),2,0),
'low':((-.3,-.8,.5),None,5,0),'think':((-.12,.35,.75),None,-6,8),'up':((-.35,1.,.15),(.35,1.,.15),-12,0),'smart':((-.18,.9,.45),None,-4,0),'swing':((-.2,.5,.9),None,6,0),'wave':((-.75,.85,.3),None,0,0),'look':((-.15,.75,.75),None,3,14),
'proud':((-.75,-.45,.35),(.75,-.45,.35),-7,0),'pet':((-.2,-.25,1),None,9,0),'balance':((-1,.12,.15),(1,.12,.15),7,0),'torch':((-.25,.85,.6),None,-8,0),'chef':((-.12,.42,.85),None,-5,0),'count':((-.3,.6,.8),None,0,0),'big':((-1,.35,.35),(1,.35,.35),-8,0),'show':((-1,.3,.25),None,-4,-10)}
def spans(*k):return [(A(a),Z(b)) for a,b in k]
# what is in the hand
IT={'me':[('fight','fight','wooden_sword'),('horse0','horse','wooden_sword'),('trav4','found','oak_planks'),('mouth','mouth','iron_pickaxe'),('dark','dark','iron_pickaxe'),('dig1','room2','iron_pickaxe'),('wall','wall','cobblestone'),('door','door','oak_door'),('plank','plank','jungle_planks'),('recess','copper','iron_pickaxe'),
('kit1','kit2','furnace'),('coal1','coal2','iron_pickaxe'),('kit3','stun','furnace'),('sheep','sheep2','wooden_sword'),('home','cook','mutton'),('steal','steal','iron_axe'),('ready','eat','cooked_mutton'),('bed','bed','orange_bed')],
'fr':[('spear','dead','iron_spear'),('fire','dig1','cut_sandstone'),('dig2','room2','oak_stairs'),('chest','stun','candle'),('cook','nobed','white_wool'),('eat','eat','lantern')]}
HAND={w:[(A(a),Z(b),n) for a,b,n in L] for w,L in IT.items()};HAND['me']+=[(at('again',43.85),Z('again'),'wooden_sword'),(at('fire',153.1),Z('fire'),'torch')]
hit=lambda c,*s:[at(c,x) for x in s]
SW={'me':hit('fight',30.87,31.37,31.85,33.17,33.87,34.5,35.1,35.67,36.3,36.9,37.53,38.17)+hit('again',42.93,43.53,46.47,47.27)+[A('wood2')+.6+.45*k for k in range(17)]+[A('dark')+2.+.4*k for k in range(8)]+[A('dig1')+.2+.45*k for k in range(8)]+[A('dig2')+.4*k for k in range(11)]+[A('dig4')+.35*k for k in range(14)]+[A('wall')+.5+.5*k for k in range(8)]
+[A('tree')+.6+.42*k for k in range(6)]+hit('door',350.5)+hit('plank',376.6,377.4,379.05)+[A('recess')+.4*k for k in range(6)]+hit('kit1',409.4)+hit('kit2',415.4)+[A('coal2')+.4*k for k in range(14)]+hit('sheep',497.9,498.1,498.6)+hit('sheep2',509.9,510.83)+[A('steal')+2.4+.42*k for k in range(6)]+hit('bed',651.45),
'fr':[A('fire')+.9+.6*k for k in range(7)]+[A('dig2')+.2,A('dig2')+.75,A('dig2')+1.3]+[A('dig3')+.4+.6*k for k in range(3)]+[A('stun')+1.7+.6*k for k in range(3)]+[A('eat')+1.8+.7*k for k in range(3)]}
def env(t,a,b,r=.16):return float(sm((t-a+.05)/r)*sm((b+.12-t)/(r*1.6)))
def person(w,i):
    t=TT(i);tk=0;other=False;p2=y2=0;a={'r':np.array(U(R0)),'l':np.array(U(L0))};q=t*2*np.pi;sg=1 if w=='me' else -1
    for (s,x,y,e,g) in LINES:
        if not x-.3<=t<y+.5:continue
        if s!=w:other=other or x<=t<y;continue
        k=env(t,x,y);tk=max(tk,k);r,l,pp,yy=G[g];p2+=pp*k;y2+=yy*k
        if g=='wave' and r:r=(r[0]+.35*np.sin(q*2.2),r[1],r[2])
        if g=='no':y2+=16*np.sin(q*1.7)*k
        if g=='count':r=(r[0],r[1]+.35*abs(np.sin(q*.7)),r[2])
        for m,v in(('r',r),('l',l)):
            if v is not None:a[m]=U(a[m]*(1-k)+U(np.array(v)+.07*np.array([np.sin(q*1.4),np.cos(q*1.7),0]))*k+1e-6)
    nod=tk*(4*np.sin(q*1.9+N1[i])+2*np.sin(q*3.1));yaw=sg*13+N1[i]*6+(sg*20 if other and not tk else 0)+tk*(-sg*8+4*np.sin(q*.9))+y2;pitch=N2[i]*3+nod+(2 if other else 0)+p2;roll=tk*.04*np.sin(q)+N2[i]*.015;by=sg*16+N2[i]*4;hop=0;walk=0
    sw=-1
    for s in SW[w]:
        if s-.05<=t<s+.22:sw=(t-s+.05)/.27
    if w=='me':
        if at('ride',59.0)<t<Z('ride'):                                                                  # in the air: everything flails, slowly enough to be read
            a['r']=U((-.55-.35*np.sin(q*1.9),.8+.3*np.sin(q*1.7),.25+.5*np.sin(q*2.3)));a['l']=U((.55+.35*np.sin(q*1.8+1),.8+.3*np.sin(q*2.1),.25+.5*np.sin(q*2.0+2)));yaw=sg*8+18*np.sin(q*1.1);pitch=-14+9*np.sin(q*1.3);walk=t*2.0
        for x,y in spans(('walk','walk'),('back','back2'),('trav1','trav3'),('trav5','found'),('deep','deep'),('view','view'),('coal1','coal1'),('dusk','dusk'),('out','out'),('nobed','vill')):   # off somewhere: the body goes along
            k=float(sm((t-x)/.3)*sm((y-t)/.3))
            if k>0:hop+=.022*k*abs(np.sin(np.pi*t*1.9));a['r']=U(a['r']+np.array([0,0,.35*np.sin(np.pi*t*1.9)])*k*(1-tk*.6));a['l']=U(a['l']-np.array([0,0,.35*np.sin(np.pi*t*1.9)])*k*(1-tk*.6))
        if A('eat')+.2<t<A('eat')+1.7 or A('eat')+3.1<t<A('eat')+3.7:pitch+=7*abs(np.sin(q*1.7))        # chews
        for x,y,Y_,P_ in((A('stun')+.2,Z('stun'),26,-6),(A('gape')+.1,Z('gape')+1.2,24,-20),(Z('gape')+1.2,END/FPS,26,-8)):
            if x<t<y:yaw,pitch=sg*Y_+N1[i]*2,P_+tk*3*np.sin(q*1.9)
    elif at('horse',52.95)<t<at('horse',54.6):                                                           # turns round, there is his face, and back
        x=at('horse',52.95);u=(sm((t-x-.1)/.42)+sm((t-x-1.2)/.42))*180;by+=u;yaw+=u
    base=180                                                                                           # both stand with their front to us; his face is on the back of his head, so from the front there is only hair
    return dict(pos=(0,hop,0),body=base-by,head=base-yaw,pitch=pitch,arms=a,roll=roll,sw=sw,walk=walk)
def it(w,t):
    for a,b,n in HAND[w]:
        if a<=t<b:return 'minecraft:'+n
    return '-'
def one(i,w):
    p0,sk=(ME0,5) if w=='me' else (FR0,6);d=person(w,i);r,l=np.array(d['arms']['r']),np.array(d['arms']['l'])
    x,y=ang(r);x2,y2=ang(l);return row(i,0,(p0[0],p0[1]+d['pos'][1],p0[2]),d['body'],d['head'],d['pitch'],arms=[x,y,0,x2,y2,0],swing=d['sw'],roll=d['roll'],walk=d['walk'],skin=sk,item=it(w,TT(i)))
if __name__=='__main__':
    wall=[f'0 s {x} {y} {int(P[2]+8.5)} lime_concrete' for x in range(50,72) for y in range(194,209)];C=f'{P[0]} {P[1]+1.17} {P[2]} 0 0';c='rd\t4\npack\toff\n'
    for n,w in(('AM2','me'),('AF2','fr')):
        if sys.argv[1:] and n not in sys.argv[1:]:continue                                                # perf.py AF2: only him
        R=[]
        for i in range(END):r=one(i,w).split();r[2]=f'{P[0]:.4f}';R.append(' '.join(r))
        open(S+f'shots/{n}.pup','w').write('\n'.join(SK+wall+R));open(S+f'shots/{n}.key','w').write(f'0 {C}\n{END/30+1:.2f} {C}\n')
        c+=f'pup\t{n}\t0\nshot\tpre_{n}\t{P[0]}\t{P[1]+1.17}\t{P[2]}\t0\t0\t45\t8\t6000\npup\t{n}\npath\t{n}\t30\t{END}\t2\t45\t6000\n'
    open(S+'shots/cmd_NW_w2.txt','w').write(c+'quit\n');print(END,'frames each')
